"""`bonsai doctor`: is everything there that bonsai needs, and does it work together?

It looks and repairs nothing: each problem comes with the command that fixes it. What it says about
the programs, the model file and the settings is what `bonsai setup` says (install.py's checks), so the
two can't disagree. With `--sandbox` it tries every way out of the agent's sandbox instead (sandboxcheck.py).
"""
from __future__ import annotations

import shutil
import tempfile
from contextlib import closing
from functools import partial
from pathlib import Path

from . import config as cfg
from . import harness, install, preflight, proc, runners, sandboxcheck, server, ui
from .config import Settings
from .models import FILES, SPLASH_RELEASE
from .sandbox import SandboxError


def doctor() -> int:
    ui.title(f"bonsai doctor  {ui.muted('looks, and changes nothing')}")
    about_settings, problems = (_show_settings,), 0
    try:
        settings = Settings.load()
    except cfg.ConfigError as exc:
        settings, about_settings, problems = Settings(), (), 1
        ui.say("")
        ui.fail(str(exc))
        ui.hint("until that is fixed, most commands stop with this message; what follows was checked with the "
                "default settings")
    for section, checks in (
            ("Mac", (_machine, _disk, _wallpaper)),
            ("Installation", (*about_settings, _llama_server, _prismml, _splash, _llama_swap, _pi, _models)),
            ("Model server", (_server, _left_over)),
            ("Sandbox", (_sandbox,))):
        ui.heading(section)
        problems += sum(check(settings) for check in checks)
    return _end(problems, "to fix", "nothing to fix")


def _end(problems: int, what: str, none: str) -> int:
    ui.say("")
    ui.say(ui.rule(ui.warn_text(f"{problems} thing{'s' if problems != 1 else ''} {what}"), "", "warn") if problems
           else ui.rule(ui.style(none, "leaf", "bold")))
    ui.say("")
    return 1 if problems else 0


# --------------------------------------------------------------------------
# The checks. Each says what it finds and returns how many things there are to fix

def _machine(settings: Settings) -> int:
    install.check_machine()
    return 0


def _disk(settings: Settings) -> int:
    folder = cfg.models_dir(settings)
    while not folder.exists() and folder != folder.parent:
        folder = folder.parent
    try:
        free = shutil.disk_usage(folder).free
    except OSError as exc:
        ui.fail(f"can't look at {ui.home_path(folder)}: {exc.strerror}")
        return 1
    if free < install.SPARE_DISK:
        ui.warn(f"only {ui.size(free)} of disk space free; macOS needs room for swap once the model runs")
        return 1
    ui.ok(f"{ui.size(free)} of disk space free")
    return 0


def _wallpaper(settings: Settings) -> int:
    return int(not preflight.check_wallpaper())


def _show_settings(settings: Settings) -> int:
    install.show_settings()
    return 0


def _missing(what: str) -> int:
    ui.fail(f"{what} is missing: `bonsai setup` installs it")
    return 1


def _llama_server(settings: Settings) -> int:
    files = settings.model_files()
    if not any(FILES[key].runtime == "upstream" for key in files):
        return 0            # only other models need it
    path = cfg.find_llama_server(settings)
    return int(not install.check_llama_server(path, files)) if path else _missing("llama-server (llama.cpp)")


def _prismml(settings: Settings) -> int:
    if not any(FILES[key].runtime == "prismml" for key in settings.model_files()):
        return 0
    path = cfg.find_llama_server(settings, "prismml")
    if not path:
        return _missing("PrismML's llama-server")
    if not install.runs(path):
        ui.fail(f"PrismML's llama-server doesn't start: {ui.home_path(path)}")
        ui.hint(f"see `{ui.home_path(path)} --version`; macOS may ask to allow it in System Settings > "
                "Privacy & Security")
        return 1
    install.check_prismml(path)
    return 0


def _splash(settings: Settings) -> int:
    if not any(FILES[key].runtime == "splash" for key in settings.model_files()):
        return 0            # only a profile you wrote yourself uses it
    path = cfg.find_llama_server(settings, "splash")
    if not path:
        return _missing("Splash")
    if not install.runs(path):
        ui.fail(f"Splash doesn't start: {ui.home_path(path)}")
        return 1
    ui.ok(f"Splash {SPLASH_RELEASE}")
    return 0


def _llama_swap(settings: Settings) -> int:
    path = cfg.find_llama_swap(settings)
    return int(not install.check_llama_swap(path)) if path else _missing("llama-swap")


def _pi(settings: Settings) -> int:
    pi = harness.executable()
    if pi is None:
        return _missing("Pi")
    version, node = harness.version(), harness.node_version()
    if "node_modules" in pi.resolve().parts and (node is None or node < harness.PI_MIN_NODE):   # npm installed it
        ui.fail(f"Pi needs Node.js {'.'.join(map(str, harness.PI_MIN_NODE))} or newer, "
                + (f"and this is {'.'.join(map(str, node))}: `brew upgrade node`" if node else
                   "which is not installed: `brew install node`"))
        return 1
    if version is None:
        ui.fail("Pi doesn't start: see `pi --version`")
        return 1
    ui.ok(f"Pi {version}" + ("" if version == harness.PI_VERSION else
                             ui.muted(f" (bonsai was tested with {harness.PI_VERSION})")))
    return 0


def _models(settings: Settings) -> int:
    problems = 0
    for key in settings.model_files():
        path = cfg.find_model(settings, key)
        if path:
            problems += not install.check_model(path, FILES[key])
        else:
            problems += 1
            ui.fail(f"{FILES[key].name} is missing in {ui.home_path(cfg.models_dir(settings))}: "
                    "`bonsai setup` downloads it")
    return problems


def _server(settings: Settings) -> int:
    if server.is_up(settings):
        gone = server.missing_files()
        if gone:
            ui.fail(f"it refers to {ui.home_path(gone[0])}, which is gone, so new models won't start: "
                    "`bonsai start --restart`")
            return 1
        ui.ok(f"running on {settings.base_url}")
        return 0
    taken = proc.listening(settings.port)
    if not taken:
        ui.ok("not running; `bonsai code` and `bonsai task` start it")
        return 0
    if server.is_own_process(taken[0]):
        ui.fail(f"a model server is there (pid {taken[0]}) but doesn't answer: `bonsai stop` ends it")
    else:
        ui.fail(f"port {settings.port} is taken by {server.process_name(taken[0]) or 'another program'} (pid {taken[0]})")
        ui.hint(f"end that, or set another \"port\" in {ui.home_path(Settings.path())}")
    return 1


def _left_over(settings: Settings) -> int:
    """Model processes that no server knows any more, after a crash for example."""
    known = {r.get("model") for r in server.running_models(settings)}
    if any(p.model_id in known and p.gguf.runtime == "splash" for p in settings.every_profile()):
        known.add("splash")                 # its processes don't name the profile
    lost = [p for p in server.model_processes() if p[2] not in known]
    if not lost or runners.local_runs():    # a run may be loading its model just now
        return 0
    for pid, gb, name in lost:
        ui.fail(f"{name} is left over from an earlier server and holds {gb:.1f} GB (pid {pid}): "
                "`bonsai stop` ends it")
    return len(lost)


def _sandbox(settings: Settings) -> int:
    with tempfile.TemporaryDirectory(prefix="bonsai-doctor-") as folder:
        if not harness.check_sandbox(Path(folder), settings, quiet=True):
            return 1
    try:
        wrong = sandboxcheck.quick(_make(settings))
    except (SandboxError, OSError) as exc:
        wrong = [str(exc)]
    for problem in wrong:
        ui.fail(problem)
    if not wrong:
        ui.ok("the agent's sandbox starts, and held in a quick test")
    ui.hint(f"to try all {len(sandboxcheck.attacks_on(_strict(settings)))} ways out, in one or two minutes: `bonsai doctor --sandbox`")
    return int(bool(wrong))


# --------------------------------------------------------------------------

def _strict(settings: Settings) -> bool:
    return settings.sandbox == "strict"


def _make(settings: Settings):
    """The sandbox your settings choose, for sandboxcheck."""
    return partial(sandboxcheck.task_sandbox, strict=_strict(settings))


def try_sandbox() -> int:
    """`bonsai doctor --sandbox`"""
    try:
        settings = Settings.load()
    except cfg.ConfigError as exc:
        ui.fail(str(exc))
        return 1
    ui.title(f"bonsai doctor --sandbox  {ui.muted('one or two minutes, on made-up files')}")
    ui.heading("Ways out" + (" of the strict sandbox" if _strict(settings) else ""))
    problems = done = 0
    ways = sandboxcheck.attacks_on(_strict(settings))
    attacks, total = len(ways), len(ways) + len(sandboxcheck.NEEDED)
    spinner = ui.Spinner("trying them").begin()
    try:
        with closing(sandboxcheck.run(_make(settings), ways)) as results:
            for result in results:
                if done == attacks:
                    ui.heading("What an agent needs")
                    spinner.update(text="trying it")
                done += 1
                spinner.update(detail=f"{done} of {total}")
                problems += not result.fine
                _show(result)
    except (SandboxError, OSError) as exc:
        spinner.stop()
        ui.fail(str(exc))
        return 1
    finally:
        spinner.stop()
    if problems:
        ui.say("")
        ui.hint(f"please report this output: {cfg.REPO_URL}/issues")
    return _end(problems, "to look at", "as it should be")


def _show(result: sandboxcheck.Result) -> None:
    if result.verdict == sandboxcheck.OPEN:
        ui.fail(f"OPEN: {result.name}")
    elif result.verdict == sandboxcheck.UNKNOWN:
        ui.info(result.name + ui.muted("  can't tell: it doesn't work here without the sandbox either"))
    elif result.verdict == sandboxcheck.BROKEN:
        ui.fail(f"BROKEN: {result.name}")
        for line in ui.safe(result.out).splitlines()[-5:]:
            ui.hint(line)
    else:
        ui.ok(result.name)
