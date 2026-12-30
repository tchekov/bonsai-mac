"""`bonsai task`: finish a big job one small task per fresh agent session.

Each iteration starts a new session of Pi (harness.py) with the worker prompt and names exactly
one task from .bonsai/state.json. The plan, journal and git diff carry everything between
sessions, so no session ever needs the whole history.

run_task checks and prepares, _loop runs the sessions. What ends a session, what follows from
it and who keeps which count is in rules.py.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import time
from contextlib import nullcontext
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Callable

from . import config as cfg
from . import cloud, cutoff, garden, gitsafe, harness, machine, preflight, proc, rules, runners
from . import sandbox, server, session, steer, summary, taskview, ui
from .brief import brief
from .config import Settings
from .models import Profile
from .plan import MAX_PCT, Plan, PlanError, Points, Task, ensure_dir, open_for_write, write_text_safe
from .rules import Progress


@dataclass
class TaskOptions:
    directory: Path
    goal: str = ""
    resume: int = 0         # switch to the plan with this number first (list_plans)
    profile: str = ""
    model: str = ""         # a cloud model instead of a local profile
    variant: str = "high"
    max_iter: int = 30
    max_minutes: float = cfg.TASK_MAX_MINUTES
    fresh: bool = False     # a new session, even if the last one was cut off and could go on (cutoff.py)
    resumed: bool = False   # go on as if the run had never stopped (evals/interrupted.py): its sessions
    time_used: float = 0.0  # so far (earlier) and these seconds count for the limits
    commit: bool = False
    verbose: bool = False
    view: Callable | None = None    # makes the live view that is shown instead of every step: taskview.TaskView,
                                    # or an eval run's (bonsai_evals/suiteview.py)
    unsafe_no_sandbox: bool = False
    local_ports: tuple[int, ...] = ()   # open in the agent's sandbox for its own servers (an eval problem's)
    assume_yes: bool = False        # start even if another local run uses the model server
    dry_run: bool = False           # check everything and say what would happen, but start nothing
    quiet_preflight: bool = False   # the caller (bonsai eval) already showed these checks
    label: str = ""                 # names the sessions (default: the project folder's name)
    stop_reason: str = ""           # set by the loop: why the run ended (bonsai eval records it)


RESUME_NOTE = {
    "context": "filled its context and was ended",
    "memory": "was ended because the Mac ran out of memory",
    "tool": "was ended because a command ran {limit} without finishing: {call}",
    "interrupted": "was cut off when the run was interrupted",
    "aside": "got stuck, so the task was set aside while other tasks were finished. This is its second "
             "and last try",
}

# What else the next session needs to know about that, a re-plan session too.
RESUME_ADVICE = {
    "context": "One output filled much of its context: {call}. Don't print all of that again; read only the part you "
               "need.",
    "tool": "That command probably never ends (an endless loop, or one waiting for input): find out why before you "
            "run it again, and give a command that could hang a timeout.",
}

# In the first session after `bonsai task --resume N`, and only if switch_plan found changes. One narrow
# sentence, because sessions in older runs got caught up in testing.
CODE_CHANGED = ("The code may have changed since this plan was last worked on: before you rely on a note or a "
                "finished task that {task} needs, check briefly that it still matches the code.")

MEMORY_PAUSE_SECS = 60     # the model server stays stopped this long before the next session


def _ended(resumed: str, call: str, limit: float) -> str:
    return RESUME_NOTE.get(resumed, RESUME_NOTE["context"]).format(call=call, limit=ui.duration(limit))


def _advice(resumed: str, call: str) -> str:
    """RESUME_ADVICE, after a space. "" if there is none, as for a context that no single output filled."""
    if resumed not in RESUME_ADVICE or resumed == "context" and not call:
        return ""
    return " " + RESUME_ADVICE[resumed].format(call=call)


def session_message(task: Task, resumed: str = "", call: str = "", limit: float = 0) -> str:
    """The prompt of a session. `resumed`: why the last session on this task was ended
    early, "context" (ContextGuard; `call` names a very long output that filled it), "memory"
    (MemoryGuard) or "tool" (a tool call ran past session.tool_limit: `call` names it, `limit` is the
    limit in seconds);
    "interrupted": it was cut off (cutoff.py), and its conversation doesn't go on; "aside": its second try
    (Plan.retry); "plan": T0 again, whose session ended without a reason of its own. The loop
    adds the brief (brief.py)."""
    if task.id == "T0":
        return ("Continue the plan in .bonsai/. This session's task: T0 — break the goal into small "
                "tasks, each one function, one test group or one fix, with its own verify command, "
                "and as many as the goal needs (one function with tests: 2-4). Plan only; do not edit "
                "source files. Write the tasks to state.json, whose goal is the one below, mark T0 done "
                "with `bonsai checkpoint --task T0 --status done`, then stop."
                + (" An earlier session on T0 ended before it was done: keep the tasks it wrote and add "
                   "what is missing, before you read much code. " + rules.PLAN_IN_PARTS
                   + (_advice(resumed, call) if resumed == "context" else "") if resumed else ""))
    return (f"Continue the plan in .bonsai/. This session's task: {task.id} — {task.title}. "
            f"What you need from the plan files is below. Do only {task.id}. Checkpoint with "
            "`bonsai checkpoint` as you go; mark it done only after its verify command passes, then stop."
            + (f" The previous session on {task.id} {_ended(resumed, call, limit)}"
               + ". Its file edits are kept: continue from the newest checkpoint, look at the current code "
               "with grep and small reads (or `git diff`), checkpoint after every step"
               + (", and split the task if it still does not fit." if resumed == "context" else ".")
               + _advice(resumed, call)
               if resumed else ""))


def replan_message(task: Task, why: str, ended: str = "") -> str:
    """The prompt of a re-plan session (rules.Progress says when, and `why`; `ended`: what ended the
    last session, if there is some advice about it).

    In the December runs a task that filled its context twice had always passed its verify command or
    found a bug, so this session decides which: done, or split, with nothing else to do.

    Known limitation: Bonsai 2.5 keeps checking instead. Of 2 re-plan sessions, one marked its
    task done after 50 minutes of checks, the other debugged until its context was full and
    changed nothing (check round for 0.6.0).

    A split that moves the fix for a failing verify to a later task leaves the task waiting for
    it: in json-patch 2026-12-18-0234 T4 kept `make test` and T4b got the broken tests it ran,
    and two sessions on T4 changed nothing. Hence the order rule; Plan.next_task also runs
    the task a checkpoint hands over to first."""
    tid = task.id
    return (f"Continue the plan in .bonsai/. This session re-plans {tid} — {task.title}. {tid} {why}; "
            "their file edits are kept. Do not edit source "
            "files in this session. What you need from the plan files is below. Look at "
            f"the code with `git diff --stat`, grep and small reads, and run {tid}'s verify command. If it "
            f"passes, add what is left of {tid} as new tasks right after it, then mark {tid} done with "
            f"`bonsai checkpoint --task {tid} --status done`. If it fails, split {tid}: keep {tid} for the "
            f"part that is nearly finished, with a checkpoint whose --next names the exact next step, and "
            f"add the rest as {tid}b, {tid}c … right after it, each with its own verify command, in an order "
            f"where each part's verify can pass without the parts after it ({tid} runs first). Then stop."
            + (f" The previous session on {tid} {ended}" if ended else ""))


def _memory_pause(settings: Settings, pauses: int) -> None:
    """After MemoryGuard ended a session: who holds memory, then stop the model server, wait
    MEMORY_PAUSE_SECS and let the next session start it again. Freeing the model's memory and
    starting over usually brings a stalled Mac back."""
    hogs = [(n, gb) for n, gb in machine.memory_hogs(6) if gb >= 0.3]
    ui.warn(f"the Mac is running out of memory (pause {pauses} of {rules.MEMORY_PAUSES_MAX}); "
            f"stopping the model server for {MEMORY_PAUSE_SECS} s")
    if hogs:
        ui.hint("largest programs now: " + ", ".join(f"{n} {gb:.1f} GB" for n, gb in hogs))
    if any(n in machine.VIDEO_PROGRAMS for n, _ in hogs):
        ui.hint("the moving wallpaper or screen saver decodes video: choose a still wallpaper, or keep a "
                "fullscreen app in front")
    server.stop(settings)
    time.sleep(MEMORY_PAUSE_SECS)
    mem = machine.memory()
    if mem is not None:
        ui.info(f"after the pause: {ui.gib(mem.wired)} wired, {ui.gib(mem.free)} free"
                + (f", pressure {mem.pressure}" if mem.pressure else ""))


def next_iteration_number(plan: Plan) -> int:
    nums = []
    for p in plan.logs.glob("iter-*.jsonl"):
        try:
            nums.append(int(p.stem.split("-")[1]))
        except (IndexError, ValueError):
            pass
    return max(nums, default=0) + 1


def preflight_notes(task: Task, plan: Plan, target: preflight.Target) -> list[str]:
    big = []
    room = harness.room(target.window)
    for name, tok in planned_reads(task, plan.project):
        pct = tok * 100 // max(1, room)
        if pct >= MAX_PCT:
            big.append(f"{name} (≈{ui.tokens(tok)} tokens, {pct}% of the window)")
    if not big:
        return []
    return [f"{task.id} lists {', '.join(big)} without line ranges; the agent should read only the parts it needs"]


_RANGE = re.compile(r"^(.+?):(\d+)(?:-(\d+))?$")


def planned_reads(task: Task, project: Path) -> list[tuple[str, int]]:
    """Each file in read_files that has no line range in read_ranges, with its size in
    tokens (≈ bytes / 3). A file with ranges is read in parts, so it is fine however big."""
    ranged = {m.group(1) for r in task.read_ranges if (m := _RANGE.match(r.strip()))}
    out = []
    for name in task.read_files:
        if name in ranged:
            continue
        p = Path(name) if os.path.isabs(name) else project / name
        try:
            out.append((name, p.stat().st_size // 3))
        except OSError:
            pass
    return out


def outcome_line(task_id: str, status: str, took: str, next_id: str | None, done: int, total: int) -> str:
    if status == "split":
        outcome = ui.leaf(f"{task_id} split")
    elif status == "done":
        outcome = ui.leaf(f"{ui.OK} {task_id} done")
    elif status == "blocked":
        outcome = ui.warn_text(f"{ui.WARN} {task_id} blocked")
    else:
        outcome = ui.bold(f"… {task_id} continues")
    following = f" · next {next_id}" if next_id and next_id != task_id else ""
    return f"  {outcome}  {took} {ui.muted(f'· {done} of {total} done{following}')}"


def task_header(task: Task, n: int) -> str:
    """`── #03  T2  title ────`, as wide as the terminal; the title gives way."""
    head = f"{ui.muted(f'#{n:02d}')}  {ui.style(task.id, 'leaf', 'bold')}  "
    room = ui.width() - ui.visible_len(head) - len("  ── " + " ────")
    return ui.rule(head + ui.shorten(task.title, max(20, room)))


def print_banner(plan: Plan, state: dict, target: preflight.Target, opts: TaskOptions) -> None:
    done, total = Plan.counts(state)
    ui.title(f"bonsai task  {ui.muted(ui.short_path(plan.project, ui.width() - 16))}")
    ui.kv([("goal", ui.shorten(ui.safe(state.get("goal", "")), 3 * (ui.width() - 13))),
           *target.banner_rows(),
           ("plan", f"{ui.progress_bar(done / total, 10)}  {done} of {total} tasks done" if total > 1
            else "made in the first session"),
           ("session", f"ends near {ui.tokens(harness.context_limit(target.window))} tokens of context; "
                       "the next one goes on from its checkpoint"),
           ("limit", f"{ui.time_limit(opts.max_minutes)}, or {opts.max_iter} sessions")])


def print_other_terminal() -> None:
    ui.say("")
    ui.hint("from another terminal: `bonsai watch` follows it, `bonsai steer \"…\"` tells the agent something")


def record_iteration(plan: Plan, record: dict) -> None:
    ensure_dir(plan.project, plan.logs)
    with open_for_write(plan.logs / "iterations.jsonl", plan.project, append=True) as fh:
        fh.write(json.dumps(record, ensure_ascii=False) + "\n")


def folder_identity(path: Path) -> tuple[int, int] | None:
    try:
        st = os.stat(path)
        return st.st_dev, st.st_ino
    except OSError:
        return None


def folder_moved(path: Path, identity: tuple[int, int] | None) -> bool:
    """True if `path` no longer is the folder we started in (moved, deleted or replaced)."""
    return identity is not None and folder_identity(path) != identity


def git_commit(project: Path, message: str) -> str:
    """Commit everything. Returns '' (nothing to do), 'ok', or an error message.

    Hooks don't run on these commits: the agent can write `.git/hooks` (see gitsafe)."""
    def git(*args):
        return gitsafe.run(project, *args)
    try:
        if git("rev-parse", "--git-dir").returncode != 0:
            return "not a git repository"
        if not git("status", "--porcelain").stdout.strip():
            return ""
        git("add", "-A")
        res = git("commit", "-q", "-m", message)
        if res.returncode != 0:
            return (res.stderr.strip().splitlines() or ["git commit failed"])[-1]
        return "ok"
    except (OSError, subprocess.SubprocessError) as exc:
        return str(exc)


def _git_trust_file() -> Path:
    return cfg.state_dir() / "git-trust.json"


def trusted_git_config(project: Path) -> dict | None:
    """The program-running git settings this project had when bonsai last accepted them,
    kept outside the project (the agent can't edit it). None the first time."""
    try:
        data = json.loads(_git_trust_file().read_text())
        known = data.get(str(project))
        return known if isinstance(known, dict) else None
    except (OSError, ValueError, AttributeError):
        return None


def trust_git_config(project: Path, config: dict) -> None:
    path = _git_trust_file()
    try:
        data = json.loads(path.read_text())
        data = data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        data = {}
    data[str(project)] = config
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")


def check_git_config(project: Path) -> dict | None:
    """The project's program-running git settings, if it is fine to run git with them; None to stop.

    The first run in a project accepts what is there (the user's own setup). Later runs ask
    about anything new: it may have been planted by an earlier session (one that was
    stopped for exactly this reason, then resumed)."""
    current = gitsafe.snapshot(project)
    known = trusted_git_config(project)
    new = gitsafe.new_risky(known or {}, current) if known is not None else []
    if new:
        ui.warn("git settings that make git run programs appeared in this project since bonsai last ran here:")
        for key in new:
            ui.hint(f"{key} = {ui.shorten(current[key].encode('unicode_escape').decode(), 80)}")
        ui.hint("an agent session may have written them; bonsai runs git here outside the sandbox")
        if not ui.confirm("Trust them and continue?", default=False):
            ui.hint("remove them with `git config --unset <key>` (or edit .git/config), then resume")
            return None
    if known != current:
        trust_git_config(project, current)
    return current


def new_git_programs(project: Path) -> list[str]:
    """The settings that check_git_config would ask about."""
    known = trusted_git_config(project)
    return gitsafe.new_risky(known, gitsafe.snapshot(project)) if known is not None else []


def run_task(opts: TaskOptions, settings: Settings) -> int:
    plan = Plan(opts.directory)
    project = opts.label or plan.project.name

    # 1. Plan bookkeeping (cheap checks first, before touching the server).
    if not opts.goal and not opts.resume and not plan.exists():
        return _no_plan(plan)

    owner = plan.lock_owner() if plan.dir.exists() else None
    if owner and owner != os.getpid():
        ui.fail(f"a task runner is already working here (pid {owner})")
        ui.hint("follow it: `bonsai watch`")
        return 1
    if opts.goal and plan.exists() and not opts.dry_run and not leave_plan(plan, opts.assume_yes):
        return 1

    harness.require()
    target = preflight.resolve_target(settings, opts.profile, opts.model, announce=not opts.quiet_preflight)
    preflight.require_cloud(settings, target)
    profile = target.profile

    if not runners.local_model_free(target, exclusive=False, assume_yes=opts.assume_yes or opts.dry_run):
        return 1
    check_dir = plan.project if plan.project.exists() else Path.cwd()
    if not harness.check_sandbox(check_dir, settings, opts.unsafe_no_sandbox, quiet=opts.quiet_preflight):
        return 1
    if opts.dry_run:
        return _dry_run(opts, settings, plan, target)
    if check_git_config(plan.project) is None:
        return 1
    if not opts.quiet_preflight:     # bonsai eval shows them itself
        preflight.memory_notes(profile)

    if opts.resume:
        try:
            if not switch_plan(plan, opts.resume, opts.assume_yes):
                return 1
        except PlanError as exc:
            ui.fail(str(exc))
            return 1
    if not opts.goal and not opts.resumed:
        try:
            plan.check_links()
            if _can_ask(opts):
                ask_blocked(plan)
            state = plan.load()
        except PlanError as exc:
            ui.fail(str(exc))
            return 1
        Plan.reopen(state)
        if Plan.overall_status(state) == "blocked" and not Plan.to_retry(state):    # no session would run
            opts.stop_reason = f"only blocked tasks are left: {Plan.why_blocked(state)}"
            _final(plan, time.monotonic(), 0, 2, opts.stop_reason)
            return 2

    # 2. Server and model.
    try:
        preflight.ensure_target(settings, target)
        return _run_plan(opts, settings, plan, project, target)
    finally:
        target.close()


def list_plans(plan: Plan) -> int:
    """`bonsai task`: the folder's plans, with the numbers for switch_plan."""
    try:
        plans = plan.every()
    except PlanError as exc:
        ui.fail(str(exc))
        return 1
    if not plans:
        return _no_plan(plan)
    rows = []
    for number, p in enumerate(plans, 1):
        state = p.load()
        done, total = Plan.counts(state)
        rows.append([ui.leaf("●") if p.dir == plan.dir else " ", ui.accent(str(number)), _goal(state),
                     f"{done} of {total}", f"{datetime.fromtimestamp(p.last_worked_on()):%d %b %H:%M}"])
    ui.title(f"Plans in {ui.home_path(plan.project)}")
    ui.table(["", "", "goal", "done", "last worked on"], rows, align="lrlrl", shrink=(2,), keep_start=20)
    ui.say("")
    current = next((p for p in plans if p.dir == plan.dir), None)
    if current and Plan.overall_status(current.load()) != "done":
        ui.hint("go on with ●: `bonsai task --resume` · cancel it: `bonsai task --cancel`")
    if len(plans) > 1 or not current:
        ui.hint(f"go on with {'another' if current else 'one of them'}: `bonsai task --resume <number>`")
    ui.hint('start a new one: `bonsai task "what to build and how to check it"`')
    ui.say("")
    return 0


def cancel_plan(plan: Plan) -> int:
    """`bonsai task --cancel`: the folder's plan goes to the archive. Nothing is deleted, and the code stays."""
    if not plan.exists():
        return _no_plan(plan)
    try:
        state = plan.load()
    except PlanError:           # it can go all the same, but no other command lists it then
        state = {}
    try:
        plan.acquire_lock()
        try:
            kept = plan.archive()
        finally:
            plan.release_lock()
    except PlanError as exc:
        ui.fail(str(exc))
        if plan.lock_owner():
            ui.hint("end the run first, with Ctrl-C in its terminal")
        return 1
    ui.ok(f"cancelled: {_goal(state) or 'a plan that bonsai could not read'}")
    ui.info("your code stays as it is")
    if state and Plan.overall_status(state) != "done":
        number = [p.dir for p in plan.every()].index(kept) + 1
        ui.hint(f"bring the plan back and go on with it: `bonsai task --resume {number}`")
    else:
        ui.hint(f"the plan is kept in {ui.home_path(kept)}")
    return 0


def _no_plan(plan: Plan) -> int:
    try:
        older = plan.every()
    except PlanError:
        older = []
    ui.fail("no plan is current in this directory" if older else "no plan in this directory")
    if older:
        ui.hint("list the older ones: `bonsai task`")
    ui.hint('start one: `bonsai task "what to build and how to check it"`')
    return 1


def _goal(state: dict) -> str:
    return ui.safe(" ".join(str(state.get("goal") or "").split()))


def _confirm(question: str, assume_yes: bool) -> bool:
    if ui.confirm(question, default=False, assume_yes=assume_yes):
        return True
    ui.info("not started" + ("" if sys.stdin.isatty() else " (`-y` starts it without asking)"))
    return False


def switch_plan(plan: Plan, number: int, assume_yes: bool) -> bool:
    """Make plan `number` the current one. Only the plan is switched, the code stays as it is: so it
    asks first if the code may have changed."""
    plans = plan.every()
    if not 1 <= number <= len(plans):
        ui.fail(f"there is no plan {number} in this directory")
        ui.hint("`bonsai task` lists them")
        return False
    old = plans[number - 1]
    if old.dir == plan.dir:
        return True
    state = old.load()
    if Plan.overall_status(state) == "done":
        ui.fail(f"plan {number} is complete: {_goal(state)}")
        return False
    changes = old.changes_since()
    if changes is None or any(changes):
        commits, files = changes or (0, 0)
        found = [f"{commits} commit{'s' if commits != 1 else ''}"] if commits else []
        found += [f"{files} uncommitted file{'s' if files != 1 else ''}"] if files else []
        ui.warn(f"the code may have changed since plan {number} was last worked on: "
                + (", ".join(found) or "without git, bonsai can't tell"))
        ui.hint("its notes may be out of date, and what it lists as done may not work any more. The agent is told "
                "to check what its next task needs")
        if not _confirm(f"Go on with plan {number} anyway?", assume_yes):
            return False
    plan.bring_back(old)
    if changes is None or any(changes):
        plan.code_changed(True)
    ui.ok(f"switched to plan {number}: {_goal(state)}")
    return True


def leave_plan(plan: Plan, assume_yes: bool) -> bool:
    """Before a new goal: may the current plan go to the archive? Only asks if it is unfinished."""
    try:
        state = plan.load()
    except PlanError as exc:
        ui.warn(str(exc))
    else:
        if Plan.overall_status(state) == "done":
            return True
        done, total = Plan.counts(state)
        ui.warn(f"the plan in this folder isn't finished, {done} of {total} tasks are done: {_goal(state)}")
        ui.hint("Work on a new plan changes the code under it. When you go back to it, its notes may be out of "
                "date, and what it lists as done may not work any more.")
        ui.hint("`bonsai task --resume` goes on with it")
    return _confirm("Start a new plan anyway?", assume_yes)


def _can_ask(opts: TaskOptions) -> bool:
    return sys.stdin.isatty() and not (opts.assume_yes or opts.quiet_preflight)


def ask_blocked(plan: Plan) -> None:
    """A task that the agent marked blocked usually needs something only the user knows."""
    for task in Plan.tasks(plan.load()):
        if not task.waits_for_answer:
            continue
        ui.warn(f"{task.id} is blocked: {ui.safe(task.title)}")
        ui.hint(f"the agent says: {ui.safe(task.question) or 'nothing about why'}")
        text = ui.safe(ui.ask("What should the agent know?", "(empty: leave it blocked)"))
        if text:
            plan.answer(task.id, text)
            ui.ok(f"{task.id} goes on with your answer")


def _dry_run(opts: TaskOptions, settings: Settings, plan: Plan, target: preflight.Target) -> int:
    """The rest of run_task without starting or writing anything: the checks that are left, the
    plan as the run would find it, and what it would do first. 1 if the run would stop."""
    try:
        plan.check_links()
        state = {"goal": opts.goal} if opts.goal else plan.load()
        old = plan.load() if opts.goal and plan.exists() else None
        if target.cloud is not None:
            cloud.Gateway(settings, target.cloud).program()
        elif not server.is_up(settings):
            server.require_swap(settings)
    except (PlanError, cloud.CloudError, server.ServerError) as exc:
        ui.fail(str(exc))
        return 1
    if target.profile is not None and (why := server.unavailable(settings, target.profile)):
        ui.fail(why)
        return 1
    for key in new_git_programs(plan.project):
        ui.warn(f"a run would first ask if you trust a new git setting that runs a program: {ui.safe(key)}")
    preflight.memory_notes(target.profile)
    if target.profile is not None and target.profile.experimental:
        preflight.warn_experimental(target.profile)
    print_banner(plan, state, target, opts)
    following = "" if opts.goal else _what_next(plan, state, _can_ask(opts), target, opts.fresh)
    ui.say("")
    if old:
        done, total = Plan.counts(old)
        ui.info(f"the plan that is here now, with {done} of {total} tasks done, would be archived"
                + ("" if Plan.overall_status(old) == "done" else "; a run would ask first"))
    if target.profile is not None:
        ui.info(_server_note(settings, target.profile))
    if following:
        ui.info(following)
    ui.say("")
    ui.hint("this was a dry run: nothing was started, and nothing in the project was changed")
    ui.say("")
    return 0


def _what_next(plan: Plan, state: dict, can_ask: bool, target: preflight.Target, fresh: bool) -> str:
    """The tasks as they are, and what a run would do with them (_loop and _next decide the same way)."""
    taskview.TaskView(plan, started=0, minutes=0, ends_at=0).print_tasks()
    waiting = [f"{t.id} ({ui.safe(t.question)})" if t.question else t.id for t in Plan.tasks(state) if t.waits_for_answer]
    if waiting and can_ask:
        return f"a run would first ask you what the agent should know about {', '.join(waiting)}"
    reopened = Plan.reopen(state)
    again = Plan.to_retry(state) if Plan.overall_status(state) == "blocked" else None
    task = again or Plan.next_task(state)
    if task is None:
        return ("the plan is complete, so a run would do nothing" if Plan.overall_status(state) == "done" else
                f"only blocked tasks are left, so a run would stop at once: {ui.safe(Plan.why_blocked(state))}")
    last = None if fresh else cutoff.last_session(plan)
    if cutoff.goes_on(plan, state, task, last, target.model, harness.context_limit(target.window)):
        return f"a run would reopen the session on {task.id} that was cut off, {ui.safe(task.title)}"
    return (f"the first session would work on {task.id}, {ui.safe(task.title)}"
            + (", its second try" if again else ", which gets a fresh start" if task.id in reopened else ""))


def _server_note(settings: Settings, profile: Profile) -> str:
    if not server.is_up(settings):
        return f"the model server is stopped; a run would start it and load {profile.tag}"
    if any(r.get("model") == profile.model_id for r in server.running_models(settings)):
        return f"the model server is running, with {profile.tag} loaded"
    return f"the model server is running; a run would load {profile.tag}"


def _run_plan(opts: TaskOptions, settings: Settings, plan: Plan, project: str, target: preflight.Target) -> int:
    # 3. Plan creation / lock.
    try:
        plan.check_links()
        plan.ensure_gitignore()
        plan.acquire_lock()
        if opts.goal:
            if plan.exists():
                plan.archive()
                ui.info("the plan that was here is kept: `bonsai task` lists it")
            plan.create(opts.goal)
    except PlanError as exc:
        plan.release_lock()
        ui.fail(str(exc))
        return 1
    used = opts.time_used if opts.resumed else 0
    limits = {"ends_at": harness.context_limit(target.window), "tool_limit": session.tool_limit(settings),
              "model": target.model}
    runners.register(plan.project, local=target.profile is not None,
                     profile=target.profile.tag if target.profile else "",
                     minutes=opts.max_minutes, used=used, **limits)
    steer.clear(plan.project)       # messages for a run that is over are stale

    caffeinate, code = proc.keep_awake(), 130       # 130: Ctrl-C, also where it raises
    try:
        state = plan.normalize()
        if ui.Screen.active is None:        # else an eval suite's view shows it all the time
            print_banner(plan, state, target, opts)
            print_other_terminal()
        started = time.monotonic() - used
        with opts.view(plan, started=started, minutes=opts.max_minutes,
                       **limits) if opts.view else nullcontext() as view:
            code = _loop(opts, settings, plan, project, target, started, view)
            return code
    except PlanError as exc:
        ui.fail(str(exc))
        ui.hint("bonsai stopped without running git or writing there; inspect .bonsai/ before resuming")
        return 1
    finally:
        if settings.garden and not opts.label:      # an eval run is in `bonsai eval garden` anyway
            garden.note(plan, target.model, interrupted=code == 130)
        try:
            delete_old_sessions(plan)
        except (OSError, ValueError, KeyboardInterrupt):
            pass
        plan.release_lock()
        runners.unregister()
        proc.allow_sleep(caffeinate)


def _next(opts: TaskOptions, plan: Plan, progress: Progress, started: float,
          max_sessions: int) -> tuple[dict, Task | None, int, str]:
    """(the plan's state, the next session's task, 0, ""), or without a task: the exit code and why
    the run ends."""
    state = plan.normalize()
    if state["status"] == "blocked" and (again := Plan.to_retry(state)):
        ui.info(f"{again.id} was set aside; other tasks are done since, so it gets a second try")
        plan.retry(again.id)
        progress.retry(again.id)
        progress.resume = (again.id, "aside", "")
        state = plan.normalize()
    if state["status"] == "done":
        return state, None, 0, "plan complete"
    if state["status"] == "blocked":
        return state, None, 2, f"only blocked tasks are left: {Plan.why_blocked(state)}"
    if progress.sessions >= max_sessions:
        return state, None, 2, f"reached --max-sessions {max_sessions}"
    if time.monotonic() - started >= opts.max_minutes * 60:
        return state, None, 2, f"reached --max-minutes {opts.max_minutes:g}"
    task = Plan.next_task(state)
    return state, task, 1, "" if task else "no pending task, but the plan is not done"


def _message(task: Task, progress: Progress, settings: Settings) -> str:
    """What the session is asked to do, without the brief."""
    limit = session.tool_limit(settings)
    tid, resumed, call = progress.resume
    if tid != task.id:
        resumed = call = ""
    due, why = progress.replan
    if due == task.id:
        ui.info(f"{task.id} {why}: this session only re-plans it (done if its check passes, else split)")
        advice = _advice(resumed, call)
        return replan_message(task, why, _ended(resumed, call, limit) + "." + advice if advice else "")
    return session_message(task, resumed=resumed, call=call, limit=limit)


def _checked(before: Points, after: Points) -> dict:
    """For the record: how far the goal check is. `closed`: what this session got done; writing the
    list counts as one."""
    closed = (after.total - len(after.open)) - (before.total - len(before.open))
    return {"points": after.total, "open": len(after.open), "closed": max(closed, int(after.total > 0 == before.total))}


def _long_output(full: rules.ContextGuard) -> str:
    """'bash `cat …` (36,000 characters)' for the call that filled the context, or ""."""
    if not full.filled_by:
        return ""
    part, size = full.filled_by
    return f"{session.running_text(part, 200)} ({size:,} characters)"


def _loop(opts: TaskOptions, settings: Settings, plan: Plan, project: str, target: preflight.Target,
          started: float, view: taskview.TaskView | None) -> int:
    """Sessions until the plan is done or a rule (rules.py) stops the run."""
    identity = folder_identity(plan.project)
    progress = Progress()
    # The agent can edit the project's .git/config. Remember how it was before it ran, and
    # check again after every session (see gitsafe).
    git_baseline = gitsafe.snapshot(plan.project)   # accepted by check_git_config in run_task
    lost = cutoff.lost_record(plan.logs)
    if lost:
        record_iteration(plan, lost)
    cut_off = cutoff.last_session(plan)
    if opts.resumed:
        for r in summary.read_records(plan.logs):
            progress.add(r)
    elif plan.reopen_stuck():
        ui.info("tasks that were set aside get a fresh start")
    if cut_off:
        progress.resume = (str(cut_off.get("task") or ""), "interrupted", "")
        if opts.fresh:
            cut_off = None
    max_sessions = opts.max_iter + progress.cut_off

    while True:
        if folder_moved(plan.project, identity):
            return _moved(plan, view)
        state, task, exit_code, reason = _next(opts, plan, progress, started, max_sessions)
        if task is None:
            break

        n = next_iteration_number(plan)
        replan = progress.replan[1] if progress.replan[0] == task.id else ""
        runners.note(replan=replan)
        if view:
            view.session(task, replan=replan)
        else:
            ui.say("")
            ui.say(task_header(task, n))
        for note in preflight_notes(task, plan, target):
            ui.warn(note)
        if target.profile is not None and not server.is_up(settings):
            ui.warn("the model server stopped; starting it again")
            preflight.ensure_server(settings, target.profile)
        elif target.cloud is not None:
            preflight.ensure_target(settings, target)       # its gateway, should it have ended

        limit = harness.context_limit(target.window)
        reopened = cut_off if cutoff.goes_on(plan, state, task, cut_off, target.model, limit) else {}
        cut_off = None
        replanning = progress.replan[0] == task.id or bool(reopened.get("replan"))
        log_path = plan.logs / f"iter-{n:02d}.jsonl"
        changed = " " + CODE_CHANGED.format(task=task.id) if state.get("code_changed") else ""
        if reopened:
            message = cutoff.NOTE + cutoff.PLAN_NOW
            ui.info(f"{task.id} goes on in the session that was cut off. The model first reads its conversation "
                    f"again, up to {ui.tokens(reopened['context'])} tokens")
        else:
            message = _message(task, progress, settings) + changed
        message += "\n\n" + brief(plan, state, task)
        try:
            launch = harness.task_session(plan.project, settings, target, variant=opts.variant,
                                    title=f"{project} #{n:02d} {task.id}: {task.title}"[:100],
                                    message=message, n=n, reopen=str(reopened.get("session_id") or ""),
                                    unsafe=opts.unsafe_no_sandbox,
                                    local_ports=opts.local_ports)
        except (harness.HarnessError, sandbox.SandboxError) as exc:
            ui.fail(str(exc))
            exit_code, reason = 1, "Pi could not start"
            break
        if reopened:
            cutoff.log_note(log_path, plan.project)
        before, points = plan.fingerprint(), plan.points()
        full = rules.ContextGuard(limit)
        nudge = rules.ContextNudge(full.limit, plan, task.id)
        memory = rules.MemoryGuard() if target.profile is not None else None
        result = session.run_session(
            launch, log_path, context_limit=target.context, ends_at=full.limit,
            verbose=opts.verbose, label=f"{task.id} · {ui.shorten(task.title, 40)}",
            should_end=rules.first_of(rules.OneTaskGuard(plan, task.id), full), nudge=nudge, memory_guard=memory,
            deadline=started + opts.max_minutes * 60, tool_limit=session.tool_limit(settings),
            log_root=plan.project, status_every=session.status_interval(settings),
            memory_log=plan.logs / f"memory-{n:02d}.jsonl", view=view)

        if folder_moved(plan.project, identity):
            return _moved(plan, view)
        planted = gitsafe.new_risky(git_baseline, gitsafe.snapshot(plan.project))
        if planted:
            ui.fail(f"this session changed git settings that make git run programs, or moved .git: "
                    f"{', '.join(planted)}")
            ui.hint("bonsai runs git outside the sandbox, so it stops here without running git again;")
            ui.hint("check .git/config (and files it includes) before you run git in this folder yourself")
            exit_code, reason = 1, "the agent changed the project's git configuration"
            break
        try:
            state = plan.normalize()
        except PlanError as exc:
            ui.fail(str(exc))
            exit_code, reason = 1, "the agent left an invalid state.json"
            break
        after = next((t for t in Plan.tasks(state) if t.id == task.id), None)
        status = after.status if after else "split"
        following = Plan.next_task(state)
        record = {
            "n": n, "task": task.id, "title": task.title, "model": target.model,
            "profile": target.profile.name if target.profile else None, "harness": harness.NAME,
            "started": time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime(time.time() - result.seconds)),
            "seconds": round(result.seconds, 1), "rc": result.rc, "failed": result.failed,
            "interrupted": result.interrupted, "ended_early": result.ended_early, "timed_out": result.timed_out,
            "context_full": full.fired, "memory_full": bool(memory and memory.fired),
            "hung_tool": result.hung_tool, "filled_by": _long_output(full),
            "changed": plan.fingerprint() != before,
            "goal_check": _checked(points, plan.points()) if task.is_goal_check else None,
            "replan": replanning, "reopened": bool(reopened), "fresh": opts.fresh, "retry": task.retried, "nudged": bool(nudge.note),
            "task_status": status, "plan_status": state.get("status"),
            "next": following.id if following else None, **result.stats.as_dict(),
        }
        record_iteration(plan, record)
        stuck = progress.add(record)
        if not (result.failed or result.interrupted):       # else the next session is the first to work
            plan.code_changed(False)
        if view:
            view.ended()

        if result.timed_out:
            exit_code, reason = 2, f"reached --max-minutes {opts.max_minutes:g} during {task.id}"
            break
        if result.interrupted:
            if view:
                view.close()
            if ui.Screen.active is not None:        # the suite's view: it says how to go on
                return 130
            ui.warn(f"interrupted after {ui.duration(result.seconds)}; the task stays where it was")
            ui.hint("go on in the same session: `bonsai task --resume` · with a new one: `bonsai task --resume --fresh`")
            return 130

        took = summary.session_summary(result.seconds, result.stats.compactions, full.fired, ended=datetime.now())
        if result.failed:
            why = str((result.stats.errors or result.stderr_tail or [f"exit {result.rc}"])[-1])
            session.report(f"{task.id} failed: {ui.shorten(ui.safe(ui.strip_ansi(why)), 100)}  {ui.muted(took)}",
                           result, target.context, log_path, opts.verbose)
            if target.profile is not None and preflight.SERVER_GONE in why:
                preflight.explain_server_failure()
            ui.hint(f"log: {ui.home_path(log_path)}")
            if harness.delete_session(plan.project, result.stats.session_id):
                ui.hint("the failed session is gone from Pi's list; the log above keeps it")
            if progress.failed >= rules.FAILED_IN_A_ROW:
                exit_code, reason = 1, "two failed sessions in a row"
                break
            continue

        committed = git_commit(plan.project, f"bonsai: #{n:02d} {task.id} {task.title}"[:72]) if opts.commit else ""
        commit = "committed" if committed == "ok" else f"--commit: {committed}" if committed else ""
        session.report(outcome_line(task.id, status, took, following.id if following else None, *Plan.counts(state)),
                       result, target.context, log_path, opts.verbose, lines=[commit] if commit else [])
        if commit:
            (ui.hint if committed == "ok" else ui.warn)(commit)
        if status == "blocked":
            plan.set_aside(task.id, str(after.progress.get("result") or ""))
        if record["memory_full"]:
            if progress.memory_pauses > rules.MEMORY_PAUSES_MAX:
                exit_code, reason = 2, (f"the Mac ran out of memory {progress.memory_pauses} times: close other apps "
                                        "(and a moving wallpaper), or use a profile that wires less")
                break
            _memory_pause(settings, progress.memory_pauses)
        elif not record["changed"]:
            ui.warn("this session changed nothing in the plan or the files")
        if stuck:
            plan.set_aside(task.id, stuck)
            ui.warn(f"{task.id} {stuck}; it is set aside")
            row = plan.stuck_in_a_row()
            if len(row) >= rules.STUCK_IN_A_ROW:
                exit_code, reason = 2, (f"{', '.join(row)} got stuck in a row. Blocked now: "
                                        f"{Plan.why_blocked(plan.load())}")
                break

    opts.stop_reason = reason
    if view:
        view.close()
    if ui.Screen.active is None:        # else the run's report has it
        _final(plan, started, progress.sessions, exit_code, reason, target.context)
    return exit_code


def _moved(plan: Plan, view: taskview.TaskView | None) -> int:
    if view:
        view.close()
    ui.fail(f"{ui.home_path(plan.project)} was moved, replaced or deleted while the task ran")
    ui.hint("go on from the folder's new location: `bonsai task --resume`")
    return 1


def delete_old_sessions(plan: Plan) -> None:
    """Delete Pi's copies of this project's task sessions but the newest, or the one that can go
    on (cutoff.py): bonsai's own logs have everything. One that can't be deleted stays for the next
    run's turn. Pi's settings folders of projects that no longer exist go too."""
    harness.prune_config_roots()
    records = summary.read_records(plan.logs)
    kept = [r for r in records if r.get("session_id") and not r.get("session_deleted")]
    newest = (cutoff.last_session(plan) or (kept or [{}])[-1]).get("session_id")
    deleted = {sid for sid in dict.fromkeys(r["session_id"] for r in kept)
               if sid != newest and harness.delete_session(plan.project, sid)}
    if deleted:
        for r in records:
            if r.get("session_id") in deleted:
                r["session_deleted"] = True
        write_text_safe(plan.logs / "iterations.jsonl", plan.project,
                        "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in records))


def _final(plan: Plan, started: float, iterations: int, code: int, reason: str, window: int = 0) -> None:
    """The end of a run: the sessions table and trends, then the reason and a summary of the run."""
    try:
        state = plan.load()
    except PlanError:
        state = {}
    done, total = Plan.counts(state)
    records = summary.read_records(plan.logs)
    this_run = records[-iterations:] if iterations else []
    summary.print_run_report(this_run, window)
    ui.say("")
    color = "leaf" if code == 0 else ("warn" if code == 2 else "error")
    ended = {0: f"{ui.OK} {reason}", 2: f"{ui.WARN} stopped"}.get(code, f"{ui.FAIL} failed")
    ui.say(ui.rule(ui.style(ended, color, "bold")))
    rows = [("why", reason)] if code else []
    rows.append(("plan", f"{done} of {total} tasks done"))
    totals = summary.run_summary(this_run, window, time.monotonic() - started)
    rows += totals or [("this run", f"no sessions · {ui.duration(time.monotonic() - started)}")]
    if len(records) > iterations:
        seconds = sum(float(r.get("seconds") or 0) for r in records)
        rows.append(("all runs", f"{len(records)} sessions, {ui.duration(seconds)} of agent time"))
    rows.append(("logs", ui.home_path(plan.logs)))
    ui.kv(rows)
    if code != 0:
        ui.say("")
        waits = any(t.waits_for_answer for t in Plan.tasks(state))
        ui.hint("answer the agent: `bonsai task --resume` in a terminal, without `-y`, asks you" if waits and
                Plan.overall_status(state) == "blocked" else "go on with it: `bonsai task --resume`")
    ui.say("")
