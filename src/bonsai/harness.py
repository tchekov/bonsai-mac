"""The agent harness: Pi. How to install it, fence it in, start a session and read its events.

Everything else (the task loop, guards, statistics, logs, `bonsai watch`, eval runs) reads the
events in the shape PiAdapter gives them. Runs record the harness's name: up to 0.7 bonsai also
ran on Kilo.

Pi sessions are deliberately lean: one model, a small tool set, no MCP
servers, skills, prompt templates, project context files or extensions but bonsai's own
(data/pi-output.js), and an agent directory outside the project that bonsai rebuilds before every start.
Pi talks to one localhost port, the model server's or a cloud model's gateway
(cloud.py), and the sandbox opens no other.
"""
from __future__ import annotations

import hashlib
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import time
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from . import config as cfg
from . import cloud, gitsafe, sandbox, server, ui
from .models import PROVIDER, Profile
from .plan import TARGET_PCT, PlanError, check_dirs, ensure_dir, open_for_write, read_text_safe

CONTEXT_MARGIN = 2048         # tokens: end a session this far before its limit

NAME = "pi"                   # as runs record it
PI_VERSION = "1.11.0"         # what `bonsai setup` installs: the one bonsai's own runs used last
INSTALL_COMMAND = ("npm", "install", "-g", "--ignore-scripts", f"@earendil-works/pi-coding-agent@{PI_VERSION}")
PI_MIN_NODE = (22, 19)
PI_TOOLS = "bash,read,grep,find,ls,edit,write"
PI_THINKING = ("off", "minimal", "low", "medium", "high", "xhigh", "max")
PI_SESSION_PREFIX = "bonsai-"
PI_STATE = Path(".bonsai") / "harness" / "pi"     # task sessions, in the project
# Pi's own prompt (~1K), its seven tool definitions and the worker prompt, measured as the
# cached part of the first request of a session (harness-16g: 3.5K plus the session's prompt).
PI_PROMPT_TOKENS = 4_000
# Room a Pi step needs after the reasoning budget: the answer or tool call. The largest
# step of the harness-16g Pi runs (output plus the tool result after it) added 6.5K.
PI_ANSWER_RESERVE = 2048
# Pi asks for no more tokens than the window has left, less this (CONTEXT_SAFETY_TOKENS in pi-ai).
PI_WINDOW_MARGIN = 4096
SESSION_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,127}")
# What git reads from ~/.config/git (and nothing else there: `credentials` holds tokens)
GIT_SETTINGS = ("config", "ignore", "attributes")
# How a model server says a request no longer fits (llama-server, Splash and the usual providers)
OVERFLOW = re.compile(r"exceeds? the (?:available context size|context window)|context[_ ]length[_ ]exceeded"
                      r"|maximum context length|prompt is too long", re.I)

TUI_ENV = ("COLORTERM", "TERM_PROGRAM", "TERM_PROGRAM_VERSION", "TERMINFO", "EDITOR", "VISUAL",
           "ITERM_SESSION_ID", "KITTY_WINDOW_ID", "WEZTERM_PANE", "GHOSTTY_RESOURCES_DIR")


class HarnessError(RuntimeError):
    pass


@dataclass
class Launch:
    """How to start Pi: the command, its environment and folder.

    A session (task or eval) runs in RPC mode: `prompt` goes in on stdin, which stays open for
    steering messages (steer.py) until the agent has settled. `local_ports`: ports the agent's own
    servers may use; one still running when the session ends is stopped."""
    argv: list[str]
    cwd: Path
    env: dict | None = None     # None: bonsai's own
    prompt: str = ""
    session_id: str = ""
    local_ports: tuple[int, ...] = ()
    model: str = ""             # both as the session's record names them
    profile: str = ""


def executable() -> Path | None:
    found = shutil.which("pi")
    return Path(found) if found else None


def version() -> str | None:
    try:
        return (Path.home() / ".pi/agent/install/current-version").read_text().strip() or None
    except OSError:
        pass
    exe = executable()
    if not exe:
        return None
    try:
        out = subprocess.run([str(exe), "--version"], capture_output=True, text=True, timeout=20)
    except (OSError, subprocess.SubprocessError):
        return None
    m = re.search(r"\d+\.\d+\.\d+", out.stdout + out.stderr)
    return m.group(0) if m else None


def require() -> Path:
    """Pi's executable, or stop (exit 1) with what to do."""
    exe = executable()
    if exe is None:
        ui.fail(f"Pi is not installed: `{' '.join(INSTALL_COMMAND)}`")
        raise SystemExit(1)
    return exe


def context_limit(window: Profile | cloud.CloudModel) -> int:
    """Tokens at which a task session ends and the next resumes from the checkpoint.

    bonsai turns Pi's compaction off for tasks, so only the next step has to fit: its reasoning
    (capped by the local server) and an answer or tool call; a whole answer where nothing caps the
    reasoning (a cloud model). A step that overflows anyway fails with a context error, which ends
    the session the same way."""
    step = window.output
    if window.reasoning_budget > 0:
        step = min(step, window.reasoning_budget + PI_ANSWER_RESERVE)
    return window.context - step - CONTEXT_MARGIN


def room(window: Profile | cloud.CloudModel) -> int:
    """Tokens a session has for the conversation: its limit less Pi's own prompt."""
    return context_limit(window) - PI_PROMPT_TOKENS


def node_version() -> tuple[int, ...] | None:
    node = shutil.which("node")
    if not node:
        return None
    try:
        out = subprocess.run([node, "--version"], capture_output=True, text=True, timeout=10).stdout
    except (OSError, subprocess.SubprocessError):
        return None
    m = re.match(r"v?(\d+)\.(\d+)", out.strip())
    return (int(m.group(1)), int(m.group(2))) if m else None


def is_overflow(message: str) -> bool:
    """Does an error say the request no longer fits in the context window?"""
    return bool(OVERFLOW.search(message or ""))


# --------------------------------------------------------------------------
# Pi: per-project agent directory, sandbox, command lines

def config_root(project: Path) -> Path:
    """bonsai's Pi folders for one project, outside it: ~/.local/state/bonsai/pi/<name>-<hash>.

    Pi loads extensions, MCP servers, skills and a SYSTEM.md from its agent directory.
    Inside the project, a cloned repository could ship them and the agent could plant
    them for its next session; out here neither can, and bonsai rebuilds the folder
    before every start (reset_agent_dir)."""
    real = Path(os.path.realpath(project))
    key = hashlib.sha256(str(real).encode()).hexdigest()[:12]
    name = re.sub(r"[^A-Za-z0-9._-]+", "-", real.name)[:40].strip("-.") or "project"
    return cfg.state_dir() / "pi" / f"{name}-{key}"


PROJECT_FILE = "project"   # in a config root: the project it belongs to (prune_config_roots)


def forget_project(project: Path) -> bool:
    """Delete a project's Pi folders (its config and `bonsai code` sessions). True if any."""
    root = config_root(project)
    if not root.is_dir() or root.is_symlink():
        return False
    shutil.rmtree(root, ignore_errors=True)
    return True


def prune_config_roots() -> int:
    """Delete the Pi folders of projects that no longer exist (finished eval runs' clones,
    deleted folders). Returns how many went."""
    base = cfg.state_dir() / "pi"
    gone = 0
    try:
        entries = list(os.scandir(base))
    except OSError:
        return 0
    for entry in entries:
        if not entry.is_dir(follow_symlinks=False):
            continue
        try:
            project = Path((Path(entry.path) / PROJECT_FILE).read_text().strip())
        except OSError:
            continue        # not ours, or from before this file: leave it
        if project.is_absolute() and not project.exists():
            shutil.rmtree(entry.path, ignore_errors=True)
            gone += 1
    return gone


def agent_dir(project: Path, kind: str = "task") -> Path:
    """Pi's --agent-dir: models.json, settings.json, the worker prompt; Pi writes its
    auth store and locks here too."""
    return config_root(project) / kind


def session_dir(project: Path, kind: str = "task") -> Path:
    """Task sessions stay with the project (a run deletes them when it ends); `bonsai code`
    keeps its sessions with its config, so `--continue` works and the project stays clean."""
    return project / PI_STATE / "sessions" if kind == "task" else agent_dir(project, kind) / "sessions"


def tmp_dir(project: Path, kind: str = "task") -> Path:
    return agent_dir(project, kind) / "tmp"


def _write(project: Path, path: Path, text: str) -> None:
    # Pi can write its agent directory: do not write through links planted there
    # (the same rule as plan.write_text_safe). The config root itself is not writable to it.
    root = config_root(project)
    ensure_dir(root, path.parent)
    with open_for_write(path, root) as fh:
        fh.write(text)


def reset_agent_dir(project: Path, kind: str = "task", keep_scratch: bool = False) -> Path:
    """Empty Pi's agent directory except its sessions: whatever a session left there
    (an extension, a SYSTEM.md, a link) is gone before the next one starts. `keep_scratch`: its
    throwaway files stay too, for a conversation that goes on and knows them."""
    root = config_root(project)
    cfg.state_dir().mkdir(parents=True, exist_ok=True)
    ensure_dir(cfg.state_dir(), root)
    with open_for_write(root / PROJECT_FILE, cfg.state_dir()) as fh:
        fh.write(os.path.realpath(project) + "\n")
    directory = agent_dir(project, kind)
    if directory.is_symlink():
        directory.unlink()
    ensure_dir(root, directory)
    kept = ("sessions", tmp_dir(project, kind).name) if keep_scratch else ("sessions",)
    for entry in os.scandir(directory):
        if entry.name in kept and entry.is_dir(follow_symlinks=False):
            continue
        path = Path(entry.path)
        if entry.is_dir(follow_symlinks=False):
            shutil.rmtree(path, ignore_errors=True)
        else:
            try:
                path.unlink()
            except OSError:
                pass
    return directory


def ensure_pi_config(project: Path, settings: cfg.Settings, target, worker_prompt: bool = True,
                     kind: str = "task", compact: bool = True, keep_scratch: bool = False) -> Path:
    """Rebuild Pi's agent directory for this project: one model, lean settings and, for tasks,
    the worker prompt."""
    window = target.window
    provider, model_id = target.model_ref.split("/", 1)
    model = {"id": model_id, "name": model_id, "reasoning": True,
             "contextWindow": window.context, "maxTokens": window.output}
    if target.profile is not None and not compact:
        # bonsai ends these sessions itself and leaves room for one more step (context_limit). Pi's
        # margin took that room: in the first 16g-jobs round, 9 of 276 sessions lost their last edit
        # or command, cut off at 45K of 48K. The margin is for services that count tokens in another
        # way; here the server stops at the real window.
        model["contextWindow"] += PI_WINDOW_MARGIN
    if target.profile is not None:
        base = f"{settings.base_url}/v1"
        p = target.profile
        model["samplingParams"] = {
            "temperature": p.temp, "top_p": p.top_p, "top_k": p.top_k, "min_p": p.min_p,
            "presence_penalty": p.presence_penalty, "repeat_penalty": p.repeat_penalty}
    else:
        base = _gateway(target).base_url
        price = target.cloud.price
        if price:       # what Pi reckons a step cost, where the service doesn't say (OpenRouter does)
            cached = price.input if price.cache_read is None else price.cache_read
            model["cost"] = {"input": price.input, "output": price.output, "cacheRead": cached,
                             "cacheWrite": price.input}
        if target.cloud.provider:
            model["compat"] = {"openRouterRouting": {"only": [target.cloud.provider], "allow_fallbacks": False}}
        elif provider == PROVIDER:
            # Pi sees a localhost address, not which service is behind it: the plainest dialect
            model["compat"] = {"supportsStore": False, "maxTokensField": "max_tokens"}
    reset_agent_dir(project, kind, keep_scratch)
    models = {
        "$schema": "https://pi.dev/schemas/models.schema.json",
        "providers": {
            provider: {
                "baseUrl": base,
                "api": "openai-completions",
                "apiKey": "${BONSAI_PI_API_KEY}",
                "models": [model],
            },
        },
    }
    lean = {
        "$schema": "https://pi.dev/schemas/settings.schema.json",
        "quietStartup": True,
        "defaultTools": PI_TOOLS.split(","),
    }
    if kind == "task":
        lean["defaultProjectTrust"] = "never"
    # Task sessions never compact: bonsai ends them first (context_limit) and the next
    # resumes from the checkpoint; so does a single eval session with --no-compact (it is ended
    # at a full context instead). Other single eval sessions and `bonsai code` compact at the
    # window less the output reserve; Pi's default (16K) would start at 32K of a 48K window.
    # The kept tail shrinks with the window.
    lean["compaction"] = ({"enabled": False} if not compact else
                          {"enabled": True, "reserveTokens": window.output + CONTEXT_MARGIN,
                           "keepRecentTokens": min(20_000, window.context // 4)})
    _write(project, agent_dir(project, kind) / "models.json", json.dumps(models, indent=2) + "\n")
    _write(project, agent_dir(project, kind) / "settings.json", json.dumps(lean, indent=2) + "\n")
    scratch = str(tmp_dir(project, kind))
    _write(project, agent_dir(project, kind) / "APPEND_SYSTEM.md",
           worker_system_prompt(scratch) if worker_prompt else session_rules(target, scratch))
    ensure_dir(config_root(project), tmp_dir(project, kind))
    if kind == "task":
        ensure_dir(project, session_dir(project, kind))
    else:
        ensure_dir(config_root(project), session_dir(project, kind))
    return agent_dir(project, kind)


SCRATCH_ANY = "`$TMPDIR` (the write tool needs the full path: `echo $TMPDIR`)"


def session_rules(target, scratch: str) -> str:
    """A few lines for Pi's APPEND_SYSTEM.md in `bonsai code` and single eval sessions, which
    don't get the worker prompt. A single sqlite-reports session read a 60 KB data file whole
    (Pi's read returns up to 50 KB) and had 10K of its 48K left before writing anything; task
    sessions, whose prompt asks for a file's size first and reads of at most 250 lines,
    didn't."""
    where = "on a local model " if target.profile is not None else ""
    return (f"You run {where}with a context window of {target.context // 1024}K tokens, and "
            "everything you read stays in it.\n\n"
            "- Check a file's size (`wc -l`) before reading it. Find code with grep, then read large "
            "files in parts with offset and limit, at most 250 lines at a time.\n"
            f"- Throwaway files go in `{scratch}`: `/tmp` is not writable.\n"
            "- This is macOS: `sed -i` needs an empty suffix (`sed -i '' …`).\n")


def worker_system_prompt(scratch: str = "") -> str:
    """The worker rules (data/worker.md), for Pi's APPEND_SYSTEM.md.
    `scratch`: the folder for throwaway files, the session's private $TMPDIR (tmp_dir).
    The sandbox refuses /tmp, and the agent's own write tool can't expand $TMPDIR, so
    the prompt names the folder itself."""
    return (cfg.package_data("worker.md").read_text().replace("{{TARGET_PCT}}", str(TARGET_PCT))
            .replace("{{SCRATCH_DIR}}", f"`{scratch}`" if scratch else SCRATCH_ANY))


def session_id(n: int) -> str:
    return f"{PI_SESSION_PREFIX}{datetime.now():%Y%m%d-%H%M%S}-{os.getpid()}-{n:02d}"


def _pi_paths() -> list[Path]:
    """Read-only paths Pi needs when $HOME is hidden by the sandbox.

    Besides its own install and Node runtime, the agent's `bonsai checkpoint`
    needs the bonsai package, its Python environment and its config, and git
    its settings. Not bonsai's state folder, which holds every project's `bonsai
    code` sessions and steering inboxes (Pi's own folder is writable, so readable),
    and of ~/.config/git not `credentials`, where git's store helper keeps tokens.
    """
    home = Path.home()
    package = Path(__file__).resolve().parent
    # An editable install's .pth names the directory that *contains* the
    # package, and Python lists that entry to find it. The sandbox hides
    # $HOME, so the package's parent must be readable too; otherwise
    # `bonsai checkpoint` dies with ModuleNotFoundError.
    paths = [home / ".pi/agent/bin", home / ".pi/agent/install", home / ".local/share/pi-node",
             home / ".local/bin", package, package.parent,
             Path(sys.prefix), Path(sys.base_prefix), Path(sys.executable).resolve().parent,
             cfg.config_dir(), package / "data",
             home / ".gitconfig", *(home / ".config/git" / f for f in GIT_SETTINGS)]
    return [p for p in paths if p.exists()]


def _gateway(target) -> cloud.Gateway:
    if target.gateway is None:
        raise HarnessError("the cloud model's gateway is not running")
    return target.gateway


def _access(settings: cfg.Settings, target) -> tuple[int, str]:
    """(port, key) of what serves `target`: the model server, or the cloud model's gateway."""
    if target.profile is not None:
        return settings.port, server.api_key()
    gateway = _gateway(target)
    return gateway.port, gateway.key


def sandbox_for(project: Path, port: int, kind: str = "task",
                local_ports: tuple[int, ...] = (), strict: bool = False) -> sandbox.Sandbox | None:
    """Best-effort fence for the whole Pi process.

    Pi has no sandbox of its own. On macOS we wrap the process in Seatbelt with
    writes only inside the project and one localhost `port` open, the model's. An eval
    problem can name `local_ports` for a server the agent builds (problem.json).
    `strict`: closed except for what sandbox.STRICT opens, as the "sandbox" setting says.
    Elsewhere there is no safe loopback-only fence, so callers must opt in with
    --unsafe-no-sandbox.
    """
    sb = sandbox.Sandbox(writable=[project, agent_dir(project, kind)], readable=_pi_paths(),
                         tmp=tmp_dir(project, kind),
                         # Loopback only: "*:<port>" would be that port on every host.
                         network=(f"localhost:{port}",),
                         protected=gitsafe.protected_paths(project), local_ports=local_ports,
                         strict=strict)
    return sb if sb.kind == "seatbelt" else None


def check_sandbox(project: Path, settings: cfg.Settings, unsafe: bool = False,
                  quiet: bool = False, kind: str = "task") -> bool:
    """Does Pi's fence work here? Says so; False: don't start."""
    strict = settings.sandbox == "strict"
    sb = sandbox_for(project, settings.port, kind, strict=strict)
    if sb is not None:
        try:
            probe = subprocess.run(sb.wrap(["/usr/bin/true"]), capture_output=True, text=True, timeout=15)
            error = "" if probe.returncode == 0 else (probe.stderr.strip() or f"exit code {probe.returncode}")
            refused = probe.returncode != 0 and sb.rules_refused()
        except (OSError, subprocess.SubprocessError) as exc:
            error, refused = str(exc), False
        if not error:
            if not quiet:
                ui.ok(("strict " if strict else "") +
                      "sandbox works: the agent writes only in the project and connects only to the model")
            return True
        if refused and not unsafe:
            ui.fail(f"macOS {platform.mac_ver()[0]} doesn't accept bonsai's {'strict ' if strict else ''}sandbox rules, "
                    "so Pi can't start")
            ui.hint(ui.shorten(error, 200))
            if strict:
                ui.hint(f'until that is fixed, put `"sandbox": "normal"` into {ui.home_path(settings.path())}')
            ui.hint("this is a bug in bonsai, not in your setup. A newer version may have the fix: "
                    "`uv tool upgrade bonsai-mac`")
            ui.hint(f"if not, please report the two lines above: {cfg.REPO_URL}/issues")
            return False
        if not unsafe:
            ui.fail(f"Pi's sandbox could not start: {ui.shorten(error, 100)}")
            ui.hint("run bonsai from a normal terminal (not inside another sandbox), in a VM, or "
                    "use --unsafe-no-sandbox")
            return False
        if not quiet:
            ui.warn("the agent's sandbox could not start; running without it (--unsafe-no-sandbox)")
        return True
    if unsafe:
        if not quiet:
            ui.warn("no sandbox for the agent on this system; running without one (--unsafe-no-sandbox)")
        return True
    ui.fail("bonsai has no sandbox for the agent on this system")
    ui.hint("Pi acts without asking, so without a sandbox it could change or read anything you can. In a VM or a "
            "throwaway account, --unsafe-no-sandbox runs it anyway")
    return False


def task_session(project: Path, settings: cfg.Settings, target, *, variant: str, title: str, message: str,
                 n: int, reopen: str = "", unsafe: bool = False, local_ports: tuple[int, ...] = ()) -> Launch:
    """Session `n` of a task loop: the worker prompt, and no compaction. `reopen`: the id of a session
    whose conversation goes on (cutoff.py)."""
    return _session(project, settings, target, reopen or session_id(n), title, message, variant, unsafe, local_ports,
                    worker_prompt=True, compact=False, keep_scratch=bool(reopen))


def single_session(project: Path, settings: cfg.Settings, target, *, variant: str, title: str, prompt: str,
                   unsafe: bool = False, compact: bool = True, local_ports: tuple[int, ...] = ()) -> Launch:
    """One eval session. `compact=False`: Pi doesn't compact, so the caller can end the session at
    a full context instead. An interrupted run's conversation goes on: Pi reopens it."""
    saved = saved_session(project)
    return _session(project, settings, target, saved or session_id(1), title, prompt, variant,
                    unsafe, local_ports, worker_prompt=False, compact=compact, keep_scratch=bool(saved))


def _session(project: Path, settings: cfg.Settings, target, sid: str, title: str, prompt: str, variant: str,
             unsafe: bool, local_ports: tuple[int, ...], **config) -> Launch:
    args = ["--mode", "rpc", "--no-approve", "--no-extensions", "--no-mcp", "--no-skills",
            "--no-prompt-templates", "--no-context-files", "--tools", PI_TOOLS,
            "--extension", str(cfg.package_data("pi-output.js")),       # still loaded with --no-extensions
            "--session-id", sid, "--name", title[:100]]
    launch = _launch(project, settings, target, "task", args, variant, unsafe, local_ports, **config)
    launch.prompt, launch.session_id = prompt, sid
    return launch


def code_session(project: Path, settings: cfg.Settings, target, *, variant: str = "", unsafe: bool = False,
                 extra: list[str] | None = None) -> Launch:
    """Pi's own interface (`bonsai code`), with its own config, so the task worker's settings and
    prompt stay as they are."""
    launch = _launch(project, settings, target, "code", [], variant, unsafe, (), extra=extra, worker_prompt=False)
    launch.env.update({k: v for k, v in os.environ.items() if k in TUI_ENV})
    return launch


def _launch(project: Path, settings: cfg.Settings, target, kind: str, args: list[str], variant: str, unsafe: bool,
            local_ports: tuple[int, ...], extra: list[str] | None = None, **config) -> Launch:
    """Pi on `target`, fenced in, with its config rebuilt. Your shell's tokens and keys stay out."""
    exe = str(require().resolve())
    port, key = _access(settings, target)
    ensure_pi_config(project, settings, target, kind=kind, **config)
    argv = [exe, *args, "--offline",
            "--agent-dir", str(agent_dir(project, kind)),
            "--session-dir", str(session_dir(project, kind)),
            "--model", target.model_ref,
            "--thinking", variant if variant in PI_THINKING else "high", *(extra or [])]
    tmp = tmp_dir(project, kind)
    env = {**sandbox.check_env(), "BONSAI_PI_API_KEY": key, "TMPDIR": str(tmp),
           "XDG_CACHE_HOME": str(tmp / "cache"), "NODE_COMPILE_CACHE": str(tmp / "cache" / "node"),
           "PYTHONDONTWRITEBYTECODE": "1", "PI_OFFLINE": "1"}
    if not unsafe:
        fence = sandbox_for(project, port, kind, local_ports=local_ports, strict=settings.sandbox == "strict")
        if fence is None:
            raise HarnessError("no Pi sandbox available; run with --unsafe-no-sandbox in a VM or throwaway account")
        argv = fence.wrap(argv)
    return Launch(argv, project, env, local_ports=tuple(local_ports), model=target.model,
                  profile=target.profile.name if target.profile else "")


def saved_session(project: Path) -> str:
    """The id of the newest session Pi keeps for this project's task runs ("" if none). A
    working copy is a fresh clone, so a single eval run finds one only when it was interrupted;
    `--session-id` then reopens it, after SIGTERM and after a kill (tried with Pi 1.8.0)."""
    try:
        files = sorted(p for p in session_dir(project).rglob(f"*_{PI_SESSION_PREFIX}*.jsonl") if p.is_file())
    except OSError:
        return ""
    sid = files[-1].stem.partition("_")[2] if files else ""
    return sid if SESSION_ID.fullmatch(sid) and ".." not in sid else ""


def can_reopen(project: Path, sid: str) -> bool:
    """Does Pi still have session `sid` of this folder? Without it (deleted, or the folder was moved),
    `--session-id` starts an empty session under that id. The id comes from logs the agent can write."""
    if not SESSION_ID.fullmatch(sid) or ".." in sid:
        return False
    try:
        for path in session_dir(project).rglob(f"*_{sid}.jsonl"):
            header = json.loads(read_text_safe(path, project).partition("\n")[0])
            if header.get("id") == sid and os.path.realpath(header["cwd"]) == os.path.realpath(project):
                return True
    except (OSError, PlanError, ValueError, KeyError, TypeError, AttributeError):
        pass
    return False


def delete_session(project: Path, sid: str) -> bool:
    """Remove a session's JSONL files. True if at least one was removed. The id comes
    from logs the agent can write, so it must look like one (no globs, no `..`)."""
    if not sid or not SESSION_ID.fullmatch(sid) or ".." in sid:
        return False
    root = session_dir(project)
    try:
        check_dirs(project, root)       # a link here would delete files outside the project
    except (OSError, PlanError):
        return False
    found = False
    try:
        for p in root.rglob(f"*{sid}*.jsonl"):
            try:
                p.unlink()
                found = True
            except OSError:
                pass
    except OSError:
        pass
    return found


# --------------------------------------------------------------------------
# Pi JSON events -> the events the rest of bonsai reads (events.py)

class PiAdapter:
    """Translate the events of Pi's RPC mode into step_finish/tool_use/text events.

    Pi doesn't name the session there, so `session_id` (the id bonsai chose) goes first; a user
    message after the first is a steering message (type "steer"). With `deltas`, an answer also comes
    piece by piece while the model writes it, as "delta" events for the terminal (events.View.stream):
    what belongs in the log are the whole ones after them."""

    def __init__(self, clock=time.monotonic, session_id: str = "", deltas: bool = False):
        self._clock = clock
        self._assistant_start: float | None = None
        self._first_token: float | None = None
        self._tool_calls: dict[str, tuple[str, dict]] = {}
        self._session_id = session_id
        self._deltas = deltas
        self._writing: dict[int, dict] = {}     # the tool calls of this answer: their place in it -> name, JSON, input
        self._user_messages = 0
        # What the model does right now, for the live view (it isn't logged): "reading" until its first
        # token, then "thinking" or "writing"; since when (time.monotonic); the tokens of this answer.
        self.now: tuple[str, float, int] = ("reading", time.monotonic(), 0)

    def feed(self, ev: dict) -> list[dict]:
        out = []
        if self._session_id:
            out.append({"type": "session", "sessionID": self._session_id, "timestamp": int(time.time() * 1000)})
            self._session_id = ""
        return out + self._feed(ev.get("type"), ev)

    def _feed(self, kind, ev: dict) -> list[dict]:
        if kind == "response":
            if ev.get("success") is False:
                return [_error(f"Pi refused `{ev.get('command')}`: {ev.get('error') or 'no reason given'}", None)]
            return []
        if kind == "message_start":
            msg = ev.get("message") or {}
            if msg.get("role") == "assistant":
                self._assistant_start = self._clock()
                self._first_token = None
                self._writing = {}
            return []
        if kind == "message_update":
            # Pi's assistant message timestamp stays at the start, so measure
            # decode speed from the first streamed token to the message end.
            if self._first_token is None:
                delta = (ev.get("assistantMessageEvent") or {}).get("type") or ""
                if str(delta).endswith("_delta"):
                    self._first_token = self._clock()
            self._streamed(ev)
            return self._delta(ev.get("assistantMessageEvent") or {}) if self._deltas else []
        if kind == "message_end":
            msg = ev.get("message") or {}
            if msg.get("role") == "user":
                self._user_messages += 1
                if self._user_messages > 1:
                    text = "\n".join(str(b.get("text") or "") for b in msg.get("content") or []
                                     if isinstance(b, dict) and b.get("type") == "text")
                    return [{"type": "steer", "timestamp": _ms(msg.get("timestamp")),
                             "part": {"type": "steer", "text": text.strip()}}]
                return []
            if msg.get("role") != "assistant":
                return []
            self.now = ("reading", time.monotonic(), 0)
            return self._assistant(msg)
        if kind in ("tool_execution_start", "tool_execution_update"):
            # tool_execution_end has the result but not the arguments.
            call_id = str(ev.get("toolCallId") or "")
            if call_id and call_id not in self._tool_calls:
                args = ev.get("args") if isinstance(ev.get("args"), dict) else {}
                self._tool_calls[call_id] = (ev.get("toolName") or "?", args)
                # The runner times running tools (session.tool_limit): a command that never
                # ends sends nothing else, and Pi's bash has no timeout of its own.
                name = _tool_name(ev.get("toolName") or "?")
                return [{"type": "tool_start", "timestamp": int(time.time() * 1000),
                         "part": {"tool": name, "callID": call_id,
                                  "state": {"status": "running", "input": _tool_input(name, args)}}}]
            return []
        if kind == "tool_execution_end":
            self.now = ("reading", time.monotonic(), 0)
            return [self._tool(ev)]
        if kind == "compaction_end":
            if ev.get("result"):
                return [{"type": "text", "part": {"type": "compaction"},
                         "timestamp": _ms(ev.get("timestamp"))}]
            if ev.get("errorMessage"):
                return [_error(ev["errorMessage"], ev.get("timestamp"))]
            return []
        if kind == "auto_retry_end" and ev.get("success") is False:
            return [_error(ev.get("finalError") or "the request failed after retries", ev.get("timestamp"))]
        return []

    def _streamed(self, ev: dict) -> None:
        """Count a piece of an answer: llama.cpp sends one per token; a cloud model's can hold several,
        but some services say how many it has been."""
        kind = str((ev.get("assistantMessageEvent") or {}).get("type") or "")
        if not kind.endswith("_delta"):
            return
        doing, since, n = self.now
        want = "thinking" if kind == "thinking_delta" else "writing"
        said = (ev.get("usage") or {}).get("output")
        self.now = (want, since if doing == want else time.monotonic(),
                    max(n + 1, said if isinstance(said, int) else 0))

    def _delta(self, piece: dict) -> list[dict]:
        """A piece of the answer as a "delta" event. A tool call's always has the whole call so far."""
        kind, index = str(piece.get("type") or ""), piece.get("contentIndex") or 0
        text = str(piece.get("delta") or "")
        if kind in ("text_delta", "thinking_delta"):
            part = {"type": "text" if kind == "text_delta" else "reasoning", "text": text}
        elif kind in ("toolcall_start", "toolcall_delta"):
            call = self._writing.setdefault(index, {"name": piece.get("toolName") or "?", "json": "", "input": {}})
            call["json"] += text
            args = _json_so_far(call["json"])
            if args is not None:
                call["input"] = _tool_input(_tool_name(call["name"]), args)
            part = {"type": "tool", "tool": _tool_name(call["name"]),
                    "state": {"status": "pending", "input": call["input"]}}
        else:
            return []
        return [{"type": "delta", "part": {**part, "index": index}}]

    def _assistant(self, msg: dict) -> list[dict]:
        """A message's events: its thinking and text, then its step_finish. One that ended in an
        error was no step: Pi exits with 0 even when the model never answered, so a session
        without steps is how the runner knows that it failed (session.RunResult.failed)."""
        ts = _ms(msg.get("timestamp"))
        out = []
        for block in msg.get("content") or []:
            if not isinstance(block, dict):
                continue
            if block.get("type") == "text" and block.get("text"):
                out.append({"type": "text", "part": {"type": "text", "text": block["text"]},
                            "timestamp": ts})
            elif block.get("type") == "thinking" and block.get("thinking"):
                out.append({"type": "reasoning", "part": {"type": "reasoning", "text": block["thinking"]},
                            "timestamp": ts})
        usage = msg.get("usage") or {}
        input_tokens = int(usage.get("input") or 0)
        output_tokens = int(usage.get("output") or 0)
        cache = int(usage.get("cacheRead") or 0) + int(usage.get("cacheWrite") or 0)
        total = int(usage.get("totalTokens") or (input_tokens + cache + output_tokens))
        generation = 0.0
        ended = self._clock()
        started = self._first_token if self._first_token is not None else self._assistant_start
        if started is not None and ended > started and output_tokens:
            generation = output_tokens / (ended - started)
        self._assistant_start = None
        self._first_token = None
        cost = (usage.get("cost") or {}).get("total") or 0
        reason = msg.get("stopReason")
        if reason != "error":
            out.append({"type": "step_finish", "timestamp": ts, "part": {
                "reason": str(reason or ""),        # "length": cut off at the output limit
                "tokens": {"total": total, "input": input_tokens, "output": output_tokens,
                           "cache": {"read": int(usage.get("cacheRead") or 0),
                                     "write": int(usage.get("cacheWrite") or 0)}},
                "cost": cost, "metrics": {"generation": round(generation, 2)}}})
        if reason in ("error", "aborted"):
            out.append(_error(msg.get("errorMessage") or reason, ts))
        return out

    def _tool(self, ev: dict) -> dict:
        call_id = str(ev.get("toolCallId") or "")
        started_name, started_args = self._tool_calls.pop(call_id, (None, {}))
        raw_name = ev.get("toolName") or started_name or "?"
        name = _tool_name(raw_name)
        args = ev.get("args") if isinstance(ev.get("args"), dict) else started_args
        result = ev.get("result") or {}
        content = result.get("content") if isinstance(result, dict) else None
        output = ""
        if isinstance(content, list):
            output = "\n".join(str(b.get("text") or "") for b in content if isinstance(b, dict))
        elif content:
            output = str(content)
        details = result.get("details") if isinstance(result, dict) else None
        structured = result.get("structuredContent") if isinstance(result, dict) else None
        meta = {}
        code = None
        if isinstance(structured, dict) and "exit_code" in structured:
            code = structured.get("exit_code")
        elif isinstance(details, dict) and "exitCode" in details:
            code = details.get("exitCode")
        try:
            if code is not None:
                meta["exit"] = int(code)
        except (TypeError, ValueError):
            pass
        if isinstance(details, dict):
            diff = details.get("diff") or details.get("patch")
            if diff:
                meta["diff"] = str(diff)
        try:
            if ev.get("durationMs") is not None:
                meta["duration_ms"] = max(0, int(ev["durationMs"]))
        except (TypeError, ValueError):
            pass
        state = {"status": "error" if ev.get("isError") else "completed",
                 "input": _tool_input(name, args),
                 "output": output,
                 "metadata": meta}
        if ev.get("isError"):
            first = next((l for l in output.splitlines() if l.strip()), "failed")
            state["error"] = first
        return {"type": "tool_use", "timestamp": _ms(ev.get("timestamp")),
                "part": {"tool": name, "callID": call_id, "state": state}}


_JSON_TOKEN = re.compile(r'"(?:[^"\\]|\\.)*("?)|[{}\[\]]', re.S)


def _json_so_far(text: str) -> dict | None:
    """The first part of a JSON object, read as if it ended there: a string that goes on is cut off.
    None where that makes no sense (after a comma, say)."""
    end, brackets = "", []
    for m in _JSON_TOKEN.finditer(text):
        token = m.group()
        if token in ("{", "["):
            brackets.append("}" if token == "{" else "]")
        elif token in ("}", "]"):
            brackets = brackets[:-1]
        elif not m.group(1):
            text, end = text[:m.end()], '"'     # without the backslash of an escape that is half there
    try:
        value = json.loads(text + end + "".join(reversed(brackets)))
    except (ValueError, RecursionError):
        return None
    return value if isinstance(value, dict) else None


def _tool_name(name: str) -> str:
    return {"find": "glob", "ls": "list"}.get(name, name)


def _tool_input(name: str, args: dict) -> dict:
    path = args.get("path") or args.get("file_path") or args.get("filePath")
    if name in ("read", "edit", "write") and path:
        out = dict(args)
        out["filePath"] = path
        return out
    if name == "glob":
        return {"pattern": args.get("pattern") or args.get("glob") or "",
                "path": path or args.get("path")}
    if name == "list":
        return {"path": path or "."}
    return args


def _error(message, timestamp=None) -> dict:
    return {"type": "error", "timestamp": _ms(timestamp) if timestamp else int(time.time() * 1000),
            "error": {"data": {"message": str(message)}}}


def _ms(value) -> int:
    if isinstance(value, (int, float)):
        return int(value)
    return int(time.time() * 1000)
