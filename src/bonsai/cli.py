"""Command line entry point."""
from __future__ import annotations

import argparse
import importlib.util
import os
import sys
from pathlib import Path

from . import __version__, server, ui
from . import config as cfg
from .clihelp import ARGV, help_lines, incomplete_lines, name_rows
from .config import Settings
from .plan import Plan, PlanError

COMMANDS = [
    ("Work", [
        ("setup", "install the runtime, the model and the agent (Pi)"),
        ("code [dir]", "open the agent on the local model in a project"),
        ('task ["goal"]', "work through a big job, one small task per session; alone: resume"),
        ('steer "message"', "tell the working agent something, without stopping it"),
        ("watch", "follow the running task, from any terminal"),
        ("status", "server, loaded model, memory, the task here"),
    ]),
    ("Model", [
        ("model [name]", "the models (Bonsai, Qwen 35B, Glimmer), or choose the one to use"),
        ("profile [add|edit|…]", "its profiles: lite, fast, long, max; your own"),
        ("bench [profile…]", "speed and memory of each profile on this Mac"),
        ("start [profile]", "start the server (code and task start it themselves)"),
        ("stop", "stop the server and free the memory"),
        ("cloud", "cloud models for -m (OpenRouter): the service and its key"),
    ]),
    ("More", [
        ("completion zsh|bash", "tab completion for your shell (setup offers it)"),
        ("uninstall", "remove what setup installed (asks first)"),
    ]),
]

EXAMPLES = [     # each note goes above its command, as a shell comment: a long goal doesn't push it aside
    ("bonsai code", "use the agent in this folder for quick changes"),
    ('bonsai task "Add JSON Pointer to parson.c; make test must pass"',
     "hand it a big job: it plans, then works task by task"),
]


def evals():
    """The `bonsai eval` commands (bonsai_evals.cli), or None where only bonsai itself is
    installed: problems, runs and the code that runs them stay in the repository."""
    if importlib.util.find_spec("bonsai_evals") is None:
        return None
    from bonsai_evals import cli
    return cli


def command_sections() -> list:
    return [COMMANDS[0], evals().SECTION, *COMMANDS[1:]] if evals() else COMMANDS


def print_help() -> None:
    ui.logo([
        f"{ui.style('bonsai', 'leaf', 'bold')} {ui.muted(__version__)}",
        "",
        "Ternary Bonsai 2.5 27B on your Mac,",
        "driven by the Pi coding agent.",
        "",
        ui.muted("local · private · 16 GB is enough"),
    ])
    for section, rows in command_sections():
        ui.say(f"  {ui.style(section, 'trunk')}")
        for line in name_rows([(ui.accent(name), desc) for name, desc in rows]):
            ui.say(line)
        ui.say("")
    ui.say(f"  {ui.style('Examples', 'trunk')}")
    for cmd, note in EXAMPLES + ([evals().EXAMPLE] if evals() else []):
        ui.say(f"    {ui.muted('# ' + note)}")
        ui.say(f"    {ui.accent(cmd)}")
    ui.say("")
    ui.say(f"  {ui.muted('Details:')} {ui.accent('bonsai <command> --help')}")
    ui.say("")


# --------------------------------------------------------------------------
# Commands

def cmd_setup(a, s: Settings) -> int:
    from .install import setup
    return setup(assume_yes=a.yes, model_dir=a.model_dir or "", skip_model=a.skip_model,
                 model=a.model or "", download=tuple(a.download or ()))


def cmd_uninstall(a, s: Settings) -> int:
    from .install import uninstall
    return uninstall(assume_yes=a.yes, keep_model=a.keep_model)


def _model_id_text(s: Settings, model_id: str) -> str:
    """What runs under a server model id, as tables name it: bonsai-qwen-35b-fast is "qwen-35b · fast"."""
    p = s.profile_for_model(model_id)
    return p.tag if p else model_id


def cmd_start(a, s: Settings) -> int:
    pin = s.profile(a.only) if a.only else None    # validated before anything stops
    mode = server.current_mode()
    want = pin.model_id if pin else "all"
    if server.is_up(s):
        # A plain `bonsai start` never restarts: that could cut off a running task.
        if a.restart or (pin and mode != want):
            if _server_in_use(a.yes, "restarting the server"):
                return 1
            with ui.Spinner("stopping the running server") as sp:
                server.stop(s)
                sp.update(text="stopped the running server")
        else:
            ui.ok(f"server already running on {s.base_url} "
                  f"{ui.muted('(' + ('pinned to ' + _model_id_text(s, mode) if mode not in (None, 'all') else 'all profiles') + ')')}")
            mode = None
    if not server.is_up(s):
        with ui.Spinner("starting the model server") as sp:
            try:
                pid = server.start_detached(s, pin)
            except server.ServerError as exc:
                sp.failed(str(exc))
                return 1
            pinned = f"pinned to {pin.tag}" if pin else "all profiles, loaded on demand"
            sp.update(text=f"server on {s.base_url} {ui.muted(f'({pinned}, pid {pid})')}")
    target = a.profile or a.only
    if target:
        from .preflight import ensure_server
        ensure_server(s, s.profile(target))
    else:
        ui.hint(f"models load on first use; preload one with: bonsai start {s.default_profile}")
    return 0


def _server_in_use(assume_yes: bool, what: str) -> bool:
    """True if a run uses the local model and the user doesn't want to cut it off."""
    from .runners import local_runs
    users = local_runs()
    if not users:
        return False
    ui.warn(f"a bonsai task is running on the local model ({ui.home_path(users[0]['project'])}"
            + (f" and {len(users) - 1} more" if len(users) > 1 else "") + f"); {what} ends its current session")
    if ui.confirm(f"{what[:1].upper() + what[1:]} anyway?", assume_yes=assume_yes):
        return False
    ui.info("left the server running" + ("" if sys.stdin.isatty() else " (-y does it without asking)"))
    return True


def cmd_stop(a, s: Settings) -> int:
    if server.is_up(s) and _server_in_use(a.yes, "stopping the server"):
        return 1
    with ui.Spinner("stopping the model server") as sp:
        stopped = server.stop(s)
        sp.update(text="server stopped; model memory freed" if stopped else "server was not running")
    return 0


def cmd_cloud(a, s: Settings) -> int:
    from . import cloud
    try:
        if a.url:
            s.cloud_url = cloud.check_url(a.url)
            s.save()
            ui.ok(f"cloud models run on {cloud.host(s)} from now on")
            if os.environ.get("BONSAI_CLOUD_URL"):
                ui.warn("BONSAI_CLOUD_URL is set here and wins over it")
        if a.key:
            import getpass
            key = (getpass.getpass(f"  key for {cloud.host(s)} (not shown; empty: cancel): ")
                   if sys.stdin.isatty() else sys.stdin.readline()).strip()
            if not key:
                ui.info("no key saved")
                return 1
            ui.ok(f"key saved, readable only by you {ui.muted(ui.home_path(cloud.save_key(s, key)))}")
        if a.forget_key:
            cloud.save_key(s, "")
            ui.ok("forgot the saved key")
        cloud.check_url(s.cloud_url)
        if a.model:
            m = cloud.look_up(s, a.model)
            p = m.price
            ui.title(f"{m.name} on {cloud.host(s)}")
            ui.kv([("window", f"{ui.ctx(m.context)}, answers of up to {ui.tokens(m.output)} tokens"),
                   ("price", "not listed" if p is None else f"${p.input:g} in, ${p.output:g} out"
                    + (f", ${p.cache_read:g} from the cache" if p.cache_read is not None else "")
                    + " per million tokens")])
            served = [] if m.provider else cloud.providers(s, a.model)
            if served:
                money = lambda x: "" if x is None else f"${x:g}"
                ui.table(["provider", "in", "out", "cached", "window", "quant"],
                         [[p.slug, *([money(p.price.input), money(p.price.output), money(p.price.cache_read)]
                                     if p.price else ["", "", ""]), ui.ctx(p.context), p.quantization]
                          for p in served], align="lrrrrl", indent=4)
                ui.hint(f"any of them may answer; -m {m.id}@<provider> names the only one that may")
                if any(p.price and p.price.cache_read is None for p in served):
                    ui.hint("no cached price: every step pays for the whole prompt again")
            return 0
    except cloud.CloudError as exc:
        ui.fail(str(exc))
        if exc.hint:
            ui.hint(exc.hint)
        return 1
    if a.url or a.key or a.forget_key:
        return 0
    _, where = cloud.find_key(s)
    ui.title("Cloud models")
    ui.kv([("service", s.cloud_url),
           ("key", f"from {where}" if where.isupper() else where or ui.warn_text("none"))])
    if not where:
        ui.hint("save one with: bonsai cloud --key")
    ui.hint("then name a model as the service does: bonsai code -m qwen/qwen3.8-27b"
            + ("@crusoe/bf16   (@ and a provider: only that one serves it)" if cloud.is_openrouter(s) else ""))
    ui.hint("prompts, code and command output go to the service, and runs cost money: give the key a "
            "spending limit there")
    return 0


def _plan_line(directory: Path) -> str | None:
    plan = Plan(directory)
    if not plan.exists():
        return None
    try:
        state = plan.load()
    except PlanError as exc:
        return ui.error_text(str(exc))
    done, total = Plan.counts(state)
    nxt = Plan.next_task(state)
    status = Plan.overall_status(state)
    owner = plan.lock_owner()
    bits = [f"{ui.num(done)}/{ui.num(total)} done", status]
    if nxt and status != "done":
        bits.append(f"next {nxt.id}")
    bits.append(ui.leaf(f"runner active (pid {owner})") if owner else ui.muted("runner idle"))
    return f" {ui.DOT} ".join(bits)


def cmd_status(a, s: Settings) -> int:
    lines = [f"{ui.style('bonsai', 'leaf', 'bold')} {ui.muted(__version__)}", ""]
    rows: list[tuple[str, str]] = []
    up = server.is_up(s)
    if up:
        mode = server.current_mode()
        pid = server.server_pid(s)
        detail = "pinned to " + _model_id_text(s, mode) if mode not in (None, "all") else "all profiles"
        rows.append(("server", f"{ui.leaf('●')} {s.base_url} {ui.muted(f'({detail}' + (f', pid {pid})' if pid else ')'))}"))
        gone = server.missing_files()
        if gone:
            rows.append(("problem", ui.error_text(f"refers to {ui.home_path(gone[0])}, which is gone; new models "
                                                  "won't start") + " " + ui.muted("· bonsai start --restart")))
        running = server.running_models(s)
        rows.append(("loaded", ", ".join(f"{_model_id_text(s, str(r.get('model')))} "
                                         f"{ui.muted('(' + str(r.get('state')) + ')')}"
                                         for r in running) or ui.muted("nothing (loads on first request)")))
    else:
        rows.append(("server", f"{ui.faint('○')} stopped {ui.muted('· bonsai start')}"))
    mem = server.memory()
    if mem:
        pressure = {"warn": ui.warn_text("warn"), "critical": ui.error_text("critical")}.get(mem.pressure, mem.pressure)
        rows.append(("memory", f"{ui.gib(mem.wired)} wired {ui.DOT} {ui.gib(mem.free)} available {ui.DOT} "
                               f"swap {ui.gib(mem.swap_used)}" + (f" {ui.DOT} pressure {pressure}" if pressure else "")))
    rows.append(("harness", _harness_line()))
    from .runners import active_project
    here, running = Path.cwd(), active_project()
    plan = _plan_line(here)
    if plan:
        rows.append(("task", plan))
    pad = max(len(k) for k, _ in rows + [("running", "")])
    if running and running != here.resolve():
        # the path on its own line (its middle goes if need be), the plan's progress below it
        rows.append(("running", ui.short_path(running, ui.logo_room() - pad - 2)))
        line = _plan_line(running)
        if line:
            rows.append(("", line))
    lines += [f"{ui.muted(k.ljust(pad))}  {v}" for k, v in rows]
    ui.logo(lines)
    return 0


def _harness_line() -> str:
    """`pi 1.8.0`, or how to get it."""
    from . import harness as harnesses
    h = harnesses.current()
    if h.problem():
        return ui.error_text(f"{h.name} is not installed") + " " + ui.muted("· bonsai setup")
    return f"{ui.leaf(h.name)} {h.version() or ''}".rstrip()


def cmd_profiles(a, s: Settings) -> int:
    from . import harness as harnesses
    h = harnesses.current()
    ui.title(f"Profiles of {s.family.name}")
    cells, uses = [], []
    for p in s.profiles_of().values():
        tags = []
        if p.name == s.default_profile:
            tags.append("code")
        if p.name == s.default_task_profile():
            tags.append("task")
        cells.append([p.name, ui.ctx(p.context), p.kv, f"~{p.wired_gb:.1f} GB", p.decode, ui.tokens(h.room(p))])
        uses.append(("experimental; " if p.experimental else "") + (p.runs_on + "; " if p.runs_on else "") + p.use
                    + ("\u00a0←\u00a0" + ",\u00a0".join(tags) if tags else ""))   # the tag stays in one piece
    # the "use" column gets what is left of the terminal and wraps once; in a narrow
    # terminal it goes on a line of its own under the row
    heads = ["name", "context", "KV", "wired", "decode", "room"]
    room = ui.width() - 4 - sum(max(len(h), *(len(c[i]) for c in cells)) + 2 for i, h in enumerate(heads))

    def styled(line: str) -> str:
        line = line.replace("experimental;", ui.warn_text("experimental") + ";", 1)
        at = line.find("←")
        return (line[:at] + ui.leaf(line[at:]) if at >= 0 else line).replace("\u00a0", " ")

    narrow = room < 30
    rows = []
    for row, use in zip(cells, uses):
        lines = ui.wrap(use, ui.width() - 10 if narrow else room) or [""]
        if len(lines) > 2:
            lines = [lines[0], ui.shorten(" ".join(lines[1:]), ui.width() - 10 if narrow else room)]
        if narrow:
            rows += [[ui.accent(row[0]), *row[1:]], *(" " * 6 + styled(l) for l in lines)]
            continue
        rows.append([ui.accent(row[0]), *row[1:], styled(lines[0])])
        rows += [[""] * len(heads) + [styled(l)] for l in lines[1:]]
    ui.table(heads + ([] if narrow else ["use"]), rows, align="lrlrlrl", indent=4)
    ui.say("")
    ui.hint("wired: with the model loaded, on a 16 GB M1 Pro; keep it under ~13 GB")
    ui.hint(f"room:  what a task session has for its work with {h.title}, whose prompt takes "
            f"~{h.prompt_tokens // 1000}K")
    ui.hint("measure on your Mac: bonsai bench · your own: bonsai profile add")
    for key in cfg.FAMILIES:
        if key != s.model:
            ui.hint(f"{cfg.FAMILIES[key].name}'s: bonsai profile -m {key}; to use it, bonsai model {key}, "
                    f"or once: -m {key}")
    ui.say("")
    return 0


def cmd_model(a, s: Settings) -> int:
    from .install import needed_models
    if a.name and a.name != s.model:
        s.model = a.name
        s.save()
        ui.ok(f"model {ui.accent(s.family.name)}: -p names its profiles now "
              + ui.muted(f"({ui.home_path(Settings.path())})"))
    ui.title("Models")
    rows = []
    for key, fam in cfg.FAMILIES.items():
        files = list(dict.fromkeys(p.model for p in s.model_profiles(key)))
        here = all(cfg.find_model(s, k) for k in files)
        size = ui.size(sum(cfg.MODELS[k].total_size for k in files))
        rows.append([ui.accent(key) + (" " + ui.leaf("←") if key == s.model else ""), fam.name,
                     "downloaded" if here else f"not downloaded ({size})", fam.about])
    ui.table(["model", "name", "files", ""], rows, align="llll", indent=4)
    ui.say("")
    if not all(cfg.find_model(s, k) for k in needed_models(s)):
        ui.hint("download it: bonsai setup")
    ui.hint("choose one: bonsai model NAME · its profiles: bonsai profile · once: -m qwen-35b -p fast")
    ui.say("")
    return 0


def cmd_profile(a, s: Settings) -> int:
    from . import profileedit
    if not a.profile_cmd:
        return cmd_profiles(a, s)
    if a.profile_cmd == "add":
        return profileedit.add(s, a.name, a.base or "")
    if a.profile_cmd == "edit":
        return profileedit.edit(s, a.profile)
    if a.profile_cmd == "remove":
        return profileedit.remove(s, a.profile)
    return profileedit.reset(s, a.profile)


def cmd_code(a, s: Settings) -> int:
    from . import harness as harnesses
    from .preflight import ensure_target, require_cloud, resolve_target
    from .sandbox import SandboxError
    h = harnesses.current()
    h.require()
    target = resolve_target(s, a.profile or "", a.model or "", default_profile=s.default_profile)
    require_cloud(s, target)
    directory = Path(a.dir).expanduser().resolve()
    if not directory.is_dir():
        ui.fail(f"no directory {ui.home_path(directory)}")
        return 2
    if not harnesses.require_pi_sandbox(directory, s, a.unsafe_no_sandbox, kind="code"):
        return 1
    ensure_target(s, target)
    try:
        launch = h.code(directory, s, target, variant=a.variant or "", unsafe=a.unsafe_no_sandbox,
                        extra=a.extra_args)
    except (harnesses.HarnessError, SandboxError) as exc:
        target.close()
        ui.fail(str(exc))
        return 1
    ui.info(f"opening {h.title} with {target.profile.tag if target.profile else target.name} in {ui.home_path(directory)}")
    if not a.unsafe_no_sandbox:
        ui.hint("Pi acts without asking; its sandbox keeps writes in this folder and the network "
                + ("local" if target.profile else "to this model"))
    sys.stdout.flush()
    if launch.cwd:
        os.chdir(launch.cwd)
    if target.gateway:
        target.gateway.hand_over()      # it ends when the agent does
    if launch.env is None:
        os.execv(launch.argv[0], launch.argv)
    else:
        os.execve(launch.argv[0], launch.argv, launch.env)
    return 1   # only reached if exec could not replace this process


def _local_model(a) -> None:
    """`-m qwen-35b`: that local model, for this command alone, as BONSAI_MODEL=qwen-35b would choose
    it (never saved; runs it starts inherit it), so -p names its profiles, and eval list and
    report show a suite's passes on it. On code, task and eval run -m also takes a cloud model,
    under the service's id (qwen/qwen3.8-27b)."""
    if getattr(a, "local_model_ok", False) and a.model in cfg.FAMILIES:
        os.environ["BONSAI_MODEL"] = a.local_model = a.model
        a.model = None


def cmd_task(a, s: Settings) -> int:
    from .task import TaskOptions, run_task
    opts = TaskOptions(
        directory=Path(a.dir).expanduser(), goal=" ".join(a.goal).strip(), restart=a.restart,
        profile=a.profile or "", model=a.model or "",
        variant=a.variant, max_iter=a.max_iter,
        max_minutes=a.max_minutes,
        commit=a.commit, verbose=a.verbose,
        unsafe_no_sandbox=a.unsafe_no_sandbox, assume_yes=a.yes,
    )
    if opts.goal.startswith("@") and Path(opts.goal[1:]).expanduser().is_file():
        opts.goal = Path(opts.goal[1:]).expanduser().read_text().strip()
    elif opts.goal.lower() in TASK_LOOKALIKES:
        # `bonsai task list` would otherwise start a plan whose whole goal is "list".
        ui.fail(f"'{opts.goal}' looks like a command, not a goal")
        ui.hint("resume the plan here:  bonsai task        status:  bonsai status        follow:  bonsai watch")
        ui.hint('a one-word goal needs more words: bonsai task "describe what to build and how to check it"')
        return 2
    return run_task(opts, s)


TASK_LOOKALIKES = {"list", "ls", "status", "resume", "continue", "watch", "clean", "stop", "start", "help",
                   "show", "log", "logs", "restart", "new", "next", "done", "abort", "cancel", "run", "plan"}


def cmd_watch(a, s: Settings) -> int:
    from .watch import watch, watch_target
    return watch(watch_target(a.dir), s, replay=a.lines, follow=not a.dir, verbose=a.verbose)


def cmd_steer(a, s: Settings) -> int:
    from . import steer
    from .watch import runner_of, watch_target
    project = watch_target(a.dir)
    run = runner_of(project)
    if run is None:
        ui.fail(f"no task or eval run is going on in {ui.home_path(project)}")
        ui.hint("bonsai status shows what runs; steer one elsewhere with -d <project>")
        return 1
    project = Path(run["project"])
    message = " ".join(a.message).strip()
    if message == "-":
        message = sys.stdin.read().strip()
    if not message:
        ui.fail('say what the agent should know: bonsai steer "use the existing helper in util.c"')
        return 2
    if len(message) > steer.MAX_CHARS:
        ui.warn(f"long message: only the first {steer.MAX_CHARS} characters go to the agent")
    steer.send(project, message)
    ui.ok(f"sent; the agent gets it after its current tool call {ui.muted('(follow it: bonsai watch)')}")
    return 0


def cmd_checkpoint(a, s: Settings) -> int:
    plan = Plan(Path(a.dir).expanduser())
    try:
        print(plan.checkpoint(task_id=a.task, next_action=a.next, done=a.done, remaining=a.remaining,
                              files=a.files, command=a.command, result=a.result,
                              read_ranges=a.read_ranges, status=a.status))
    except PlanError as exc:
        print(f"bonsai checkpoint: {exc}", file=sys.stderr)
        return 1
    return 0


def cmd_bench(a, s: Settings) -> int:
    from . import bench
    if server.is_up(s) and _server_in_use(a.yes, "benchmarking unloads the model, which"):
        return 1
    sizes = [int(x) for x in a.sizes.split(",") if x.strip()]
    return bench.run(s, a.profiles, sizes, a.max_tokens)


def no_evals() -> int:
    ui.fail("this bonsai is installed without the evals; they run from a clone of the repository")
    ui.hint(f"git clone {cfg.REPO_URL} && cd bonsai-mac")
    ui.hint("uv tool install --editable . --force      then: bonsai eval")
    return 1


def cmd_completion(a, s: Settings) -> int:
    from .completion import SCRIPTS
    print(SCRIPTS[a.shell], end="")
    return 0


def cmd_version(a, s: Settings) -> int:
    print(f"bonsai {__version__}")
    return 0


# --------------------------------------------------------------------------
# Parser

class _Parser(argparse.ArgumentParser):
    def error(self, message):
        if message.startswith("the following arguments are required"):
            # Something missing: show what to give (the choices, where bonsai knows them)
            # and how, instead of an error that sends you to --help.
            for line in incomplete_lines(self):
                ui.say(line)
            raise SystemExit(2)
        ui.fail(message)
        ui.hint(f"see: {self.prog} --help")
        raise SystemExit(2)

    def print_help(self, file=None):
        for line in help_lines(self):
            ui.say(line)


# Options several commands share, described the same way everywhere
PROFILE_HELP = ("local profile of the model (-m, else `bonsai model`): lite, fast, long, max, or one of "
                "yours from `bonsai profile` (default: {key} in config.json, normally `{default}`)")
LOCAL_MODEL_HELP = "the model whose profiles these are: " + " or ".join(cfg.FAMILIES) + " (default: `bonsai model`)"
MODEL_HELP = ("the model: " + " or ".join(cfg.FAMILIES) + " for this command (default: `bonsai model`), "
              "or a cloud model, e.g. qwen/qwen3.8-27b (see `bonsai cloud`)")
EFFORT_HELP = "reasoning effort, e.g. low, medium or high (default high)"


def build_parser() -> argparse.ArgumentParser:
    p = _Parser(prog="bonsai", add_help=False)
    p.add_argument("-h", "--help", action="store_true")
    p.add_argument("-V", "--version", action="store_true")
    sub = p.add_subparsers(dest="command", parser_class=_Parser)

    def add(name, func, help_text, **kw):
        sp = sub.add_parser(name, help=help_text, description=help_text, **kw)
        sp.set_defaults(func=func)
        return sp

    sp = add("setup", cmd_setup, "Install the runtime, the model and the agent, Pi (safe to rerun).")
    sp.add_argument("-y", "--yes", action="store_true", help="answer yes to every question")
    sp.add_argument("--model-dir", help="the folder to look for models in and download them to; remembered "
                    "(default ~/.local/share/bonsai/models)")
    sp.add_argument("--skip-model", action="store_true", help="do not download the model")
    sp.add_argument("--model", choices=list(cfg.FAMILIES),
                    help="the model to set up and use from now on (as `bonsai model NAME`): "
                         + ", ".join(f"{k} ({f.about})" for k, f in cfg.FAMILIES.items()))
    sp.add_argument("--download", choices=list(cfg.MODELS), metavar="FILE", action="append",
                    help="also download this file (and what it runs on) for profiles and suites that name "
                         "it, such as bonsai (Q2_0) or bonsai-pq2; repeatable")

    sp = add("model", cmd_model, "Show the models, or choose the one bonsai runs (and whose profiles -p "
             "names) from now on.")
    sp.add_argument("name", nargs="?", choices=list(cfg.FAMILIES), help="the model to use")

    sp = add("uninstall", cmd_uninstall, "Remove bonsai's server, config and (if you agree) the model.")
    sp.add_argument("-y", "--yes", action="store_true", help="answer yes to every question")
    sp.add_argument("--keep-model", action="store_true", help="keep the downloaded model")

    sp = add("start", cmd_start, "Start the model server. Profiles load on first use; name one to load it now.")
    sp.set_defaults(local_model_ok=True)
    sp.add_argument("profile", nargs="?", help="profile to load right away (see `bonsai profile`)")
    sp.add_argument("--pin", dest="only", metavar="PROFILE",
                    help="serve only this profile, so no other request can swap it out (good for long runs)")
    sp.add_argument("-m", "--model", choices=list(cfg.FAMILIES), help=LOCAL_MODEL_HELP)
    sp.add_argument("--restart", action="store_true", help="restart if already running")
    sp.add_argument("-y", "--yes", action="store_true", help="restart even if a running task uses the server")

    sp = add("stop", cmd_stop, "Stop the server and unload the model.")
    sp.add_argument("-y", "--yes", action="store_true", help="stop even if a running task uses the server")
    sp = add("cloud", cmd_cloud, "Show or set the service that runs cloud models (`-m qwen/qwen3.8-27b`): "
             "OpenRouter, or another OpenAI-compatible one.")
    sp.add_argument("model", nargs="?", help="ask the service about this model: its window and price")
    sp.add_argument("--key", action="store_true", help="save the service's key (asks for it, or reads it from "
                    "stdin); OPENROUTER_API_KEY or BONSAI_CLOUD_KEY in the environment works too")
    sp.add_argument("--forget-key", action="store_true", help="delete the saved key")
    sp.add_argument("--url", help=f"the service's address (default {cfg.DEFAULT_CLOUD_URL})")
    add("status", cmd_status, "Show the server, loaded model, memory and the task in this directory.")
    sp = add("profile", cmd_profile, "List the profiles (context size, KV cache, memory, speed), or add, change "
             "or remove your own in config.json, one value at a time.")
    sp.set_defaults(local_model_ok=True)
    sp.add_argument("-m", "--model", choices=list(cfg.FAMILIES), help=LOCAL_MODEL_HELP)
    psub = sp.add_subparsers(dest="profile_cmd", parser_class=_Parser)

    def model_option(e) -> None:   # after the subcommand too; SUPPRESS keeps one given before it
        e.add_argument("-m", "--model", choices=list(cfg.FAMILIES), default=argparse.SUPPRESS, help=LOCAL_MODEL_HELP)
    e = psub.add_parser("add", help="a new profile, starting from another one's values",
                        epilog="examples:\n  bonsai profile add fast36             # asks for each value, lite's in brackets\n"
                               "  bonsai profile add big --from long    # starting from long's values",
                        formatter_class=argparse.RawDescriptionHelpFormatter)
    e.add_argument("name", help="its name: lower-case letters, digits and dashes")
    e.add_argument("--from", dest="base", metavar="PROFILE", help="the model's profile to start from (default: lite)")
    model_option(e)
    e = psub.add_parser("edit", help="change a profile's values (a built-in one too: only the changes are kept)")
    e.add_argument("profile", help="the profile (see `bonsai profile`)")
    model_option(e)
    e = psub.add_parser("remove", help="remove one of your profiles (built-in ones stay)")
    e.add_argument("profile", help="the profile (see `bonsai profile`)")
    model_option(e)
    e = psub.add_parser("reset", help="give a built-in profile its built-in values again")
    e.add_argument("profile", help="the built-in profile")
    model_option(e)

    sp = add("code", cmd_code, "Open the agent, Pi, on the local model in a project.")
    sp.set_defaults(local_model_ok=True)
    sp.add_argument("dir", nargs="?", default=".", help="project directory (default: current)")
    sp.add_argument("-p", "--profile", help=PROFILE_HELP.format(key="default_profile", default="lite"))
    sp.add_argument("-m", "--model", help=MODEL_HELP)
    sp.add_argument("--effort", dest="variant", metavar="LEVEL",
                    help=EFFORT_HELP)
    sp.add_argument("--unsafe-no-sandbox", action="store_true",
                    help="run Pi without its sandbox (only in a VM or a throwaway account)")
    sp.set_defaults(extra_args=[])
    sp.epilog = "extra arguments for Pi go after --, e.g. bonsai code -- --continue"

    sp = add("task", cmd_task,
             "Work through a big job: a plan in .bonsai/, one small task per fresh agent session.",
             epilog='examples:\n  bonsai task "Add JSON pointer support to parson; `make test` must pass"\n'
                    "  bonsai task              # resume\n  bonsai task @goal.md     # goal from a file\n"
                    '  bonsai task --new "…"    # a new plan, the old one archived',
             formatter_class=argparse.RawDescriptionHelpFormatter)
    sp.set_defaults(local_model_ok=True)
    sp.add_argument("goal", nargs="*", help="what to build and how to verify it (omit to resume)")
    sp.add_argument("--new", dest="restart", action="store_true",
                    help="archive the existing plan and start a new one with this goal")
    sp.add_argument("-p", "--profile", help="local profile (default: task_profile in config.json, normally `fast`)")
    sp.add_argument("-m", "--model", help=MODEL_HELP)
    sp.add_argument("-d", "--dir", default=".", help="project directory (default: current)")
    sp.add_argument("--max-sessions", dest="max_iter", type=int, default=30, help="stop after N sessions (default 30)")
    sp.add_argument("--max-minutes", type=float, default=cfg.TASK_MAX_MINUTES,
                    help="time limit for this call (a resumed run gets a new one); a session still "
                         f"running then is stopped (default {cfg.TASK_MAX_MINUTES:g} = 12 h)")
    sp.add_argument("--commit", action="store_true", help="git commit after every session")
    sp.add_argument("--effort", dest="variant", metavar="LEVEL", default="high", help=EFFORT_HELP)
    sp.add_argument("-v", "--verbose", action="store_true",
                    help="show every thought, the whole tool command, its output and raw lines")
    sp.add_argument("-y", "--yes", action="store_true",
                    help="start even if another task uses the model server")
    sp.add_argument("--unsafe-no-sandbox", action="store_true",
                    help="run without the harness's sandbox (only in a VM or a throwaway account)")

    sp = add("watch", cmd_watch, "Follow the running task from any directory.")
    sp.add_argument("-d", "--dir", help="project or eval run to watch (default: the running task or eval run, "
                                        "and the ones after it; else this directory)")
    sp.add_argument("-n", "--lines", type=int, default=30, help="lines of history to replay (default 30)")
    sp.add_argument("-v", "--verbose", action="store_true",
                    help="show every thought, the whole tool command, its output and diffs")

    sp = add("steer", cmd_steer,
             "Tell the agent of the running task or eval run something, without stopping it.",
             epilog='examples:\n  bonsai steer "the tests are in tests/, not test/"\n'
                    '  bonsai steer "skip the docs; T7 only needs the code"\n'
                    "  bonsai steer - < note.txt",
             formatter_class=argparse.RawDescriptionHelpFormatter)
    sp.add_argument("message", nargs="*", help="what to tell it (- reads it from stdin)")
    sp.add_argument("-d", "--dir", help="project or eval run (default: the running one)")

    sp = add("checkpoint", cmd_checkpoint, "Record task progress in .bonsai/ (used by the agent).")
    sp.add_argument("--task", default="", help="task id (default: the current task)")
    sp.add_argument("--next", default="", help="exact next action")
    sp.add_argument("--status", default="in_progress", choices=("in_progress", "done", "blocked"),
                    help="the task's status (default in_progress)")
    sp.add_argument("--done", default="", help="finished items, ';'-separated")
    sp.add_argument("--remaining", default="", help="remaining items, ';'-separated")
    sp.add_argument("--files", default="", help="changed files, ','-separated")
    sp.add_argument("--command", default="", help="last command run (e.g. the verify command)")
    sp.add_argument("--result", default="", help="its result, short")
    sp.add_argument("--read-ranges", default="", help="file:start-end ranges used, ','-separated")
    sp.add_argument("-d", "--dir", default=".", help="project directory (default: current)")

    sp = add("bench", cmd_bench, "Measure load time, prefill/decode speed and memory per profile.")
    sp.set_defaults(local_model_ok=True)
    sp.add_argument("profiles", nargs="*", help="profiles to test (default: all of the model's)")
    sp.add_argument("-m", "--model", choices=list(cfg.FAMILIES), help=LOCAL_MODEL_HELP)
    sp.add_argument("--sizes", default="4000,24000", help="prompt sizes in tokens (default 4000,24000)")
    sp.add_argument("--max-tokens", type=int, default=64, help="tokens to generate per request (default 64)")
    sp.add_argument("-y", "--yes", action="store_true", help="run even if a task uses the model server")

    if evals():
        evals().add_commands(add)

    sp = add("completion", cmd_completion, "Print the tab-completion script for zsh or bash.",
             epilog="examples:\n  bonsai setup                         # offers to install it\n"
                    "  bonsai completion zsh > ~/.bonsai.zsh  # or by hand; then source it from ~/.zshrc",
             formatter_class=argparse.RawDescriptionHelpFormatter)
    sp.add_argument("shell", choices=("zsh", "bash"), help="your shell (macOS: zsh)")

    add("version", cmd_version, "Print the version.")
    _fill_descriptions(p)
    return p


def _fill_descriptions(parser: argparse.ArgumentParser) -> None:
    """A subcommand's --help starts with the line its parent lists it with."""
    for a in parser._actions:
        if isinstance(a, argparse._SubParsersAction):
            for c in a._choices_actions:
                sub = a.choices[c.dest]
                text = sub.description or c.help or ""
                sub.description = text + ("." if text and text[-1] not in ".!?" else "")
                _fill_descriptions(sub)


def stale_checkout(start: Path) -> Path | None:
    """The bonsai-mac checkout around `start`, if its code isn't the code running now.

    `uv tool install git+…` installs a copy; after a pull or a local change, `bonsai`
    still runs the old one, and e.g. suite files written for the new code look broken."""
    running = Path(__file__).resolve().parent
    for d in (start, *start.parents):
        src = d / "src" / "bonsai"
        if not (src / "__init__.py").is_file():
            continue
        try:
            if 'name = "bonsai-mac"' not in (d / "pyproject.toml").read_text():
                return None
            if src.resolve() == running:
                return None
            files = {p.relative_to(src) for p in (*src.glob("*.py"), *src.glob("data/*"))}
            files |= {p.relative_to(running) for p in (*running.glob("*.py"), *running.glob("data/*"))}
            same = all((src / f).is_file() and (running / f).is_file()
                       and (src / f).read_bytes() == (running / f).read_bytes() for f in files)
        except OSError:
            return None
        return None if same else d
    return None


def _interrupt(signum, frame):
    raise KeyboardInterrupt


def install_signal_handlers() -> None:
    """Ctrl-C and `kill` both stop bonsai cleanly (sessions aborted, locks released),
    even when started from a context that ignores SIGINT."""
    import signal
    try:
        signal.signal(signal.SIGINT, signal.default_int_handler)
        signal.signal(signal.SIGTERM, _interrupt)
    except ValueError:  # not in the main thread (e.g. embedded); keep the defaults
        pass


def _long_option_names(parser: argparse.ArgumentParser) -> set[str]:
    """Every `--name` in the parser tree, for spotting `-name` typos."""
    names: set[str] = set()
    todo = [parser]
    while todo:
        p = todo.pop()
        for action in p._actions:
            for option in action.option_strings:
                if option.startswith("--"):
                    names.add(option[2:])
            if isinstance(action, argparse._SubParsersAction):
                todo.extend(action.choices.values())
    return names


def _one_dash_long(argv: list[str], names: set[str]) -> str:
    """`-harness` when `--harness` exists. argparse would otherwise read `-h` and show help,
    or take `-model` as `-m odel`."""
    for token in argv:
        if token == "--":
            break
        if len(token) > 2 and token.startswith("-") and not token.startswith("--"):
            if token[1:] in names:
                return token
    return ""


def _retire_login_item() -> int:
    """What the login item of `bonsai autostart on` (before 0.6.0) runs at every login. That
    option is gone: launchd would restart the failing command every 10 seconds, so the item
    removes itself instead, and exits 0 so launchd lets it be."""
    print("bonsai: `bonsai autostart` is gone (code, task and eval start the server); "
          f"removing its login item {server.launch_agent_path()}", file=sys.stderr)
    server.autostart_off()
    return 0


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv == ["start", "--foreground"]:
        return _retire_login_item()
    if argv[:1] == ["__complete"]:          # what the shell's tab completion asks
        from .completion import complete
        return complete(argv[1:])
    parser = build_parser()
    if argv[:1] == ["help"] and argv[1:]:      # `bonsai help eval report` = `bonsai eval report --help`
        argv = [*argv[1:], "--help"]
    if not argv or argv[0] in ("-h", "--help", "help"):
        print_help()
        return 0
    if argv[0] in ("-V", "--version"):
        argv = ["version"]
    known = {name.split()[0] for _, rows in command_sections() for name, _ in rows} | {"checkpoint", "eval", "version"}
    if argv[0] == "eval" and not evals():
        return no_evals()
    if not argv[0].startswith("-") and argv[0] not in known:
        ui.fail(f"unknown command '{argv[0]}'")
        ui.hint("see: bonsai --help")
        return 2
    # `bonsai code -- --continue`: everything after -- goes to the agent untouched
    passthrough: list[str] = []
    if argv[0] == "code" and "--" in argv:
        i = argv.index("--")
        argv, passthrough = argv[:i], argv[i + 1:]
    wrong = _one_dash_long(argv, _long_option_names(parser))
    if wrong:
        ui.fail(f"unknown option '{wrong}'")
        ui.hint(f"did you mean:  --{wrong[1:]}")
        return 2
    try:
        cwd = Path.cwd()
    except FileNotFoundError:
        ui.fail("this terminal's directory no longer exists")
        ui.hint("cd into your project again")
        return 1
    if "/.Trash/" in str(cwd) + "/":
        ui.fail(f"this terminal is still in a folder that was moved to the Trash: {ui.home_path(cwd)}")
        ui.hint("cd into your project again (a shell keeps its directory when the folder is moved)")
        return 1
    ARGV[:] = argv
    args = parser.parse_args(argv)
    _local_model(args)
    if passthrough:
        args.extra_args = passthrough
    if not getattr(args, "func", None):
        print_help()
        return 0
    if args.func not in (cmd_checkpoint, cmd_version):
        cfg.keep_private()
        checkout = stale_checkout(cwd)
        if checkout:
            ui.warn(f"the bonsai you are running is not the code in {ui.home_path(checkout)}")
            ui.hint(f"to run that code: uv tool install --editable {ui.home_path(checkout)} --force")
    install_signal_handlers()
    try:
        settings = Settings.load()
        return int(args.func(args, settings) or 0)
    except cfg.ConfigError as exc:
        ui.fail(str(exc))
        if "profile" in str(exc):
            ui.hint("see them with: bonsai profile")
        return 2
    except KeyboardInterrupt:
        ui.say("")
        return 130
    except BrokenPipeError:
        return 0
