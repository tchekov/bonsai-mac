"""Command line entry point."""
from __future__ import annotations

import argparse
import difflib
import importlib.util
import itertools
import os
import shutil
import sys
import time
from pathlib import Path
from typing import Callable, Union

from . import __version__, machine, server, tasktree, ui
from . import config as cfg
from .clihelp import ARGV, command_rows, example_lines, help_lines, incomplete_lines, name_rows
from .config import Settings
from .models import FILES, MODELS
from .plan import Plan, PlanError

COMMANDS = [
    ("Work", [
        ("setup", "install the server, the model and the agent (Pi)"),
        ("code [dir]", "work together with the agent in a project"),
        ('task ["goal"]', "let it do a big job alone, task by task; without a goal, list your plans"),
        ('steer "message"', "tell the working agent something without stopping it"),
        ("watch", "follow the running task from any terminal"),
        ("status", "the task's progress, the loaded model, memory"),
        ("garden", "your past tasks, each as the tree it grew"),
    ]),
    ("Model", [
        ("model [name]", "show the local models, or choose the one to use"),
        ("profile [add|edit|…]", "the profiles: lite, fast, long, max or your own"),
        ("bench [profile…]", "measure the profiles' speed and memory"),
        ("start [profile]", "start the model server (code and task do so too)"),
        ("stop", "stop the server and free the memory"),
        ("cloud", "use cloud models too: the service and its key"),
    ]),
    ("More", [
        ("doctor", "check the installation, the model server and the sandbox"),
        ("completion zsh|bash", "complete commands with Tab (setup offers it)"),
        ("uninstall", "remove what setup installed (asks first)"),
    ]),
]

EXAMPLES = [
    ("bonsai code", "make quick changes together with the agent, in this folder"),
    ('bonsai task "Add JSON Pointer to parson.c; make test must pass"',
     "leave it alone with a big job: it plans, then works task by task"),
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
        ui.say(f"  {ui.style(section, 'bold')}")
        for line in name_rows([(ui.accent(name), desc) for name, desc in rows]):
            ui.say(line)
        ui.say("")
    for line in example_lines(EXAMPLES + ([evals().EXAMPLE] if evals() else [])):
        ui.say(line)
    ui.say("")
    ui.say(f"  {ui.muted('Details:')} {ui.accent('bonsai <command> --help')}")
    ui.say("")


# --------------------------------------------------------------------------
# Commands

def cmd_setup(a, s: Settings) -> int:
    from .install import remove_model, setup
    if a.remove:
        return remove_model(s, a.remove, assume_yes=a.yes)
    return setup(s, assume_yes=a.yes, model_dir=a.model_dir or "", skip_model=a.skip_model,
                 download=tuple(a.download or ()))


def cmd_doctor(a, s: Settings) -> int:
    from . import doctor
    return doctor.try_sandbox() if a.sandbox else doctor.doctor()


def cmd_uninstall(a, s: Settings) -> int:
    from .install import uninstall
    return uninstall(s, assume_yes=a.yes, keep_model=a.keep_model)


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
        ui.hint(f"models load on first use; to load one now: `bonsai start {s.default_profile}`")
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
    ui.info("left the server running" + ("" if sys.stdin.isatty() else " (`-y` does it without asking)"))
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
            s.change(cloud_url=cloud.check_url(a.url))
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
                ui.hint(f"any of them may answer; `-m {m.id}@<provider>` names the only one that may")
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
    ui.say("")
    ui.hint("Prompts, code and command output go to the service, and runs cost money. Give the key a "
            "spending limit there.")
    ui.say("")
    example = "qwen/qwen3.8-27b"
    for line in command_rows([
            *([] if where else [("bonsai cloud --key", "save your key")]),
            (f"bonsai cloud {example}", "a model's window and price, by the service's name for it"),
            (f"bonsai code -m {example}", "work with it"),
            *([(f"bonsai code -m {example}@crusoe/bf16", "the same, from one provider only")]
              if cloud.is_openrouter(s) else [])]):
        ui.say(line)
    ui.say("")
    return 0


STATES = {"running": ("● running", ui.leaf), "paused": ("○ paused", ui.muted), "stopped": ("○ stopped", ui.muted),
          "done": ("✓ complete", ui.leaf), "blocked": ("! stuck", ui.warn_text)}
BAR = 10                    # columns of a progress bar, and of the longest state


def _state(name: str, text: str = "") -> str:
    """A state and what is said about it, which starts in the same column after every state and every bar."""
    shown, colour = STATES[name]
    return colour(shown) + (" " * (BAR - len(shown) + 2) + text if text else "")


def _below_state(text: str) -> Value:
    """A line that goes on under such a text, or at the left where it would be too long."""
    return lambda room: " " * (BAR + 2) + text if BAR + 2 + ui.visible_len(text) <= room else text


# What stands beside a label: text that is wrapped, or a function that makes one line of it for the columns
# there are, because it knows what to leave out
Value = Union[str, Callable[[int], str]]


def _kv_lines(rows: list[tuple[str, Value]], indent: int, limit: int) -> list[str]:
    """ui.kv_lines for such rows."""
    room = limit - indent - max(len(label) for label, _ in rows) - 2
    return ui.kv_lines([(label, value(room) if callable(value) else value) for label, value in rows], indent, limit)


def _plan_rows(directory: Path, beside_a_run: bool = False) -> tuple[list[Value], str]:
    """What `bonsai status` says about the plan in `directory`: its lines (none without a plan; one if
    it waits here while something runs elsewhere), and "running", "paused", "asks" (the agent needs an
    answer) or the plan's own status ("done", "blocked")."""
    plan = Plan(directory)
    if not plan.exists():
        return [], ""
    try:
        state = plan.load()
    except PlanError as exc:
        return [ui.error_text(f"{ui.FAIL} {exc}")], "blocked"
    done, total = Plan.counts(state)
    status = Plan.overall_status(state)
    task = None if status == "done" else Plan.next_task(state)
    if plan.lock_owner():
        status = "running"
    elif status not in ("done", "blocked"):
        status = "paused"
    about = f"{task.id} {' '.join(ui.safe(task.title).split())}" if task else ""
    if status == "blocked":
        about = f"only blocked tasks are left{f' {ui.DOT} {about}' if about else ''}"
    shown = _state(status, f"this folder's plan: {done} of {total} done" if beside_a_run else about)
    if status == "blocked" and any(t.waits_for_answer for t in Plan.tasks(state)):
        status = "asks"
    if beside_a_run:
        return [shown], status
    # The bar comes first, so that it starts where the memory bar does
    return [f"{ui.progress_bar(done / total if total else 0, BAR)}  {done} of {total} tasks done",
            lambda room: ui.clip(shown, room)], status


def _run_name(project: Path) -> Value:
    """An eval run by its id, which says when it started, the Mac, the problem, the model and the profile.
    Its folder is always evals/runs/<id>/repo. If the id is too long, the Mac goes first. Any other project
    by its folder."""
    if not (project.parent / "run.json").exists():
        return lambda room: ui.short_path(project, room)
    name, start = project.parent.name, len("2026-12-30-2247")
    return lambda room: name if len(name) <= room else f"{name[:start]}…{name[start + 1 + len(name) - room:]}"


def _run_rows(run: dict) -> tuple[list[Value], str]:
    """The same about a run that is going on (runners.py), which may have no plan."""
    from . import events, watch
    project, kind = Path(run["project"]), run.get("kind", "task")
    if kind == "bench":
        return [_state("running", "benchmark")], ""
    logs = watch.session_logs(project)
    if kind == "task":
        rows, status = _plan_rows(project)
        if status == "running":
            said, stats = events.read_log(logs[-1]) if logs else ([], None)
            over = not said or said[-1].get("type") == "session_end"
            rows.append(_below_state("a session is starting" if over else events.live_detail(stats)))
        return rows, status
    if not logs:                        # the model is still loading
        return [_state("running", "single session")], "running"
    stats = events.read_log(logs[-1])[1]
    took = ui.duration(max(0.0, time.time() - stats.started_ms / 1000)) if stats.started_ms else ""
    return [_state("running", "single session" + (f" {ui.DOT} {took}" if took else "")),
            _below_state(events.live_detail(stats))], "running"


def _server_rows(s: Settings) -> list[tuple[str, str]]:
    if not server.is_up(s):
        return [("server", _state("stopped", ui.muted("code and task start it")))]
    mode, pid = server.current_mode(), server.server_pid(s)
    detail = [] if mode in (None, "all") else ["pinned to " + _model_id_text(s, mode)]
    detail += [f"pid {pid}"] if pid else []
    rows = [("server", _state("running", s.base_url) + (ui.muted(f" ({', '.join(detail)})") if detail else ""))]
    gone = server.missing_files()
    if gone:
        rows.append(("", ui.error_text(f"{ui.FAIL} it refers to {ui.home_path(gone[0])}, which is gone: new models won't start")))
        rows.append(("", f"  restart it: {ui.accent('bonsai start --restart')}"))
    loaded = ", ".join(f"{_model_id_text(s, str(r.get('model')))} {ui.muted('(' + str(r.get('state')) + ')')}"
                       for r in server.running_models(s))
    return rows + [("loaded", loaded or ui.muted("nothing yet: the first request loads the model"))]


STATUS_WITH_TREE = 100      # columns from which the tree fits beside the rows


def _agent_text() -> str:
    from . import harness
    if harness.executable() is None:
        return f"{ui.warn_text('! Pi is not installed')}  {ui.marked('`bonsai setup` gets it', ui.muted)}"
    return f"Pi {harness.version() or ''}".rstrip()


def _memory_warning(level: str) -> str:
    """What to do when wired memory nears its limit. Closing just any app doesn't help, because macOS
    can swap an app's ordinary memory out. What an app keeps for the GPU or for video can be wired."""
    from .preflight import VIDEO_WARN_GB
    video = machine.video_memory()
    advice = (f"macOS holds {video:.1f} GB for video; use a still wallpaper and stop videos"
              if video >= VIDEO_WARN_GB else "stop videos, games and other local models, which use the GPU")
    if level == "critical":
        return ui.marked(f"! memory is almost full: {advice}, or run `bonsai stop`", ui.error_text)
    return ui.warn_text(f"! memory is getting full: {advice}")


def _load_row(cpu: machine.CpuMeter) -> list[tuple[str, Value]]:
    """How busy the Mac is. The bar is the GPU's, which does the model's work. The power is the whole Mac's."""
    gpu, cores, power = machine.gpu_load(), cpu.percent(), machine.power()
    items = [f"{gpu}% GPU" if gpu is not None else "", f"{cores}% CPU" if cores is not None else "",
             f"{power.watts:.0f} W" if power else ""]
    bar = ui.progress_bar(gpu / 100, BAR) + "  " if gpu is not None else ""
    return [("load", bar + f" {ui.DOT} ".join(filter(None, items)))] if any(items) else []


def status_lines(s: Settings, agent: str, cpu: machine.CpuMeter, task_tree: bool = False) -> list[str]:
    """`task_tree`: with the tree of the task, as large as the terminal allows, instead of bonsai's own."""
    from .runners import running_tasks
    here = Path.cwd().resolve()
    runs = sorted(running_tasks(), key=lambda r: str(r.get("started", "")), reverse=True)
    grown = _task_tree(s, here, runs) if task_tree else None
    with_logo = not grown and ui.width() >= STATUS_WITH_TREE
    missing = ui.marked("`bonsai setup` gets it", ui.muted)
    found = all(cfg.find_model(s, k) for k in s.model_files())
    rows: list[tuple[str, Value]] = [
        ("model", s.model_name + ("" if found else f"  {ui.warn_text('! not downloaded')}  {missing}")),
        ("agent", agent), *_server_rows(s)]
    mem = machine.memory()
    if mem:
        bar = ui.progress_bar(mem.wired / mem.total, BAR) + "  " if mem.total else ""
        rows.append(("memory", f"{bar}{ui.gib(mem.wired)} wired {ui.DOT} {ui.gib(mem.free)} free {ui.DOT} "
                               f"{ui.gib(mem.swap_used)} swap"))
        if mem.level:
            rows.append(("", _memory_warning(mem.level)))
    rows += _load_row(cpu)
    mine = next((r for r in runs if Path(r["project"]).resolve() == here), None)
    lines, status = _run_rows(mine) if mine else _plan_rows(here, beside_a_run=bool(runs))
    waits = not mine and status in ("paused", "blocked", "asks")
    others: list[tuple[str, Value]] = []
    for run in runs:
        if run is not mine:
            state, its_status = _run_rows(run)
            others += [("task", _run_name(Path(run["project"]))), *(("", line) for line in state)]
            if status != "running":     # what runs decides the hint, not a plan that waits here
                status = its_status
    shown = [("" if i else "here" if others and not mine else "task", line) for i, line in enumerate(lines)]
    rows += shown + others if mine else others + shown
    if task_tree and not grown:
        rows.append(("tree", ui.marked("none yet: it grows with `bonsai task \"goal\"`", ui.muted)))
    head = ui.style(f"bonsai {__version__}", "leaf", "bold")
    follow = {"running": "follow it: `bonsai watch` · tell the agent something: `bonsai steer \"…\"`",
              "paused": "go on with it: `bonsai task --resume`",
              "blocked": "try the blocked tasks again: `bonsai task --resume`",
              "asks": "answer the agent's question and go on: `bonsai task --resume`"}.get(status)
    hints = [follow] if follow else []
    if waits:
        hints.append(f"cancel {'the plan in this folder' if others else 'it'}: `bonsai task --cancel`")
    below = ["", *ui.wrap("    " + ui.marked(" · ".join(hints), ui.muted), ui.width() - 1)] if hints else []
    if grown:
        body = _with_task_tree(grown, head, rows, len(below))
    elif with_logo:
        body = ui.beside_tree([head, *_kv_lines(rows, 2, ui.logo_room() - 1)])
    else:
        body = _alone(head, rows)
    return ["", *body, *below, ""]


TEXT_BESIDE = 64            # columns that the tree of a task leaves for the rows beside it, at least
TEXT_WIDEST = 100           # longer lines are hard to read


def _alone(head: str, rows: list[tuple[str, Value]]) -> list[str]:
    """The rows with nothing beside them. The last column stays free, because the live view needs it."""
    return [f"  {head}", *_kv_lines(rows, 4, ui.width() - 1)]


def _task_tree(s: Settings, here: Path, runs: list[dict]) -> tasktree.Tree | None:
    """The tree of the task that runs in this folder, or else of the newest one that runs, or else of the
    plan that waits here."""
    from .summary import read_records
    tasks = sorted((r for r in runs if r.get("kind", "task") == "task"), key=lambda r: Path(r["project"]).resolve() != here)
    run = tasks[0] if tasks else {"project": here}
    plan = Plan(Path(run["project"]))
    try:
        return tasktree.of_plan(plan.load(), read_records(plan.logs), str(run.get("model") or s.model),
                                working=bool(tasks)) if plan.exists() else None
    except PlanError:       # the plan's row says what is wrong
        return None


def _with_task_tree(tree: tasktree.Tree, head: str, rows: list[tuple[str, Value]], below: int) -> list[str]:
    """The tree above the rows or beside them, wherever it gets larger, but never smaller than bonsai's own.
    `below`: the rows under both."""
    window = shutil.get_terminal_size((100, 24))
    free = window.lines - below - 3         # an empty row at both ends, and the prompt
    alone = _alone(head, rows)
    above = tasktree.largest(window.columns - 4, free - len(alone) - 1) or tasktree.SMALL
    beside = tasktree.largest(window.columns - TEXT_BESIDE - 7, free)
    if beside and beside > above:
        room = min(window.columns - beside[0] - 7, TEXT_WIDEST)
        return ui.beside(tree.lines(*beside), [head, *_kv_lines(rows, 2, room)], room)
    return [*(f"  {line}" for line in tree.lines(*above)), "", *alone]


def cmd_status(a, s: Settings) -> int:
    agent = _agent_text()       # asked once: it can take the agent half a second to say its version
    cpu = machine.CpuMeter()    # after that, or it would measure the agent's start
    if a.live and ui.TTY:
        ui.live(lambda: status_lines(s, agent, cpu, a.tree) + [ui.muted("    every 2 seconds · Ctrl-C ends it")])
        return 0
    for line in status_lines(s, agent, cpu, a.tree):
        ui.row(line)
    return 0


def cmd_garden(a, s: Settings) -> int:
    from . import garden
    if a.on or a.off:
        return garden.turn_on(s) if a.on else garden.turn_off(s)
    return garden.garden(s)


def cmd_profiles(a, s: Settings) -> int:
    from . import harness
    ui.title(f"Profiles of {s.model_name}")
    rows = []
    for p in s.profiles_of().values():
        default = [cmd for cmd, name in (("code", s.default_profile), ("task", s.default_task_profile())) if name == p.name]
        use = (ui.warn_text("experimental") + ": " if p.experimental else "") + (p.setup + "; " if p.setup else "") + p.use
        rows.append([ui.accent(p.name), ui.ctx(p.context), p.kv, f"{p.wired_gb:.1f} GB", p.decode.replace(" tok/s", ""),
                     ui.tokens(harness.room(p)), ", ".join(default), use])
    ui.table(["name", "context", "KV", "wired", "t/s", "room", "used by", "use"], rows, align="lrlrlrll",
             indent=4, wrap_last=True)
    ui.say("")
    ui.kv([("wired", ui.muted("memory with the model loaded; keep it under ~13 GB on a 16 GB Mac")),
           ("t/s", ui.muted("tokens a second, with an empty and a full context, on an M1 Pro")),
           ("room", ui.muted("tokens a task session has for its work, next to Pi's prompt"))])
    ui.say("")
    for line in command_rows([
            (f"bonsai code -p {next(iter(s.profiles_of()))}", "use one; task takes -p too"),
            ("bonsai bench", "measure them on this Mac"),
            ("bonsai profile add <name>", "make your own"),
            *((f"bonsai profile -m {key}", f"those of {m.name}") for key, m in MODELS.items()
              if key != s.model and m.profiles)]):
        ui.say(line)
    ui.say("")
    return 0


def cmd_model(a, s: Settings) -> int:
    if a.name:
        ui.ok(f"bonsai uses {ui.accent(s.model_name)} and its profiles from now on "
              + ui.muted(f"({ui.home_path(Settings.path())})"))
    ui.title("Models")
    rows, spare = [], False
    for key, m in MODELS.items():
        files = s.model_files(key)
        here = all(cfg.find_model(s, k) for k in files)
        spare = spare or here and key != s.model
        size = ui.size(sum(FILES[k].total_size for k in files))
        rows.append([f"{ui.leaf('●') if key == s.model else ' '} {ui.accent(key)}", m.name,
                     "yes" if here else ui.muted(f"no, {size}"), m.about])
    ui.table(["  model", "name", "downloaded", "about"], rows, indent=2, wrap_last=True)
    ui.say("")
    here = all(cfg.find_model(s, k) for k in s.model_files())
    for line in command_rows([
            *([] if here else [("bonsai setup", "download the chosen one (●)")]),
            ("bonsai model <name>", "choose another"),
            *([("bonsai setup --remove <name>", "delete one you don't use")] if spare else []),
            ("bonsai code -m <name>", "use another once; most commands take -m"),
            ("bonsai profile", "how much context it gets, and how fast it is")]):
        ui.say(line)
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
    from . import harness
    from .preflight import ensure_target, require_cloud, resolve_target
    from .sandbox import SandboxError
    harness.require()
    target = resolve_target(s, a.profile or "", a.model or "", default_profile=s.default_profile)
    require_cloud(s, target)
    directory = Path(a.dir).expanduser().resolve()
    if not directory.is_dir():
        ui.fail(f"no directory {ui.home_path(directory)}")
        return 2
    if not harness.check_sandbox(directory, s, a.unsafe_no_sandbox, kind="code"):
        return 1
    ensure_target(s, target)
    try:
        launch = harness.code_session(directory, s, target, variant=a.variant or "", unsafe=a.unsafe_no_sandbox,
                                      extra=a.extra_args)
    except (harness.HarnessError, SandboxError) as exc:
        target.close()
        ui.fail(str(exc))
        return 1
    ui.info(f"opening Pi with {target.profile.tag if target.profile else target.name} in {ui.home_path(directory)}")
    if not a.unsafe_no_sandbox:
        ui.hint("Pi acts without asking. Its sandbox lets it write only in this folder, and connect only to the model.")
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
    if getattr(a, "local_model_ok", False) and a.model in MODELS:
        os.environ["BONSAI_MODEL"] = a.local_model = a.model
        a.model = None


def cmd_task(a, s: Settings) -> int:
    from .plan import Plan
    from .task import TaskOptions, cancel_plan, list_plans, run_task
    from .taskview import TaskView, possible
    opts = TaskOptions(
        directory=Path(a.dir).expanduser(), goal=" ".join(a.goal).strip(), resume=a.resume or 0, fresh=a.fresh,
        profile=a.profile or "", model=a.model or "",
        variant=a.variant, max_iter=a.max_iter,
        max_minutes=a.max_minutes,
        commit=a.commit, view=TaskView if possible() and not (a.steps or a.verbose) else None, verbose=a.verbose,
        unsafe_no_sandbox=a.unsafe_no_sandbox, assume_yes=a.yes, dry_run=a.dry_run,
    )
    if a.cancel:
        if opts.goal or a.resume is not None or a.dry_run:
            ui.fail("`--cancel` puts this folder's plan away and starts nothing, so it goes alone")
            return 2
        return cancel_plan(Plan(opts.directory))
    if a.resume is not None and opts.goal:
        ui.fail("`--resume` goes on with a plan that is there, so it takes no goal")
        return 2
    if a.resume is None and not opts.goal:
        plain = vars(build_parser().parse_args(["task", "-d", a.dir]))
        # `bonsai task -y` is meant to run something; _local_model has moved a local -m
        if getattr(a, "local_model", "") or any(getattr(a, key) != value for key, value in plain.items()):
            ui.fail("these options are for a run, but there is no goal")
            ui.hint("go on with the plan here: add `--resume` · start a new one: "
                    '`bonsai task "what to build and how to check it"`')
            return 2
        return list_plans(Plan(opts.directory))
    if a.resume and a.dry_run:
        ui.fail("`--dry-run` changes nothing, so it can't switch to another plan")
        return 2
    if opts.goal.startswith("@") and Path(opts.goal[1:]).expanduser().is_file():
        opts.goal = Path(opts.goal[1:]).expanduser().read_text().strip()
    elif opts.goal.lower() in TASK_LOOKALIKES:
        # `bonsai task list` would otherwise start a plan whose whole goal is "list".
        ui.fail(f"`{opts.goal}` looks like a command, not a goal")
        ui.hint("go on with the plan here: `bonsai task --resume` · its progress: `bonsai status` · follow it: `bonsai watch` · "
                "list the plans here: `bonsai task` · cancel the plan here: `bonsai task --cancel`")
        ui.hint('start one: `bonsai task "what to build and how to check it"`')
        return 2
    return run_task(opts, s)


TASK_LOOKALIKES = {"list", "ls", "status", "resume", "continue", "watch", "clean", "stop", "start", "help",
                   "show", "log", "logs", "restart", "new", "next", "done", "abort", "cancel", "run", "plan"}


def cmd_watch(a, s: Settings) -> int:
    from .watch import watch, watch_target
    return watch(watch_target(a.dir), s, replay=a.lines, follow=not a.dir, steps=a.steps, verbose=a.verbose)


def cmd_steer(a, s: Settings) -> int:
    from . import steer
    from .watch import runner_of, watch_target
    project = watch_target(a.dir)
    run = runner_of(project)
    if run is None:
        ui.fail(f"no task or eval run is going on in {ui.home_path(project)}")
        ui.hint("what runs: `bonsai status` · a run in another folder: `-d <project>`")
        return 1
    project = Path(run["project"])
    message = " ".join(a.message).strip()
    if message == "-":
        message = sys.stdin.read().strip()
    if not message:
        ui.fail("nothing to send")
        ui.hint('say what the agent should know: `bonsai steer "use the existing helper in util.c"`')
        return 2
    if len(message) > steer.MAX_CHARS:
        ui.warn(f"long message: only the first {steer.MAX_CHARS} characters go to the agent")
    steer.send(project, message)
    ui.ok("sent; the agent gets it after its current tool call")
    ui.hint("follow it: `bonsai watch`")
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
    return bench.run(s, a.profiles, sizes, a.max_tokens, a.server_args or "")


def no_evals() -> int:
    ui.fail("this bonsai is installed without the evals; they run from a clone of the repository")
    ui.hint(f"`git clone {cfg.REPO_URL} && cd bonsai-mac`")
    ui.hint("`uv tool install --editable . --force`, then `bonsai eval`")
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
        ui.hint(f"see `{self.prog} --help`")
        raise SystemExit(2)

    def _check_value(self, action, value):
        """argparse's own message ("argument name: invalid choice: 'x' (choose from …") in plain words."""
        choices = list(map(str, action.choices or ()))
        if choices and str(value) not in choices:
            option = f"{action.option_strings[-1]} " if action.option_strings else f"{self.prog} "
            ui.fail((f"no command `{option}{value}`" if isinstance(action, argparse._SubParsersAction)
                     else f"`{option}{value}`: no such choice") + _closest(value, choices))
            gone = getattr(action, "gone", {}).get(value)       # what replaced a command of an earlier version
            ui.hint(gone or "one of: " + ", ".join(f"`{c}`" for c in choices))
            raise SystemExit(2)

    def print_help(self, file=None):
        for line in help_lines(self):
            ui.say(line)


def _closest(word: str, names) -> str:
    """"; did you mean `task`?" for "tsk" ('' if nothing is close)."""
    found = difflib.get_close_matches(str(word), list(names), 1, 0.7)
    return f"; did you mean `{found[0]}`?" if found else ""


# Options several commands share, described the same way everywhere
_MODELS = ", ".join(MODELS)
PROFILE_HELP = ("context size and speed: lite, fast, long, max or one of your own (default {default}, or "
                "\"{key}\" in config.json); `bonsai profile` compares them")
LOCAL_MODEL_HELP = f"{_MODELS} (default: your choice in `bonsai model`)"
MODEL_HELP = (f"{_MODELS}, or a cloud model such as qwen/qwen3.8-27b, see `bonsai cloud` "
              "(default: your choice in `bonsai model`)")
EFFORT_HELP = "how much the model thinks: low, medium or high (default high)"
UNSAFE_HELP = "run the agent without its sandbox: only in a VM or a throwaway account"


def build_parser() -> argparse.ArgumentParser:
    p = _Parser(prog="bonsai", add_help=False)
    p.add_argument("-h", "--help", action="store_true")
    p.add_argument("-V", "--version", action="store_true")
    sub = p.add_subparsers(dest="command", parser_class=_Parser)

    def add(name, func, help_text, **kw):
        sp = sub.add_parser(name, help=help_text, description=help_text, **kw)
        sp.set_defaults(func=func)
        return sp

    sp = add("setup", cmd_setup, "Install the model server, the model and the agent (Pi). It asks before it "
             "installs something and skips what is there, so you can run it again.")
    sp.add_argument("-y", "--yes", action="store_true", help="answer yes to every question")
    sp.add_argument("--model-dir", help="look for models in this folder and download them to it, from now on "
                    "(default ~/.local/share/bonsai/models)")
    sp.add_argument("--skip-model", action="store_true", help="don't download the model")
    one = sp.add_mutually_exclusive_group()
    one.add_argument("--model", choices=list(MODELS),
                     help=f"set up this model and use it from now on: {_MODELS}; `bonsai model` compares them")
    sp.add_argument("--download", choices=list(FILES), metavar="FILE", action="append",
                    help="also download this model file, for a profile or suite that names it, such as "
                         "bonsai-pq2; can be given several times")
    one.add_argument("--remove", choices=list(MODELS), metavar="MODEL",
                     help="instead, delete this model's files, after a question")

    sp = add("model", cmd_model, "Show the local models, or choose the one bonsai uses from now on. Each has "
             "its own profiles.")
    sp.add_argument("name", nargs="?", choices=list(MODELS), help=_MODELS)

    sp = add("doctor", cmd_doctor, "Look at what bonsai needs: this Mac, the programs, the model, the settings, the model "
             "server and the agent's sandbox. It changes nothing, and names the command that fixes a problem.")
    sp.add_argument("--sandbox", action="store_true",
                    help="instead, try every way out of the agent's sandbox that bonsai knows, one by one (one or two "
                         "minutes; worth it after a macOS update)")

    sp = add("uninstall", cmd_uninstall, "Remove what setup installed: the server, the settings and, if you agree, the models.")
    sp.add_argument("-y", "--yes", action="store_true", help="answer yes to every question")
    sp.add_argument("--keep-model", action="store_true", help="keep the downloaded models")

    sp = add("start", cmd_start, "Start the model server. `bonsai code` and `bonsai task` do it themselves. The model "
             "loads with the first request; name a profile to load it now.")
    sp.set_defaults(local_model_ok=True)
    sp.add_argument("profile", nargs="?", help="load this profile now (`bonsai profile` lists them)")
    sp.add_argument("--pin", dest="only", metavar="PROFILE",
                    help="serve only this profile, so that no other program can make the server switch")
    sp.add_argument("-m", "--model", choices=list(MODELS), help=LOCAL_MODEL_HELP)
    sp.add_argument("--restart", action="store_true", help="restart it if it is running")
    sp.add_argument("-y", "--yes", action="store_true", help="restart even if a task is using the server")

    sp = add("stop", cmd_stop, "Stop the model server and free its memory.")
    sp.add_argument("-y", "--yes", action="store_true", help="stop even if a task is using it")
    sp = add("cloud", cmd_cloud, "Set up the service that runs cloud models such as qwen/qwen3.8-27b: OpenRouter, or "
             "another one with OpenAI's API. Then name the model with -m.")
    sp.add_argument("model", nargs="?", help="show this model's window and price")
    sp.add_argument("--key", action="store_true", help="save your key: asks for it, or reads it from stdin. "
                    "OPENROUTER_API_KEY or BONSAI_CLOUD_KEY in the environment work too")
    sp.add_argument("--forget-key", action="store_true", help="delete the saved key")
    sp.add_argument("--url", help=f"the service's address (default {cfg.DEFAULT_CLOUD_URL})")
    sp = add("status", cmd_status, "Show what is running and how far it is, what the server has loaded, how much "
             "memory is left and how busy the Mac is.")
    sp.add_argument("--live", action="store_true", help="stay on the screen and keep up to date, until Ctrl-C")
    sp.add_argument("--tree", action="store_true", help="show the tree of the task instead of bonsai's own, as large "
                    "as it fits: it grows with every session and blossoms when the plan is done")
    sp = add("garden", cmd_garden, "Show your past tasks, each as the tree it grew, on a shelf per week or per day. More sessions "
             "make a larger tree, a finished plan makes it blossom, and a stump means that no task was done. bonsai "
             "only notes your tasks for this if you turn it on.")
    one = sp.add_mutually_exclusive_group()
    one.add_argument("--on", action="store_true", help="from now on, note every task that ends")
    one.add_argument("--off", action="store_true", help="note nothing any more; it offers to delete the notes")
    sp = add("profile", cmd_profile, "Show the model's profiles: how much context each has, how fast it is and "
             "how much memory it takes. Or make your own, one value at a time.")
    sp.set_defaults(local_model_ok=True)
    sp.add_argument("-m", "--model", choices=list(MODELS), help=LOCAL_MODEL_HELP)
    psub = sp.add_subparsers(dest="profile_cmd", parser_class=_Parser)

    def model_option(e) -> None:   # after the subcommand too; SUPPRESS keeps one given before it
        e.add_argument("-m", "--model", choices=list(MODELS), default=argparse.SUPPRESS, help=LOCAL_MODEL_HELP)
    e = psub.add_parser("add", help="make a new profile, starting from another one's values",
                        epilog=[
                            ("bonsai profile add fast36", "ask for each value, with lite's as the default"),
                            ("bonsai profile add big --from long", "start from long's values instead")])
    e.add_argument("name", help="its name: lower-case letters, digits and dashes")
    e.add_argument("--from", dest="base", metavar="PROFILE", help="start from this profile (default: lite)")
    model_option(e)
    e = psub.add_parser("edit", help="change a profile, a built-in one too")
    e.add_argument("profile", help="the profile (see `bonsai profile`)")
    model_option(e)
    e = psub.add_parser("remove", help="remove one of your own profiles")
    e.add_argument("profile", help="the profile (see `bonsai profile`)")
    model_option(e)
    e = psub.add_parser("reset", help="undo your changes to a built-in profile")
    e.add_argument("profile", help="the built-in profile")
    model_option(e)

    sp = add("code", cmd_code, "Work together with the agent, Pi, in a project.")
    sp.set_defaults(local_model_ok=True)
    sp.add_argument("dir", nargs="?", default=".", help="the project's folder (default: this one)")
    sp.add_argument("-p", "--profile", help=PROFILE_HELP.format(key="default_profile", default="lite"))
    sp.add_argument("-m", "--model", help=MODEL_HELP)
    sp.add_argument("--effort", dest="variant", metavar="LEVEL", help=EFFORT_HELP)
    sp.add_argument("--unsafe-no-sandbox", action="store_true", help=UNSAFE_HELP)
    sp.set_defaults(extra_args=[])
    sp.epilog = [("bonsai code", "in this folder"),
                 ("bonsai code ~/code/parson -p long", "in another one, with room for a longer conversation"),
                 ("bonsai code -- --continue", "options for Pi go after --: reopen the last conversation")]

    sp = add("task", cmd_task,
             "Let the agent do a big job alone. It makes a plan in .bonsai/, then does one small "
             "task after another, each in a new session with an empty context.",
             epilog=[
                 ('bonsai task "Add JSON pointer support to parson; make test must pass"',
                  "a new job: what to build and how to check it"),
                 ("bonsai task @goal.md", "a long goal, from a file"),
                 ("bonsai task", "list the plans in this folder"),
                 ("bonsai task --resume",
                  "go on with the current one, in the session that was cut off if there is one"),
                 ("bonsai task --resume 2", "switch to the second one and go on with it")])
    sp.set_defaults(local_model_ok=True)
    sp.add_argument("goal", nargs="*", help="what to build and how to check it; without it, list the plans in this folder")
    sp.add_argument("--resume", type=int, nargs="?", const=0, metavar="N",
                    help="go on with the plan in this folder, or switch to its plan N first")
    sp.add_argument("--cancel", action="store_true", help="put the plan in this folder away, without starting anything. "
                    "Your code stays, and --resume can bring the plan back")
    sp.add_argument("--fresh", action="store_true",
                    help="begin a new session, even if the last one was cut off and could go on")
    sp.add_argument("-p", "--profile", help=PROFILE_HELP.format(key="task_profile", default="fast"))
    sp.add_argument("-m", "--model", help=MODEL_HELP)
    sp.add_argument("-d", "--dir", default=".", help="the project's folder (default: this one)")
    sp.add_argument("--max-sessions", dest="max_iter", type=int, default=30, help="stop after N sessions (default 30)")
    sp.add_argument("--max-minutes", type=float, default=cfg.TASK_MAX_MINUTES,
                    help=f"stop after N minutes, even in the middle of a session (default {cfg.TASK_MAX_MINUTES:g}: 12 h)")
    sp.add_argument("--commit", action="store_true", help="commit to git after every session")
    sp.add_argument("--dry-run", action="store_true",
                    help="only check that a run could start, and show the plan so far, the limits and the next task")
    sp.add_argument("--effort", dest="variant", metavar="LEVEL", default="high", help=EFFORT_HELP)
    sp.add_argument("-v", dest="steps", action="store_true",
                    help="print every step instead of the live view, while the model writes it")
    sp.add_argument("-vv", "--verbose", action="store_true", help="print the steps in full, as `bonsai watch -vv` does")
    sp.add_argument("-y", "--yes", action="store_true",
                    help="don't ask: start even if another task is using the model server, the plan here isn't "
                         "finished, or the code changed since plan N was worked on")
    sp.add_argument("--unsafe-no-sandbox", action="store_true", help=UNSAFE_HELP)

    sp = add("watch", cmd_watch, "Follow the running task or eval run, from any folder. Ctrl-C only ends the watching.")
    sp.add_argument("-d", "--dir", help="watch this project, eval run or pass of a suite (default: what is "
                                        "running, and what comes after it; else this folder)")
    sp.add_argument("-n", "--lines", type=int,
                    help="print every step, but begin with the last N lines (default: everything since the task or suite started)")
    sp.add_argument("-v", dest="steps", action="store_true",
                    help="print every step instead of the live view, as `bonsai task -v` does")
    sp.add_argument("-vv", "--verbose", action="store_true", help="print the steps in full, as `bonsai task -vv` does")

    sp = add("steer", cmd_steer,
             "Tell the agent of the running task or eval run something without stopping it. It reads the "
             "message after its current tool call.",
             epilog=[
                 ('bonsai steer "the tests are in tests/, not test/"', "correct a mistake"),
                 ('bonsai steer "skip the docs; T7 only needs the code"', "change what it should do"),
                 ("bonsai steer - < note.txt", "a longer message, from a file")])
    sp.add_argument("message", nargs="*", help="what to tell it; - reads it from stdin")
    sp.add_argument("-d", "--dir", help="the project or eval run (default: the running one)")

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

    sp = add("bench", cmd_bench, "Measure each profile on this Mac: how long it takes to load, how fast it reads a prompt "
             "and writes, and how much memory it takes.")
    sp.set_defaults(local_model_ok=True)
    sp.add_argument("profiles", nargs="*", help="the profiles to measure (default: all)")
    sp.add_argument("-m", "--model", choices=list(MODELS), help=LOCAL_MODEL_HELP)
    sp.add_argument("--sizes", default="4000,24000", help="prompt lengths in tokens (default 4000,24000)")
    sp.add_argument("--max-tokens", type=int, default=64, help="tokens to write after each prompt (default 64)")
    sp.add_argument("--server-args", metavar="FLAGS",
                    help="measure each profile without and with these llama-server flags or switches, such as "
                         "\"LLAMA_ATTN_ROT_DISABLE=1\"; a single flag needs a `=`: --server-args=--mlock")
    sp.add_argument("-y", "--yes", action="store_true", help="run even if a task is using the model server")

    if evals():
        evals().add_commands(add)

    sp = add("completion", cmd_completion, "Print the script that completes commands and names with Tab.",
             epilog=[
                 ("bonsai setup", "let setup install it"),
                 ("bonsai completion zsh > ~/.bonsai.zsh", "or write it to a file yourself, then source that in ~/.zshrc")])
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


def _hang_up(signum, frame):
    """The terminal window was closed: nothing can be printed any more, and a write would fail."""
    void = os.open(os.devnull, os.O_WRONLY)
    os.dup2(void, 1)
    os.dup2(void, 2)
    raise KeyboardInterrupt


def install_signal_handlers() -> None:
    """Ctrl-C, `kill` and closing the terminal window stop bonsai cleanly (sessions aborted, locks
    released), even when started from a context that ignores SIGINT. `nohup` still works."""
    import signal
    try:
        signal.signal(signal.SIGINT, signal.default_int_handler)
        signal.signal(signal.SIGTERM, _interrupt)
        if signal.getsignal(signal.SIGHUP) is not signal.SIG_IGN:
            signal.signal(signal.SIGHUP, _hang_up)
    except ValueError:  # not in the main thread (e.g. embedded); keep the defaults
        pass


def _parser_of(parser: argparse.ArgumentParser, args) -> argparse.ArgumentParser:
    """The parser of the command `args` came from: `bonsai eval list`'s for that command."""
    sub = next((a for a in parser._actions if isinstance(a, argparse._SubParsersAction)), None)
    chosen = getattr(args, sub.dest, None) if sub else None
    return _parser_of(sub.choices[chosen], args) if chosen else parser


def _parse(argv: list[str]) -> argparse.Namespace | None:
    """The arguments; None after saying what is wrong with them."""
    parser = build_parser()
    options = {o for p in _all_parsers(parser) for o in p._option_string_actions if o.startswith("--")}
    for token in itertools.takewhile(lambda t: t != "--", argv):
        # argparse would read `-model x` as `-m odel`, and `-help` as `-h`
        if len(token) > 2 and "-" + token in options:
            ui.fail(f"unknown option `{token}`; did you mean `-{token}`?")
            return None
    args, extra = parser.parse_known_args(argv)
    if extra:
        command = _parser_of(parser, args)
        if extra[0].startswith("-"):
            ui.fail(f"unknown option `{extra[0]}`" + _closest(extra[0], command._option_string_actions))
        else:
            ui.fail(f"`{command.prog}` doesn't take `{' '.join(extra)}`")
        ui.hint(f"see `{command.prog} --help`")
        return None
    return args


def _all_parsers(parser: argparse.ArgumentParser):
    yield parser
    for a in parser._actions:
        if isinstance(a, argparse._SubParsersAction):
            for sub in a.choices.values():
                yield from _all_parsers(sub)


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv[:1] == ["__complete"]:          # what the shell's tab completion asks
        from .completion import complete
        return complete(argv[1:])
    if argv[:1] == ["help"] and argv[1:]:      # `bonsai help eval check` = `bonsai eval check --help`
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
        ui.fail(f"no command `{argv[0]}`" + _closest(argv[0], known))
        ui.hint("all of them: `bonsai --help`")
        return 2
    # `bonsai code -- --continue`: everything after -- goes to the agent untouched
    passthrough: list[str] = []
    if argv[0] == "code" and "--" in argv:
        i = argv.index("--")
        argv, passthrough = argv[:i], argv[i + 1:]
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
    args = _parse(argv)
    if args is None:
        return 2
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
            ui.hint(f"to run that code: `uv tool install --editable {ui.home_path(checkout)} --force`")
    install_signal_handlers()
    choice = getattr(args, "name", "") if args.func is cmd_model else args.model if args.func is cmd_setup else ""
    try:
        if choice:      # before config.json is read: this repairs a "model" that load refuses
            Settings().change(model=choice)
            if os.environ.pop("BONSAI_MODEL", choice) != choice:
                ui.warn("BONSAI_MODEL is set in this shell and wins over your choice in later commands")
        try:
            settings = Settings.load()
        except cfg.ConfigError as exc:
            # The agent's checkpoint needs none of them, and what ends or removes bonsai must work
            if args.func not in (cmd_checkpoint, cmd_version, cmd_completion, cmd_stop, cmd_uninstall, cmd_doctor):
                raise
            settings = Settings()
            if args.func in (cmd_stop, cmd_uninstall):
                ui.warn(f"{exc}; going on with the default settings")
        return int(args.func(args, settings) or 0)
    except cfg.ConfigError as exc:
        ui.fail(str(exc))
        if "has no profile" in str(exc):
            ui.hint("see them: `bonsai profile`")
        return 2
    except KeyboardInterrupt:
        ui.say("")
        return 130
    except BrokenPipeError:
        return 0
