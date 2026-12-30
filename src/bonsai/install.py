"""`bonsai setup`: everything needed to go from a fresh Mac to a working agent.

Idempotent: re-running it only fixes what is missing or outdated.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import time
from pathlib import Path

from . import config as cfg
from . import garden, harness, machine, models, runners, server, ui
from .clihelp import command_rows
from .config import Settings
from .models import FILES, MODELS

MIN_LLAMA_SWAP = 179      # first llama-swap release that checks API keys (apiKeys)
BREW_PACKAGES = {         # program -> (package, what it is for)
    "llama-server": ("llama.cpp", "runs the model"),
    "llama-swap": ("mostlygeek/llama-swap/llama-swap", "starts the model when it is needed"),
}


def llama_swap_release(path: Path) -> int | None:
    """`llama-swap -version` → 179 (None if it can't be read)."""
    try:
        res = subprocess.run([str(path), "-version"], capture_output=True, text=True, timeout=20)
    except (OSError, subprocess.SubprocessError):
        return None
    m = re.search(r"\d+", res.stdout + res.stderr)
    return (int(m.group(0)) or None) if m else None   # dev builds say 0


# Where other apps keep their downloads. Only named before a download, never searched:
# bonsai looks for models in one folder, the one `--model-dir` picks.
OTHER_MODEL_FOLDERS = (("LM Studio", ".lmstudio/models"), ("Hugging Face", ".cache/huggingface/hub"))


def model_dir_hint(folder: Path) -> None:
    """Before the first download: where models are looked for, and how to point at a copy
    another app already has."""
    ui.hint(f"bonsai looks for models in {ui.home_path(folder)} only; if you have them already, "
            "run `bonsai setup --model-dir <their folder>`")
    for app, rel in OTHER_MODEL_FOLDERS:
        if (Path.home() / rel).is_dir():
            ui.hint(f"{app} keeps its models in ~/{rel}")


def source_label(path: Path) -> str:
    s = str(path)
    if "/homebrew/" in s or "/Cellar/" in s or s.startswith("/usr/local/bin"):
        return "Homebrew"
    return ui.home_path(path)


def run_logged(cmd: list[str], label: str) -> bool:
    """Run a noisy command behind a spinner; show its tail only on failure."""
    log = cfg.log_dir() / "setup.log"
    log.parent.mkdir(parents=True, exist_ok=True)
    server.trim_log(log)
    with ui.Spinner(label) as sp, open(log, "a") as fh:
        fh.write(f"\n$ {' '.join(cmd)}\n")
        fh.flush()
        try:
            rc = subprocess.call(cmd, stdout=fh, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL)
        except OSError as exc:
            sp.failed(f"{label}: {exc}")
            return False
        if rc != 0:
            sp.failed(f"{label} failed (exit {rc})")
            tail = log.read_text(errors="replace").splitlines()[-6:]
            for line in tail:
                ui.hint(line)
            return False
    return True


def brew_install(tool: str, assume_yes: bool) -> bool:
    pkg, purpose = BREW_PACKAGES[tool]
    if not shutil.which("brew"):
        ui.fail(f"{tool} not found and Homebrew is not installed")
        ui.hint("install Homebrew from https://brew.sh, then rerun `bonsai setup`")
        return False
    if not ui.confirm(f"{tool} ({purpose}) is missing. Install it with `brew install {pkg}`?", default=True,
                      assume_yes=assume_yes):
        ui.hint(f"install it yourself: `brew install {pkg}`")
        return False
    return run_logged(["brew", "install", pkg], f"brew install {pkg}")


# --------------------------------------------------------------------------
# Model download with a progress line

def sha256_file(path: Path, label: str) -> str:
    import hashlib
    h = hashlib.sha256()
    total = path.stat().st_size
    done = 0
    with ui.Spinner(label) as sp, open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(8 * 2**20), b""):
            h.update(chunk)
            done += len(chunk)
            sp.update(detail=f"{ui.progress_bar(done / total)} {ui.gib(done)} / {ui.gib(total)}")
        sp.update(detail="")
    return h.hexdigest()


def missing_parts(gguf: models.File, dest: Path) -> list[tuple[Path, str, str, int]]:
    """(path, name, SHA-256, size) of what isn't there at its full size: the file, `dest`, and its parts."""
    return [(dest.parent / name, name, sha, size) for name, sha, size in ((gguf.name, gguf.sha256, gguf.size), *gguf.parts)
            if _size(dest.parent / name) != size]


def download_model(gguf: models.File, dest: Path, assume_yes: bool = False) -> bool:
    """The file to `dest`, and the further parts of a split GGUF beside it. A part already
    there at its full size is kept (setup verifies it)."""
    missing = missing_parts(gguf, dest)
    try:
        dest.parent.mkdir(parents=True, exist_ok=True)
        free = shutil.disk_usage(dest.parent).free
    except OSError as exc:
        ui.fail(f"can't use {ui.home_path(dest.parent)}: {exc.strerror}")
        return False
    need = sum(size - _size(_part(path)) for path, _, _, size in missing)
    if need + SPARE_DISK > free:
        ui.warn(f"it needs {ui.size(need)}, and this disk has {ui.size(free)} free")
        others = [key for key in MODELS if key != gguf.model and model_copies(dest.parent, key)]
        if others:
            ui.hint("to make room, delete a model you don't use: "
                    + ", ".join(f"`bonsai setup --remove {key}`" for key in others))
        if not ui.confirm("Download it anyway? (macOS may free some space by itself)", default=False,
                          assume_yes=assume_yes):
            return False
    return all(download(gguf.url(name), path, sha, size) for path, name, sha, size in missing)


SPARE_DISK = 2 * 2**30      # macOS needs room for swap once the model runs


def _part(dest: Path) -> Path:
    return dest.with_name(dest.name + ".part")


def download(url: str, dest: Path, sha256: str, size: int, remember: bool = True) -> bool:
    """Download with resume; the result must match the pinned size and SHA-256 or it is deleted."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    part = _part(dest)
    if _size(part) > size:          # of another version of the file
        part.unlink()
    if _size(part) < size and not _fetch(url, part, dest.name, size):
        return False
    if _size(part) != size:
        ui.fail(f"download incomplete ({ui.gib(_size(part))} of {ui.gib(size)}); rerun `bonsai setup` to resume")
        return False
    actual = sha256_file(part, "verifying the checksum")
    if actual != sha256:
        part.unlink()
        ui.fail(f"checksum mismatch (expected {sha256[:12]}…, got {actual[:12]}…); "
                "the download was deleted, rerun `bonsai setup`")
        return False
    ui.ok(f"checksum matches (SHA-256 {sha256[:12]}…)")
    if remember:
        remember_verified(dest, sha256, part.stat())
    part.rename(dest)
    return True


def _fetch(url: str, part: Path, name: str, total: int) -> bool:
    cmd = ["curl", "-fL", "--retry", "5", "--retry-delay", "3", "-C", "-", "-sS", "-o", str(part), url]
    sp = ui.Spinner(f"downloading {name}").begin()
    proc = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
    last_size, last_t, rate = _size(part), time.monotonic(), 0.0
    try:
        while proc.poll() is None:
            time.sleep(0.5 if total > 2**20 else 0.05)
            size, now = _size(part), time.monotonic()
            if now - last_t >= 2:
                inst = (size - last_size) / (now - last_t)
                rate = inst if rate == 0 else 0.7 * rate + 0.3 * inst
                last_size, last_t = size, now
            sp.update(detail=f"{ui.progress_bar(size / total)} {ui.gib(size)} / {ui.gib(total)}"
                      + (f" · {rate / 2**20:.0f} MB/s · {ui.duration((total - size) / rate)} left" if rate > 0 else ""))
    except KeyboardInterrupt:
        proc.terminate()
        sp.failed("download interrupted; rerun `bonsai setup` to resume")
        raise SystemExit(130)
    if proc.returncode != 0:
        err = (proc.stderr.read() if proc.stderr else "").strip()
        sp.failed(f"download failed: {err or f'curl exit {proc.returncode}'}")
        ui.hint("rerun `bonsai setup` to resume where it stopped")
        return False
    sp.done(f"downloaded {name} ({ui.gib(_size(part))})")
    return True


def _verified_file() -> Path:
    return cfg.state_dir() / "model-verified.json"


def _stamp(st, sha256: str) -> dict:
    return {"size": st.st_size, "mtime_ns": st.st_mtime_ns, "sha256": sha256}


def remember_verified(path: Path, sha256: str, st=None) -> None:
    try:
        f = _verified_file()
        f.parent.mkdir(parents=True, exist_ok=True)
        data = json.loads(f.read_text()) if f.exists() else {}
        data[str(path)] = _stamp(st or path.stat(), sha256)
        f.write_text(json.dumps(data, indent=2) + "\n")
    except (OSError, ValueError):
        pass


def verify_model(path: Path, gguf: models.File) -> bool | None:
    """True if `path` is the pinned build of `gguf` (and the parts of a split GGUF beside it
    are too), False if not, None if it could not be read. Hashing 7-12 GB takes a while, so a
    match is remembered until the file changes."""
    results = [_verify_file(path, gguf.sha256, gguf.size)]
    results += [_verify_file(path.parent / name, sha, size) for name, sha, size in gguf.parts]
    return False if False in results else None if None in results else True


def _verify_file(path: Path, sha256: str, size: int) -> bool | None:
    try:
        st = path.stat()
        data = json.loads(_verified_file().read_text()) if _verified_file().exists() else {}
    except (OSError, ValueError):
        return None
    if data.get(str(path)) == _stamp(st, sha256):
        return True
    if st.st_size != size:
        return False
    try:
        ok = sha256_file(path, f"checking {path.name} against the pinned SHA-256") == sha256
    except OSError:
        return None
    if ok:
        remember_verified(path, sha256, st)
    return ok


# --------------------------------------------------------------------------
# PrismML's llama.cpp: a pinned release archive, unpacked into bonsai's data folder

def install_prismml(assume_yes: bool) -> Path | None:
    """Download, check and unpack PrismML's release; its llama-server, or None."""
    if not (machine.is_mac() and os.uname().machine == "arm64"):
        ui.fail("bonsai downloads PrismML's llama.cpp for Apple Silicon Macs only")
        ui.hint('build it yourself (github.com/PrismML-Eng/llama.cpp) and set "prismml_server" in '
                + ui.home_path(Settings.path()))
        return None
    dest = cfg.prismml_dir()
    if not ui.confirm(f"Download PrismML's llama.cpp, which runs Bonsai ({models.PRISMML_RELEASE}, "
                      f"{ui.size(models.PRISMML_SIZE)}, from github.com/PrismML-Eng/llama.cpp)?", default=True, assume_yes=assume_yes):
        ui.hint(f"or unpack {models.PRISMML_URL} yourself into {ui.home_path(dest)}")
        return None
    if not _unpack(models.PRISMML_URL, models.PRISMML_SHA256, models.PRISMML_SIZE, dest, "llama-server"):
        return None
    server = dest / "llama-server"
    if not runs(server):
        # Gatekeeper or a missing signature: the release's binaries are built in CI, unsigned
        subprocess.run(["xattr", "-cr", str(dest)], capture_output=True)
        for f in dest.iterdir():
            if f.is_file() and not f.is_symlink() and (f.name.startswith(("llama-", "lib")) or f.suffix == ".dylib"):
                subprocess.run(["codesign", "--force", "-s", "-", str(f)], capture_output=True)
    if not runs(server):
        ui.fail(f"{ui.home_path(server)} does not start on this Mac")
        ui.hint("see `" + ui.home_path(server) + " --version`; macOS may ask to allow it in "
                "System Settings > Privacy & Security")
        return None
    return server


def _unpack(url: str, sha256: str, size: int, dest: Path, needs: str) -> bool:
    """Download a pinned release and unpack its one top folder as `dest`, which must then hold `needs`."""
    archive = dest.parent / url.split("/")[-1]
    if not download(url, archive, sha256, size, remember=False):
        return False
    staging = dest.with_name(dest.name + ".new")
    shutil.rmtree(staging, ignore_errors=True)
    staging.mkdir(parents=True)
    try:
        res = subprocess.run(["tar", "-xzf", str(archive), "-C", str(staging), "--strip-components", "1"],
                             capture_output=True, text=True)
        if res.returncode != 0 or not (staging / needs).is_file():
            ui.fail(f"unpacking {archive.name} failed: {(res.stderr or f'no {needs} inside').strip()}")
            return False
        shutil.rmtree(dest, ignore_errors=True)
        staging.rename(dest)
    finally:
        shutil.rmtree(staging, ignore_errors=True)
        archive.unlink(missing_ok=True)
    return True


def install_splash(assume_yes: bool) -> Path | None:
    """Download, check and unpack Splash's port to M1 and M2; the Python in it, or None."""
    chip, macos = machine.machine_summary()[0], machine.macos_version()
    if not re.search(r"Apple M[12]\b", chip) or [int(n) for n in re.findall(r"\d+", macos)[:2]] < [26, 4]:
        ui.fail(f"bonsai has Splash for M1 and M2 Macs with macOS 26.4 or later only; this is {chip}, macOS {macos or '?'}")
        return None
    if not ui.confirm(f"Download Splash {models.SPLASH_RELEASE} ({ui.size(models.SPLASH_SIZE)}), a community port to "
                      "M1 and M2, from github.com/paperniuk/splash?", default=True, assume_yes=assume_yes):
        return None
    if not _unpack(models.SPLASH_URL, models.SPLASH_SHA256, models.SPLASH_SIZE, cfg.splash_dir(), "install/launcher.py"):
        return None
    python = cfg.splash_dir() / "python" / "bin" / "python3"
    if not runs(python):
        ui.fail(f"{ui.home_path(python)} does not start on this Mac")
        return None
    return python


def runs(path: Path) -> bool:
    try:
        return subprocess.run([str(path), "--version"], capture_output=True, timeout=30).returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


def other_models(settings: Settings) -> list[models.Model]:
    """The models not chosen whose files aren't here."""
    return [m for key, m in MODELS.items() if key != settings.model
            and not all(cfg.find_model(settings, k) for k in settings.model_files(key))]


# --------------------------------------------------------------------------

def install_pi(assume_yes: bool) -> bool:
    """Offer to install Pi with npm, and Node.js with Homebrew when Pi needs a newer one."""
    command = list(harness.INSTALL_COMMAND)
    want = ".".join(map(str, harness.PI_MIN_NODE))
    node = harness.node_version()
    if node is None or node < harness.PI_MIN_NODE:
        what = "is not installed" if node is None else f"is {'.'.join(map(str, node))}"
        ui.info(f"Pi needs Node.js {want} or newer, which {what}")
        if not shutil.which("brew"):
            ui.hint(f"install Node.js {want}+ (https://nodejs.org), then rerun `bonsai setup`")
            return False
        verb = "install" if node is None else "upgrade"
        if not ui.confirm(f"{verb.capitalize()} it with `brew {verb} node`?", default=True,
                          assume_yes=assume_yes):
            ui.hint(f"do it yourself: `brew {verb} node`")
            return False
        if not run_logged(["brew", verb, "node"], f"brew {verb} node"):
            return False
    if not ui.confirm(f"Install Pi with `{' '.join(command)}`?", default=True, assume_yes=assume_yes):
        ui.hint(f"install it yourself: `{' '.join(command)}`")
        return False
    return run_logged(command, " ".join(command)) and harness.executable() is not None


# --------------------------------------------------------------------------
# What `bonsai setup` and `bonsai doctor` both look at. Each says what it finds; False: something to fix

def check_machine() -> None:
    chip, mem = machine.machine_summary()
    facts = chip + (f" · {mem:.0f} GB" if mem else "")
    if machine.is_mac() and chip and ("Apple" in chip or chip == "arm64"):
        ui.ok(facts + (f" · macOS {machine.macos_version()}" if machine.macos_version() else ""))
    else:
        ui.warn(f"{facts}: bonsai is built for Apple Silicon Macs; other systems are untested")
    if mem and mem < 15.5:
        ui.warn("less than 16 GB of memory: the 7 GB model plus its cache will not fit comfortably")


def check_llama_server(path: Path, files: list[str]) -> bool:
    """Is it new enough for the models of these files (keys of FILES)?"""
    build, commit = server.llama_build(path)
    source, fine = source_label(path), True
    extra = f" build {build}" if build else (f" {commit}" if commit else "")
    ui.ok(f"llama-server{extra} {ui.muted('(' + source + ')')}")
    for m in {FILES[k].model: MODELS[FILES[k].model] for k in files if FILES[k].runtime == "upstream"}.values():
        if build and build < m.min_build:
            fine = False
            ui.warn(f"{m.name} needs llama.cpp build {m.min_build} or later; "
                    + ("run `brew upgrade llama.cpp`" if source == "Homebrew" else
                       "update this one, or `brew install llama.cpp` and take \"llama_server\" out of config.json"))
    return fine


def check_prismml(path: Path) -> None:
    where = models.PRISMML_RELEASE if path.parent == cfg.prismml_dir() else ui.home_path(path)
    ui.ok(f"PrismML's llama-server {where}")


def check_llama_swap(path: Path) -> bool:
    release = llama_swap_release(path)
    ui.ok(f"llama-swap{f' v{release}' if release else ''} {ui.muted('(' + source_label(path) + ')')}")
    if release and release < MIN_LLAMA_SWAP:
        ui.warn(f"this llama-swap is older than v{MIN_LLAMA_SWAP} and does not check the server's API key, "
                "so any program on this Mac can use the model; run `brew upgrade llama-swap`")
        return False
    return True


def check_model(path: Path, gguf: models.File) -> bool:
    verified = verify_model(path, gguf)
    if verified is False:
        ui.warn(f"{ui.home_path(path)} is not the file that bonsai was measured with "
                f"(SHA-256 {gguf.sha256[:12]}…)")
        ui.hint("to get that one, delete yours and rerun `bonsai setup`; yours may be slower or not load")
        return False
    ui.ok(f"{path.name} {ui.muted(ui.home_path(path.parent))}"
          + (f" {ui.muted('· checksum matches')}" if verified else ""))
    return True


def show_settings() -> None:
    ui.ok("settings " + ui.muted(ui.home_path(Settings.path())
                                 + ("" if Settings.path().exists() else " (none yet, so everything is at its default)")))


def check_pi_sandbox(settings: Settings) -> bool:
    """Pi has no sandbox of its own; bonsai wraps it in Seatbelt. Does that work here?"""
    import tempfile
    with tempfile.TemporaryDirectory(prefix="bonsai-setup-") as d:
        sb = harness.sandbox_for(Path(d), settings.port)
        if sb is None:
            ui.warn("bonsai has no sandbox for the agent on this system, so it only runs with --unsafe-no-sandbox: "
                    "do that only in a VM or a throwaway account")
            return False
        return harness.check_sandbox(Path(d), settings)


def setup(settings: Settings, assume_yes: bool = False, model_dir: str = "", skip_model: bool = False,
          download: tuple = ()) -> int:
    """`model_dir`: the one folder models are looked for in and downloaded to, from now on."""
    problems = 0
    if model_dir:
        settings.change(model_dir=str(Path(model_dir).expanduser().resolve()))
    ui.logo([
        ui.style("bonsai setup", "leaf", "bold"),
        "",
        f"{settings.model_name} on this Mac,",
        "driven by the Pi coding agent.",
        "",
        ui.muted("Safe to rerun: installs only what is missing."),
    ])

    # -- system ------------------------------------------------------------
    ui.heading("System")
    check_machine()

    # -- runtime -----------------------------------------------------------
    ui.heading("Runtime")
    wanted = list(dict.fromkeys([*settings.model_files(), *download]))
    runtimes = {FILES[k].runtime for k in wanted}
    server_bin = cfg.find_llama_server(settings)
    if not server_bin and "upstream" in runtimes and brew_install("llama-server", assume_yes):
        server_bin = cfg.find_llama_server(settings)
    if server_bin:
        check_llama_server(server_bin, wanted)
    elif "upstream" in runtimes:
        problems += 1
    else:
        ui.info("llama.cpp from Homebrew: not needed for " + settings.model_name
                + ui.muted(" (other models: `brew install llama.cpp`)"))

    if "prismml" in runtimes:
        prism = cfg.find_llama_server(settings, "prismml") or install_prismml(assume_yes)
        if prism:
            check_prismml(prism)
        else:
            problems += 1

    if "splash" in runtimes:
        if cfg.find_llama_server(settings, "splash") or install_splash(assume_yes):
            ui.ok(f"Splash {models.SPLASH_RELEASE}")
        else:
            problems += 1

    swap_bin = cfg.find_llama_swap(settings)
    if not swap_bin and brew_install("llama-swap", assume_yes):
        swap_bin = cfg.find_llama_swap(settings)
    if swap_bin:
        check_llama_swap(swap_bin)
    else:
        problems += 1

    # -- agent ---------------------------------------------------------------
    ui.heading("Agent")
    if harness.executable() or install_pi(assume_yes):
        ui.ok(f"Pi {harness.version() or ''}".rstrip())
    else:
        ui.fail("Pi is not installed, and bonsai can't work without it")
        problems += 1

    # -- model -------------------------------------------------------------
    ui.heading("Model")
    ui.info(f"{settings.model_name} " + ui.muted("(others: `bonsai model`)"))
    hinted = False
    for key in wanted:
        m = FILES[key]
        found = cfg.find_model(settings, key)
        if found:
            check_model(found, m)
        elif skip_model:
            ui.warn(f"{m.name} not downloaded (--skip-model)")
            problems += 1
        else:
            dest = cfg.model_path(settings, key)
            if not hinted:
                hinted = True
                model_dir_hint(dest.parent)
            # some may be here already: Splash shares Qwen4's files with llama.cpp
            (_, name, _, size), *more = missing_parts(m, dest)
            ui.info(f"{name} ({ui.size(size)}) from {'/'.join(m.url(name).split('/')[2:5])}"
                    + (f", and {len(more)} more file{'s' if len(more) > 1 else ''} beside it "
                       f"({ui.size(sum(s for _, _, _, s in more))})" if more else ""))
            if not (ui.confirm(f"Download it to {ui.home_path(dest.parent)}?", default=True, assume_yes=assume_yes)
                    and download_model(m, dest, assume_yes)):
                problems += 1
                ui.hint(f"or put {m.name} in a folder yourself and run `bonsai setup --model-dir <folder>`")
    for other in other_models(settings):
        size = sum(FILES[k].total_size for k in settings.model_files(other.key))
        ui.info(f"{other.name} ({ui.size(size)}): not downloaded "
                + ui.muted(f"(to try it: `bonsai setup --model {other.key}`)"))

    # -- configuration -------------------------------------------------------
    ui.heading("Configuration")
    show_settings()
    if harness.executable():
        check_pi_sandbox(settings)
    garden.offer(settings, assume_yes)
    shell = os.path.basename(os.environ.get("SHELL", ""))
    from . import completion
    if shell in completion.SCRIPTS:
        try:
            if completion.install(shell):
                ui.ok(f"tab completion for {shell} {ui.muted('(' + ui.home_path(completion.script_path(shell)) + ')')}")
            else:
                ui.info(f"tab completion for {shell} is ready; to turn it on (in new terminals):")
                for line in completion.how_to_turn_on(shell):
                    ui.say(line)
        except OSError as exc:
            ui.warn(f"tab completion not set up: {exc}")

    # -- done ----------------------------------------------------------------
    ui.say("")
    if problems:
        ui.say(ui.rule(ui.warn_text(f"{problems} thing{'s' if problems != 1 else ''} left to fix"), "", "warn"))
        ui.hint("fix the items marked above, then rerun `bonsai setup`")
        ui.say("")
        return 1
    ui.say(ui.rule(ui.style("ready", "leaf", "bold")))
    ui.say("")
    for line in command_rows([
            ("bonsai code", "work together with the agent in this folder"),
            ('bonsai task "…"', "let it do a big job alone, task by task"),
            ("bonsai status", "the task's progress, the loaded model, memory"),
            ("bonsai eval", "measure how well it does (in a clone of the repository)")]):
        ui.say(line)
    ui.say("")
    return 0


# --------------------------------------------------------------------------
# uninstall

def safe_to_delete(path: Path) -> bool:
    """Only folders that are clearly bonsai's own: named `bonsai` or directly inside one,
    and never the home folder, one of its parents, or a filesystem root."""
    p = path.resolve()
    home = Path.home().resolve()
    if p == Path(p.anchor):
        return False
    try:
        home.relative_to(p)  # succeeds if p is the home folder or a parent of it
        return False
    except ValueError:
        pass
    return p.name == cfg.APP or p.parent.name == cfg.APP


def _size(path: Path) -> int:
    """Of a file, or of all files in a folder; 0 where there is nothing."""
    if path.is_dir():
        return sum(p.lstat().st_size for p in path.rglob("*") if p.is_file())
    return path.stat().st_size if path.is_file() else 0


def _delete(folder: Path) -> bool:
    shutil.rmtree(folder, ignore_errors=True)
    if folder.exists():
        ui.fail(f"could not delete all of {ui.home_path(folder)}")
        return False
    ui.ok(f"deleted {ui.home_path(folder)}")
    return True


def model_copies(folder: Path, model: str) -> list[Path]:
    """The files of `model` in `folder`, whatever profile loads them, and unfinished downloads."""
    names = dict.fromkeys(name for f in FILES.values() if f.model == model      # Splash shares Qwen4's files
                          for name in (f.name, *(p[0] for p in f.parts)))
    paths = [p for name in names for p in (folder / name, _part(folder / name))]
    return [p for p in paths if p.is_file()]


def _why_kept(settings: Settings, model: str) -> tuple[str, str]:
    """(why `model` can't be deleted now, what to do about it), or two empty texts."""
    if model == settings.model:
        return f"bonsai uses {model} now", "choose another one first: `bonsai model <name>`"
    for run in runners.local_runs():        # even with another model: its suite may come to this one
        return (f"a run is going on in {ui.home_path(run['project'])}"
                + (f" ({run['profile']})" if run.get("profile") else ""), "delete the model once it has ended")
    loaded = [settings.profile_for_model(m.get("model") or "") for m in server.running_models(settings)]
    if any(p and p.model == model for p in loaded):
        return f"{model} is loaded in the model server", "unload it first: `bonsai stop`"
    return "", ""


def remove_model(settings: Settings, model: str, assume_yes: bool = False) -> int:
    """Delete a model's files, after a question. Only in bonsai's own folder: those in a
    model_dir elsewhere may belong to another app, so they are only named."""
    name, own = MODELS[model].name, cfg.data_dir() / "models"
    used = cfg.models_dir(settings)
    here = model_copies(own, model) if safe_to_delete(own) else []
    elsewhere = model_copies(used, model) if used.resolve() != own.resolve() or not safe_to_delete(own) else []
    if elsewhere:
        ui.info(f"{name} is also in your own model folder {ui.home_path(used)}, and bonsai doesn't delete there: "
                + ", ".join(p.name for p in elsewhere) if here else
                f"{name} is in your own model folder {ui.home_path(used)}. bonsai doesn't delete there, so delete "
                "it yourself: " + ", ".join(p.name for p in elsewhere))
    if not here:
        if not elsewhere:
            ui.ok(f"{name} isn't on this Mac")
        return 1 if elsewhere else 0
    why, todo = _why_kept(settings, model)
    if why:
        ui.fail(f"not deleted: {why}")
        ui.hint(todo)
        return 1
    size = sum(p.lstat().st_size for p in here)
    ui.say(f"  This deletes {name} from {ui.home_path(own)}:")
    for p in here:
        ui.info(f"{p.name} {ui.muted('(' + ui.size(p.lstat().st_size) + ')')}")
    if not ui.confirm(f"Delete {'it' if len(here) == 1 else 'them'}? Using it again means a new download.",
                      default=False, assume_yes=assume_yes):
        ui.info("nothing deleted")
        return 1
    try:
        for p in here:
            p.unlink()
        for folder in {p.parent for p in here if p.parent != own}:      # a draft model's, if nothing else is in it
            if not any(folder.iterdir()):
                folder.rmdir()
    except OSError as exc:
        ui.fail(f"could not delete {ui.home_path(p)}: {exc.strerror}")
        return 1
    ui.ok(f"deleted; {ui.size(size)} freed")
    ui.hint(f"to get it back: `bonsai setup --model {model}`")
    return 0


def uninstall(settings: Settings, assume_yes: bool = False, keep_model: bool = False) -> int:
    """Remove what `bonsai setup` and bonsai itself created. Asks before deleting."""
    from . import completion
    ui.title("bonsai uninstall")
    # What bonsai owns. Folders shared with other tools (Homebrew,
    # projects' .bonsai/ folders, a model_dir outside bonsai's data folder) are never touched.
    models_dir = cfg.data_dir() / "models"
    folders = []
    for p in (cfg.config_dir(), cfg.state_dir(), cfg.log_dir(), cfg.data_dir() / "runtimes"):
        if p.exists() and safe_to_delete(p):
            folders.append(p)
        elif p.exists():
            ui.warn(f"not deleting {p}: it doesn't look like a bonsai folder (check BONSAI_* variables)")
    # A folder inside another listed folder goes with its parent.
    folders = [p for p in folders if not any(q in p.parents for q in folders)]
    own_model = _size(models_dir) if safe_to_delete(models_dir) else 0
    elsewhere = [] if cfg.models_dir(settings).resolve() == models_dir.resolve() else [
        p for p in (cfg.find_model(settings, key) for key in FILES) if p]
    running = server.is_up(settings) or bool(server.server_pid(settings))
    shell_files = completion.installed_in()

    if folders or running or shell_files:
        for run in runners.running_tasks():
            ui.warn(f"a run is going on in {ui.home_path(run['project'])}; this ends it")
        ui.say("  This removes:")
        if running:
            ui.info(f"the running model server on {settings.base_url} (stopped)")
        for p in shell_files:
            ui.info(f"the tab-completion line in {ui.home_path(p)}")
        for p in folders:
            ui.info(f"{ui.home_path(p)} {ui.muted('(' + ui.size(_size(p)) + ')')}")
        ui.say("")
        if not ui.confirm("Remove these?", default=False, assume_yes=assume_yes):
            ui.info("nothing removed")
            return 1
    elif not own_model:
        ui.ok("nothing of bonsai is left on this Mac")
        _final_hints()
        return 0

    if running:
        with ui.Spinner("stopping the model server") as sp:
            server.stop(settings)
            sp.update(text="model server stopped")
    for p in completion.uninstall():
        ui.ok(f"removed the tab-completion line from {ui.home_path(p)}")
    done = all([_delete(p) for p in folders])

    if own_model:
        ui.say("")
        if keep_model:
            ui.info(f"kept the models in {ui.home_path(models_dir)} (--keep-model)")
        elif ui.confirm(f"Also delete the downloaded models in {ui.home_path(models_dir)} ({ui.size(own_model)})? "
                        "This cannot be undone; a new setup downloads them again.",
                        default=False, assume_yes=assume_yes):
            done = _delete(models_dir) and done
        else:
            ui.info(f"kept the models in {ui.home_path(models_dir)}")
    if cfg.data_dir().is_dir() and safe_to_delete(cfg.data_dir()) and not any(cfg.data_dir().iterdir()):
        cfg.data_dir().rmdir()
    if elsewhere:
        ui.info(f"your own model folder was left alone; bonsai used these files in {ui.home_path(elsewhere[0].parent)}: "
                + ", ".join(p.name for p in elsewhere))
    _final_hints()
    return 0 if done else 1


def _final_hints() -> None:
    ui.heading("Left in place")
    ui.hint("other tools may use them")
    ui.hint("Homebrew packages: `brew uninstall llama-swap llama.cpp`")
    ui.hint("Pi: `npm uninstall -g @earendil-works/pi-coding-agent`")
    ui.hint("task plans in your projects: the .bonsai/ folders")
    ui.say("")
    ui.info("last step, remove the command itself: `uv tool uninstall bonsai-mac` (or `pipx uninstall bonsai-mac`)")
    ui.say("")
