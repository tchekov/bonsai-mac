"""The model server: llama-swap in front of llama-server, one profile at a time.

llama-swap listens on 127.0.0.1:<port> and starts the llama-server profile that
a request asks for (`bonsai-lite`, `bonsai-long`, …), swapping out the previous
one. Its config is generated from the profile table on every start, so there
is nothing to keep in sync by hand.

Every request needs the API key in `api_key_file()` (llama-swap's `apiKeys`):
other users on the Mac and web pages (through DNS rebinding) can reach
127.0.0.1, but they cannot read the key. bonsai and the agent send it.
The model process behind llama-swap listens on a port of its own and reads the same
key file (`--api-key-file`); llama-swap passes the client's `Authorization` header on.
"""
from __future__ import annotations

import json
import os
import re
import shlex
import shutil
import signal
import subprocess
import time
import urllib.error
import urllib.request
from functools import lru_cache
from pathlib import Path

from . import config as cfg
from . import proc
from .config import Settings
from .machine import process_footprint
from .models import MODELS, Profile

CHILD_PORT_START = 10001


class ServerError(RuntimeError):
    pass


# Host-RAM caches of llama-server, which are not wired and so end up in swap. Bonsai is
# a hybrid: its 48 linear-attention layers keep a fixed state that cannot be rolled back,
# so llama-server copies it into a "context checkpoint" (150 MiB each) 1-3 times a request.
# Defaults: up to 32 checkpoints a slot (4.7 GiB) plus a prompt cache of 8 GiB, which keeps
# each finished session (KV + its checkpoints, 4.4-6.3 GiB). With the model wired, a 16 GB
# Mac has about 3 GB left for everything else, so that ran 7-11 GB into swap overnight.
CTX_CHECKPOINTS = 6   # 0.9 GiB; enough to step back one turn
SERVER_FLAGS = [
    "-ngl", "99", "-fa", "on", "-np", "1",
    "--jinja",
    "--reasoning-format", "auto",
    "--no-reasoning-preserve",
    "--no-mmproj",
    # A new session shares only the agent's prompt with the last one, and the live slot already
    # holds that: the prompt cache was written ~once a session and never read back.
    "--cache-ram", "0",
    "--ctx-checkpoints", str(CTX_CHECKPOINTS),
]
REASONING_BUDGET_MESSAGE = "Enough planning. Produce the final answer now."
# The same choices for Splash: one request at a time, no web page, no prefix cache on the SSD (it would
# write up to 32 GB), and llama-swap decides when to unload. Strict thinking: Qwen4 sometimes ends its
# turn in the middle of a thought, which looks like a finished task to an agent; it then thinks on.
SPLASH_FLAGS = ["--max-concurrent-requests", "1", "--no-webui", "--max-cache-disk", "0", "--idle-release", "off",
                "--shutdown-timeout", "0", "--strict-thinking", "auto"]


# --------------------------------------------------------------------------
# Config generation

def server_flags(profile: Profile) -> list[str]:
    """What a benchmark records: the flags of every profile, and those its model needs."""
    m = MODELS[profile.model]
    if profile.gguf.runtime == "splash":
        return [*SPLASH_FLAGS, "--reasoning-effort", m.effort]
    return [*SERVER_FLAGS, "--reasoning-effort", m.effort, *shlex.split(m.server_args)]


def server_command(profile: Profile, llama_server: Path, model: Path, port: str = "${PORT}",
                   template: Path | None = None) -> list[str]:
    if profile.gguf.runtime == "splash":
        return splash_command(profile, llama_server, model, port)
    args = [
        str(llama_server), "-m", str(model),
        "--host", "127.0.0.1", "--port", port, "--alias", profile.model_id,
        # llama-swap passes the client's key on; without this, the model process's own
        # port (10001 and up) answered anyone on 127.0.0.1 and allowed every origin
        "--api-key-file", str(api_key_file()),
        "-c", str(profile.context), "-ctk", profile.kv, "-ctv", profile.kv,
        "--temp", f"{profile.temp:g}", "--top-p", f"{profile.top_p:g}", "--top-k", str(profile.top_k),
        "--min-p", f"{profile.min_p:g}", "--presence-penalty", f"{profile.presence_penalty:g}",
        "--repeat-penalty", f"{profile.repeat_penalty:g}",
        *server_flags(profile),
    ]
    if template:                        # None: the GGUF's own
        args += ["--chat-template-file", str(template)]
    if profile.cpu_moe:
        args += ["--n-cpu-moe", str(profile.cpu_moe)]
    if profile.ubatch:
        args += ["-ub", str(profile.ubatch)]
    if profile.reasoning_budget:
        args += ["--reasoning-budget", str(profile.reasoning_budget),
                 "--reasoning-budget-message", REASONING_BUDGET_MESSAGE]
    return args + profile.extra[1]      # last, so that they win


def splash_command(profile: Profile, python: Path, model: Path, port: str) -> list[str]:
    """`splash serve` with the files that are here: given --model-dir, it asks Hugging Face for nothing."""
    sampling = {"temperature": profile.temp, "top_p": profile.top_p, "top_k": profile.top_k, "min_p": profile.min_p,
                "presence_penalty": profile.presence_penalty, "repetition_penalty": profile.repeat_penalty}
    return [
        # -s: without your own Python packages; -B: writes no bytecode into the release's folder
        str(python), "-s", "-B", "-u", str(python.parents[2] / "install" / "launcher.py"), "serve",
        "--model", f"local/{profile.file}", "--model-dir", str(model),
        "--draft-model", str((model.parent / profile.gguf.parts[-1][0]).parent),
        "--host", "127.0.0.1", "--port", port, "--served-model-name", profile.model_id, "--announce-served-name",
        "--max-context", str(profile.context), "--kv-format", profile.kv,
        *(word for name, value in sampling.items() for word in ("--sampling-default", f"{name}={value:g}")),
        *(["--thinking-token-budget", str(profile.reasoning_budget)] if profile.reasoning_budget else []),
        *server_flags(profile), *profile.extra[1],
    ]


def server_env(profile: Profile) -> list[str]:
    """What the model process gets in its environment. For Splash the key too: it reads no key file,
    and everyone on the Mac can see a command line."""
    if profile.gguf.runtime != "splash":
        return profile.extra[0]
    return [f"SPLASH_API_KEY={api_key()}", f"SPLASH_DATA_DIR={cfg.state_dir() / 'splash'}",
            f"SPLASH_THINKING_END_TEXT=\n\n{REASONING_BUDGET_MESSAGE}\n</think>"]


def api_key_file() -> Path:
    return cfg.state_dir() / "server-key"


def api_key(create: bool = True) -> str:
    """The model server's API key, made on first use and readable only by you
    ('' if there is none yet and `create` is off)."""
    path = api_key_file()
    try:
        key = path.read_text().strip()
        if re.fullmatch(r"sk-bonsai-[0-9a-f]{48}", key):
            return key
    except OSError:
        pass
    if not create:
        return ""
    key = "sk-bonsai-" + os.urandom(24).hex()
    path.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as fh:
        fh.write(key + "\n")
    os.chmod(path, 0o600)
    return key


def _yaml_str(value: str) -> str:
    return json.dumps(value, ensure_ascii=False)  # JSON strings are valid YAML scalars


def swap_config(settings: Settings, profiles: list[Profile]) -> str:
    """llama-swap's YAML for these profiles, whose server and file must be here (`unavailable`)."""
    ttl = settings.idle_unload_minutes * 60
    lines = [
        "# Generated by `bonsai start`; edits are overwritten. Change profiles in",
        f"# {cfg.Settings.path()} instead.",
        # Splash's first start reads all of the weights once and compiles its kernels
        f"healthCheckTimeout: {540 if any(p.gguf.runtime == 'splash' for p in profiles) else 300}",
        "# llama-server's own output too: why a model process ended is only there",
        "logToStdout: both",
        f"startPort: {CHILD_PORT_START}",
        "sendLoadingState: false",
        "# Else it keeps the last requests and answers, and a session could read another project's",
        "captureBuffer: 0",
        "# Every request needs this key (llama-swap 179 or newer); bonsai and the agent send it.",
        f"apiKeys: [{_yaml_str(api_key())}]",
        "",
        "models:",
    ]
    for p in profiles:
        command = server_command(p, cfg.find_llama_server(settings, p.gguf.runtime),
                                 cfg.find_model(settings, p.file), template=template_copy(p.model))
        lines += [
            f"  {p.model_id}:",
            f"    name: {_yaml_str(f'{p.model_name} ({p.name}: {p.label})')}",
            "    cmd: |",
            "      " + " ".join(shlex.quote(a) if a != "${PORT}" else a for a in command),
            "    proxy: http://127.0.0.1:${PORT}",
            f"    ttl: {ttl}",
        ]
        if p.gguf.runtime == "splash":
            lines.append("    checkEndpoint: /ready")
        if server_env(p):
            lines += ["    env:", *(f"      - {_yaml_str(e)}" for e in server_env(p))]
    return "\n".join(lines) + "\n"


# --------------------------------------------------------------------------
# HTTP helpers

def _request(settings: Settings, path: str, body: bytes | None = None, method: str = "GET") -> urllib.request.Request:
    headers = {"Accept": "application/json"}
    key = api_key(create=False)     # a server bonsai started has one; asking must not make one
    if key:
        headers["Authorization"] = f"Bearer {key}"
    if body is not None:
        headers["Content-Type"] = "application/json"
    return urllib.request.Request(settings.base_url + path, data=body, method=method, headers=headers)


def call(settings: Settings, path: str, body: dict | None = None, method: str = "", timeout: float = 2.0):
    """One request to the model server; the parsed JSON answer (or the text). Raises like urllib."""
    data = json.dumps(body).encode() if body is not None else None
    req = _request(settings, path, data, method or ("POST" if data is not None else "GET"))
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read()
    try:
        return json.loads(raw or b"null")
    except ValueError:
        return raw.decode("utf-8", "replace")


def is_up(settings: Settings, timeout: float = 2.0) -> bool:
    """Does bonsai's model server answer? Another program on its port may answer too, but not
    with a list of models."""
    try:
        return "data" in (call(settings, "/v1/models", timeout=timeout) or {})
    except (OSError, urllib.error.URLError, ValueError, TypeError):
        return False


def served_models(settings: Settings) -> list[str]:
    try:
        data = call(settings, "/v1/models")
        return [m.get("id", "?") for m in data.get("data", [])]
    except (OSError, urllib.error.URLError, ValueError, AttributeError):
        return []


def running_models(settings: Settings) -> list[dict]:
    """llama-swap's /running: [{'model': 'bonsai-lite', 'state': 'ready'}, …]."""
    try:
        data = call(settings, "/running")
        return list(data.get("running") or [])
    except (OSError, urllib.error.URLError, ValueError, AttributeError):
        return []


def error_detail(body: str) -> str:
    """The message in an error response: llama-swap and llama-server wrap it in JSON, e.g.
    {"src": "llama-swap", "error": {"message": "…", "type": "server_error", …}}."""
    try:
        data = json.loads(body)
        err = data.get("error") if isinstance(data, dict) else None
        msg = err.get("message") if isinstance(err, dict) else err if isinstance(err, str) else None
        if msg:
            return " ".join(str(msg).split())[:200]
    except ValueError:
        pass
    return " ".join(body.split())[:200]


def load_model(settings: Settings, model_id: str, timeout: float = 600) -> float:
    """Send a 1-token request so llama-swap loads `model_id`. Returns seconds taken."""
    start = time.monotonic()
    try:
        call(settings, "/v1/chat/completions", {"model": model_id, "max_tokens": 1,
                                               "messages": [{"role": "user", "content": "ping"}]}, timeout=timeout)
    except urllib.error.HTTPError as exc:
        detail = error_detail(exc.read().decode("utf-8", "replace"))
        raise ServerError(f"loading {model_id} failed (HTTP {exc.code}): {detail}") from None
    except (OSError, urllib.error.URLError) as exc:
        raise ServerError(f"loading {model_id} failed: {exc}") from None
    return time.monotonic() - start


def unload_all(settings: Settings) -> None:
    try:
        call(settings, "/api/models/unload", method="POST", timeout=30)
    except (OSError, urllib.error.URLError, ValueError):
        pass


# --------------------------------------------------------------------------
# Process management

def pid_file() -> Path:
    return cfg.state_dir() / "server.json"


def log_file() -> Path:
    return cfg.log_dir() / "server.log"


LOG_LIMIT = 10 * 2**20   # bytes; past this, a log moves to <name>.1 and starts again


def trim_log(path: Path, limit: int = LOG_LIMIT) -> bool:
    """Keep a log from growing forever: past `limit` its content moves to <name>.1 (replacing
    the one before) and the log starts empty, so at most about twice `limit` is kept. In
    place (copy, then truncate), so a server still appending to it carries on in the fresh
    file. Returns True if it trimmed."""
    try:
        if path.stat().st_size <= limit:
            return False
        shutil.copyfile(path, path.with_name(path.name + ".1"))
        with open(path, "r+b") as fh:
            fh.truncate(0)
        return True
    except OSError:
        return False


# Lines that repeat on every failed request and hide the ones that say why
LOG_NOISE = re.compile(r"non-200 response|periodic check|recording partial metrics|accepted +\d+/ *\d+ draft tokens")


def log_tail(lines: int = 10) -> list[str]:
    """The last informative lines of the server log, without colour codes or repeats."""
    try:
        with open(log_file(), "rb") as fh:
            fh.seek(0, 2)
            fh.seek(max(0, fh.tell() - 65536))
            text = fh.read().decode("utf-8", "replace")
    except OSError:
        return []
    from . import ui
    out = []
    for line in text.splitlines():
        line = ui.safe(ui.strip_ansi(line)).strip()
        if line and not LOG_NOISE.search(line) and (not out or out[-1] != line):
            out.append(line)
    return out[-lines:]


def model_processes() -> list[tuple[int, float, str]]:
    """llama-server processes bonsai started, found by the `--alias bonsai-…` on their command
    line (also one stuck while loading, which listens on no port): (pid, GB resident, model).
    Splash's two, its server and its engine, by the folder they run from.
    -ww: macOS's ps cuts lines at the terminal's width otherwise, and the alias with them."""
    try:
        out = subprocess.run(["ps", "-axwwo", "pid=,rss=,command="], capture_output=True, text=True,
                             timeout=10).stdout
    except (OSError, subprocess.SubprocessError):
        return []
    found = []
    for line in out.splitlines():
        parts = line.split(None, 2)
        splash = f"{re.escape(str(cfg.splash_dir()))}/(?:python|engine)/.*?(splash)"
        if len(parts) == 3 and parts[0].isdigit() and ("llama-server" in parts[2] or re.match(splash, parts[2])):
            m = re.search(r"--alias\s+(bonsai-\S+)", parts[2]) or re.match(splash, parts[2])
            if m and int(parts[0]) != os.getpid():
                found.append((int(parts[0]), int(parts[1]) * 1024 / 2**30 if parts[1].isdigit() else 0.0, m.group(1)))
    return found


def model_footprint() -> int:
    """The footprint of the model processes bonsai started, in bytes. Their caches in
    ordinary memory count; whether the GPU buffers (KV cache, compute) do as well is
    for the debug-16g suite's benchmarks to show. The mapped weights don't."""
    return sum(process_footprint(pid) for pid, _, _ in model_processes())


def swap_config_file() -> Path:
    return cfg.state_dir() / "llama-swap.yaml"


def _read_pidinfo() -> dict:
    try:
        return json.loads(pid_file().read_text())
    except (OSError, ValueError):
        return {}


def _own_pid() -> int:
    """The llama-swap bonsai started, if it still runs; else 0."""
    info = _read_pidinfo()
    pid = int(info.get("pid") or 0)
    return pid if proc.pid_alive(pid, info.get("started") or 0) and is_own_process(pid) else 0


def parse_llama_version(text: str) -> tuple[int | None, str]:
    """('version: 12720 (33aeb17)') -> (12720, '33aeb17').

    Builds made outside llama.cpp's release pipeline (local builds, some
    bundled ones) report a placeholder number such as 0 or 1; those count as unknown.
    """
    # newer builds name the build: 'version: b12368 (build 12368, commit cefef7c9d)',
    # Homebrew's 'version: 1.1.1 (build 12977, commit 1579b0254)'
    m = re.search(r"version:.*?\(build\s+(\d+),\s*commit\s+([0-9a-f]{6,})", text)
    if not m:
        m = re.search(r"version:\s*(\d+)(?:\s*\(([0-9a-f]{6,})\))?", text)
    if not m:
        return None, ""
    build = int(m.group(1))
    return (build if build >= 1000 else None), (m.group(2) or "")


@lru_cache(maxsize=None)
def llama_build(path: Path) -> tuple[int | None, str]:
    """(build number, commit) of a llama-server; None and "" where it doesn't say."""
    try:
        res = subprocess.run([str(path), "--version"], capture_output=True, text=True, timeout=20)
    except (OSError, subprocess.SubprocessError):
        return None, ""
    return parse_llama_version(res.stdout + res.stderr)


def unavailable(settings: Settings, profile: Profile) -> str:
    """Why the model server can't run `profile` here, with the fix ('' if it can)."""
    gguf, model = profile.gguf, MODELS[profile.model]
    fix = ("bonsai setup" if profile.file in settings.model_files()
           else f"bonsai setup --model {model.key}" if profile.file in settings.model_files(model.key)
           else f"bonsai setup --download {profile.file}")
    llama_server = cfg.find_llama_server(settings, gguf.runtime)
    if not llama_server:
        if gguf.runtime == "prismml":
            return f"profile {profile.tag} needs PrismML's llama.cpp; run `{fix}`"
        if gguf.runtime == "splash":
            return f"profile {profile.tag} needs Splash; run `{fix}`"
        return "llama-server not found; run `bonsai setup` (or `brew install llama.cpp`)"
    if not cfg.find_model(settings, profile.file):
        return f"{gguf.name}{' or its draft model' if gguf.draft else ''} not found; run `{fix}` to download it"
    build = llama_build(llama_server)[0] if gguf.runtime == "upstream" and model.min_build else None
    if build and build < model.min_build:
        return (f"{model.name} needs llama.cpp build {model.min_build} or later, this llama-server is "
                f"{build}; run `brew upgrade llama.cpp`")
    return ""


def require_swap(settings: Settings) -> Path:
    llama_swap = cfg.find_llama_swap(settings)
    if not llama_swap:
        raise ServerError("llama-swap not found; run `bonsai setup` "
                          "(or `brew install mostlygeek/llama-swap/llama-swap`)")
    return llama_swap


def prepare(settings: Settings, only: Profile | None = None) -> list[str]:
    """Write llama-swap's config for the profiles that can run here (`only`: for that one), and
    return the command that starts it. Raises ServerError."""
    llama_swap = require_swap(settings)
    profiles = [only] if only else settings.every_profile()
    servable = [p for p in profiles if not unavailable(settings, p)]
    if not servable:
        first = only or settings.profiles_of().get(settings.default_profile) or profiles[0]
        raise ServerError(unavailable(settings, first))
    path = swap_config_file()
    path.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)   # it holds the API key
    with os.fdopen(fd, "w") as fh:
        fh.write(swap_config(settings, servable))
    os.chmod(path, 0o600)
    return [str(llama_swap), "-config", str(path), "-listen", f"127.0.0.1:{settings.port}"]


def template_copy(model: str) -> Path | None:
    """The model's bundled chat template, copied next to the server config (None if it uses
    the GGUF's own). The server must not refer to a file inside the installed package:
    reinstalling or upgrading bonsai deletes that, and every model process the running server
    starts afterwards fails at once."""
    if not MODELS[model].template:
        return None
    src = cfg.package_data(MODELS[model].template)
    dest = cfg.state_dir() / src.name
    text = src.read_bytes()
    if not dest.exists() or dest.read_bytes() != text:
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(text)
    return dest


def missing_files() -> list[str]:
    """Files the current server config refers to (llama-server, model, chat template) that are
    gone, e.g. after reinstalling bonsai or llama.cpp. A running llama-swap keeps its config;
    each new model process it starts would fail ("upstream command exited prematurely")."""
    try:
        text = swap_config_file().read_text()
    except OSError:
        return []
    lines, missing = text.splitlines(), []
    for i, line in enumerate(lines[:-1]):
        if line.strip() != "cmd: |":
            continue
        try:
            args = shlex.split(lines[i + 1].replace("${PORT}", "0"))
        except ValueError:
            continue
        paths = [args[0]] + [args[j + 1] for j, a in enumerate(args[:-1]) if a in ("-m", "--chat-template-file", "--model-dir", "--draft-model")]
        missing += [p for p in paths if not Path(p).exists() and p not in missing]
    return missing


def start_detached(settings: Settings, only: Profile | None = None, wait: float = 30) -> int:
    """Start llama-swap in its own session (survives Ctrl-C and closing the terminal)."""
    command = prepare(settings, only)
    log = log_file()
    log.parent.mkdir(parents=True, exist_ok=True)
    trim_log(log)
    pinned = only.model_id if only else None        # what `bonsai status` shows it pinned to
    with open(log, "ab") as out:
        out.write(f"\n=== bonsai start {time.strftime('%Y-%m-%d %H:%M:%S')} "
                  f"(only={pinned or 'all'}) ===\n".encode())
        child = subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=out,
                                 stderr=subprocess.STDOUT, start_new_session=True, close_fds=True)
    pid_file().write_text(json.dumps({"pid": child.pid, "port": settings.port, "only": pinned,
                                      "started": time.time()}) + "\n")
    deadline = time.monotonic() + wait
    while time.monotonic() < deadline:
        if is_up(settings, 1):
            return child.pid
        if child.poll() is not None:
            others = [pid for pid in proc.listening(settings.port) if pid != child.pid]
            if others:
                raise ServerError(f"port {settings.port} is taken by {process_name(others[0]) or 'another program'} "
                                  f"(pid {others[0]}); end that, or set another \"port\" in {Settings.path()}")
            raise ServerError(f"llama-swap exited with code {child.returncode}; see {log}")
        time.sleep(0.25)
    child.terminate()       # or the next start would find its port taken
    raise ServerError(f"llama-swap did not answer on port {settings.port} within {wait:.0f}s; see {log}")


def current_mode() -> str | None:
    """'all', the profile's model id when pinned (bonsai-qwen-35b-fast), or None if we did not start it."""
    return (_read_pidinfo().get("only") or "all") if _own_pid() else None


def server_pid(settings: Settings) -> int | None:
    return _own_pid() or next(iter(proc.listening(settings.port)), None)


OWN_PROGRAMS = ("llama-swap", "llama-server")


def process_name(pid: int) -> str:
    """Executable name of a running process ('' if unknown)."""
    try:
        out = subprocess.run(["ps", "-o", "comm=", "-p", str(pid)], capture_output=True, text=True,
                             timeout=5).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ""
    return os.path.basename(out)


def is_own_process(pid: int) -> bool:
    """Only llama-swap, llama-server and bonsai's copy of Splash are ever signalled: a port or a
    stale pid file can belong to an unrelated program (another dev server, or a reused pid)."""
    return any(name in process_name(pid) for name in OWN_PROGRAMS) or pid in {p for p, _, _ in model_processes()}


def stop(settings: Settings, timeout: float = 15) -> bool:
    """Stop llama-swap and any orphaned llama-server children. True if something ran."""
    was_up = is_up(settings, 1)
    if was_up:
        unload_all(settings)
    # A hard-killed llama-swap can leave its llama-server behind, holding memory, perhaps still
    # loading (no port yet): found by bonsai's model alias.
    pids = {*proc.listening(settings.port), _own_pid(), *(pid for pid, _, _ in model_processes())} - {0, os.getpid()}
    targets = {p for p in pids if is_own_process(p)}
    for pid in targets:
        try:
            os.kill(pid, signal.SIGTERM)
        except (ProcessLookupError, PermissionError):
            pass
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline and any(proc.pid_alive(p) for p in targets):
        time.sleep(0.25)
    for pid in targets:
        if proc.pid_alive(pid):
            try:
                os.kill(pid, signal.SIGKILL)
            except (ProcessLookupError, PermissionError):
                pass
    pid_file().unlink(missing_ok=True)
    return bool(targets) or was_up
