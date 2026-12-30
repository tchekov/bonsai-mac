"""`bonsai watch`: follow the running task from any terminal, from bonsai's own logs and, with
`-v`, from the answer that the model is still writing (livetext.py).

What it follows: a `bonsai task` loop, or a single-session eval run (its log is in the run
folder, next to repo/). In a terminal it shows the live view of `bonsai task` (LiveView), with
`-v` and in scripts every step, for an eval suite from its first problem on. With nothing running,
it shows what the last run did.
"""
from __future__ import annotations

import importlib.util
import json
import re
import time
from datetime import datetime
from pathlib import Path

from . import events, livetext, machine, runners, taskview, ui
from .config import Settings
from .plan import Plan, PlanError, Task
from .session import MEMORY_SAMPLE_SECS
from .summary import read_records


def log_dirs(project: Path) -> list[Path]:
    """Where a project's session logs can be: its .bonsai/logs, or for an eval run (project =
    the run's repo/, or the run folder itself) the run folder's logs/."""
    out = [project / ".bonsai" / "logs"]
    if (project.parent / "run.json").exists():
        out.append(project.parent / "logs")
    if (project / "run.json").exists():
        out += [project / "repo" / ".bonsai" / "logs", project / "logs"]
    return out


def session_number(log: Path) -> int:
    m = re.search(r"iter-(\d+)", log.stem)
    return int(m.group(1)) if m else 0


def session_logs(project: Path) -> list[Path]:
    """The logs of all sessions of the plan or eval run, oldest first (an older plan's are archived with it)."""
    folders = [list(d.glob("iter-*.jsonl")) for d in log_dirs(project)]
    newest = max(filter(None, folders), key=lambda logs: max(p.stat().st_mtime for p in logs), default=[])
    return sorted(newest, key=session_number)


def runner_of(project: Path) -> dict | None:
    """The live bonsai run working in `project` (a task loop or a single-session eval run)."""
    want = {project.resolve(), (project / "repo").resolve()}
    for r in runners.running_tasks():
        if Path(r["project"]).resolve() in want:
            return r
    pid = Plan(project).lock_owner()
    return {"project": str(project), "pid": pid, "kind": "task"} if pid else None


def watch_target(directory: str | None) -> Path:
    """--dir if given; else this directory if a run is going on here; else the newest run going on
    anywhere on this Mac (task loops and single-session eval runs); else this directory."""
    if directory:
        return Path(directory).expanduser().resolve()
    here = Path.cwd().resolve()
    if runner_of(here):
        return here
    live = runners.running_tasks()
    newest = max(live, key=lambda r: str(r.get("started", "")), default=None)
    return Path(newest["project"]) if newest else here


def _iteration(path: Path, project: Path, running: bool) -> tuple[int, str, str]:
    """(session number, task id, title) for this log, from iterations.jsonl."""
    m = re.search(r"iter-(\d+)", path.stem)
    n = int(m.group(1)) if m else 0
    rec = next((r for r in read_records(path.parent) if r.get("n") == n), {})
    task, title = str(rec.get("task") or ""), str(rec.get("title") or "")
    if not task and running:
        try:
            nxt = Plan.next_task(Plan(project).load())
            task, title = (nxt.id, nxt.title) if nxt else ("", "")
        except PlanError:
            pass
    return n, task, title


def _single_log(path: Path) -> bool:
    return path.parent.name == "logs" and path.parent.parent.joinpath("run.json").exists()


def session_label(path: Path, project: Path, running: bool) -> str:
    """'session 3 · T2 Parse the pointer' for iter-03.jsonl (or 'single session' in an eval run)."""
    n, task, title = _iteration(path, project, running)
    if task == "single" or (not task and _single_log(path)):
        return "single session" + (f" {n}" if n > 1 else "")
    return f"session {n}" + (f" {ui.DOT} {task}" if task else "") + (f" {title}" if title else "")


def _header(path: Path, project: Path, running: bool) -> None:
    label = session_label(path, project, running)
    ui.say("")
    ui.say(ui.rule(ui.bold(ui.clip(label, ui.width() - 10))))


NEXT_RUN_WAIT = 15 * 60    # an eval suite's next run starts after the checks and report of the last


def history(logs: list[Path], project: Path, root: str, running: bool, verbose: bool,
            last: int | None) -> tuple[events.View, events.Stats, int]:
    """Print the sessions so far: all of them, or from the event on with which the normal view has
    `last` lines, so that --verbose starts at the same place. Returns what the newest session goes on with."""
    parts, now, left = [], None, last
    for log in reversed(logs):
        view = events.View(root, verbose)
        shown, stats, pos = events.render_log(log, view, growing=running)
        now = now or (view, stats, pos)
        start = 0
        if left is not None:
            normal = [len(lines) for lines in events.render_log(log, events.View(root), growing=running)[0]]
            start = len(shown)
            while start and left > 0:
                start -= 1
                left -= normal[start]
        if not running and not any(shown):
            shown = [[f"    {ui.muted('(nothing was logged in this session)')}"]]
        parts.append((log, shown[start:]))
        if start:
            break
    if start or len(parts) < len(logs):
        ui.say("")
        ui.say(f"    {ui.muted('… earlier lines left out')}")
    for log, shown in reversed(parts):
        _header(log, project, running)
        for lines in shown:
            for line in lines:
                ui.say(line)
    return now


def _monotonic(epoch: float) -> float:
    """A time another process wrote down, on this process's clock (taskview counts on it)."""
    return time.monotonic() - max(0.0, time.time() - epoch)


class LiveView(taskview.TaskView):
    """The live view of `bonsai task`, for a run of another process: poll() reads what is new in its
    logs and in what it noted about itself (runners.py)."""
    COMMAND = "bonsai watch"
    HINT = "every step: `bonsai watch -v` · steer it: `bonsai steer \"…\"` · Ctrl-C only ends the watching"

    def __init__(self, project: Path, run: dict):
        """`run`: the entry of runner_of(); one of an older bonsai has no limits."""
        try:
            started = _monotonic(datetime.fromisoformat(str(run.get("started"))).timestamp())
        except ValueError:
            started = time.monotonic()
        super().__init__(Plan(Path(run["project"])), started=started - float(run.get("used") or 0),
                         minutes=float(run.get("minutes") or 0), ends_at=int(run.get("ends_at") or 0),
                         tool_limit=float(run.get("tool_limit") or 0), model=str(run.get("model") or ""),
                         single=_problem(Path(run["project"])) if run.get("kind") == "single" else "")
        self.project, self.local = project, run.get("local", True)
        self._log, self._pos, self._figures, self._calls = None, 0, events.Stats(), {}
        self._sampled, self._last = 0.0, time.monotonic()

    def poll(self, run: dict) -> None:
        newest = (session_logs(self.project) or [None])[-1]
        if newest != self._log:
            self._log, self._pos = newest, 0
        new, self._pos = events.new_events(newest, self._pos) if newest else ([], 0)
        for ev in new:
            self._add(ev, str(run.get("replan") or ""))
        if not self._current:           # the last session's record comes a moment after the end of its log
            self._records = read_records(self.plan.logs)
        if self.local and time.monotonic() - self._sampled >= MEMORY_SAMPLE_SECS:
            self._memory, self._sampled = machine.memory(), time.monotonic()
        now = run.get("now")
        now = (str(now[0]), _monotonic(now[1]), int(now[2])) if now else ("at work", self._last, 0)
        self.update(self._figures, now, min(self._calls.values(), key=lambda c: c[0], default=None),
                    self._memory, int(run.get("swap_before") or 0))

    def _add(self, ev: dict, replan: str) -> None:
        kind, part, at = ev.get("type"), ev.get("part") or {}, ev.get("timestamp")
        self._last = _monotonic(at / 1000) if isinstance(at, (int, float)) else time.monotonic()
        if kind == "session_meta":
            self._figures, self._calls = events.Stats(), {}
            self._look()
            tid, _, title = str(ev.get("label") or "").partition(f" {ui.DOT} ")
            self.session(self._tasks[0] if self.single else next(
                (t for t in self._tasks if t.id == tid), Task(tid, title, "", {})), replan)
            self._since = self._last
        self._figures.add(ev)
        if kind == "session_end":
            self.ended()
        elif kind == "tool_start":
            self._calls[part.get("callID")] = (self._last, part)
        elif kind != "status":          # its figures are on the screen all the time
            self._calls.pop(part.get("callID"), None)
            self.step(ev)


def _problem(project: Path) -> str:
    """The problem of a single-session eval run, from the run folder around its repo/."""
    try:
        return ui.safe(json.loads((project.parent / "run.json").read_text())["problem"])
    except (OSError, ValueError, KeyError, TypeError):
        return "eval"


def watch(directory: Path, settings: Settings, replay: int | None = None, follow: bool = False,
          steps: bool = False, verbose: bool = False, suite=None) -> int:
    """`steps`: print every step instead of the live view; without a terminal for one, that's always so.
    `verbose`: the steps in full, with every thought line, the whole tool command, its output and diffs.
    `replay`: only this many lines of what happened so far (default: all sessions of the task).
    `follow`: when the run ends, wait for the next one (e.g. in an eval suite) and watch that.
    With `steps`, a run of an eval suite comes after the steps of the suite's earlier problems; `suite`
    (bonsai_evals.replay.Replay) knows which ones were printed."""
    steps = steps or verbose or replay is not None or not taskview.possible()
    project = Path(directory).resolve()
    evals = _evals()
    if evals and (whole := evals.of_folder(project)):
        return _watch_pass(whole, evals, settings, replay, steps, verbose)
    logs, run = session_logs(project), runner_of(project)
    rdir = project if (project / "run.json").exists() else project.parent
    if steps and run and evals and replay is None:
        new = evals.of_run(run)
        if suite and suite.only and suite != new:       # another suite began: `--dir` named this one
            return 0
        suite = suite if suite == new else new
        if suite:
            suite.catch_up(verbose, but=rdir)
    if not logs and run and follow:         # a benchmark, or the model is still loading
        nxt = wait_for_next_run(suite, verbose)
        return watch(nxt, settings, replay, True, steps, verbose, suite) if nxt else 0
    if not logs and (steps or not run or run.get("kind") != "task"):     # the view can wait for the first session
        ui.fail(f"no bonsai sessions in {ui.home_path(project)}")
        ui.hint("start a task here: `bonsai task \"…\"`")
        ui.hint("or watch another folder: `bonsai watch --dir <project>`")
        return 1
    root = str(project if not (project / "run.json").exists() else project / "repo")
    if not run:
        return show_last(project, logs, root, replay, steps, verbose)
    if not steps:
        view = LiveView(project, run)
        view.poll(run)
        try:
            with view:
                while run and view:
                    view.poll(run)
                    time.sleep(0.5)
                    run = runner_of(project)
        except KeyboardInterrupt:
            ui.say("")
            ui.hint("the run goes on; `bonsai watch` follows it again")
            return 0
        if run:         # the view stopped by a mistake of its own
            return watch(project, settings, follow=follow, steps=True, suite=suite)
        return _ended(project, settings, follow)

    if suite:
        suite.heading(evals.read_info(rdir), "Ctrl-C to stop")
    else:
        ui.say(ui.rule(ui.style("watching", "leaf", "bold") + " " + ui.muted(ui.short_path(project, ui.width() - 40)),
                       ui.muted("Ctrl-C to stop")))
    current = logs[-1]
    view, stats, pos = history(logs, project, root, True, verbose, replay)
    writing = livetext.Reader(current)

    def show(lines: list[str]) -> None:
        """Print `lines`, above what the model is writing now."""
        if sp.live:
            sp.above = view.live()
        if lines:
            ui.say("\n".join(lines))

    def pump(path: Path, pos: int, st: events.Stats) -> int:
        """Render complete new lines from `path` into the terminal, updating `st`."""
        new, pos = events.new_events(path, pos)
        for ev in new:
            st.add(ev)
            show(view.lines(ev))
        return pos

    sp = ui.Spinner(stats.label or current.stem).begin()
    if stats.started_ms:
        sp.set_elapsed(max(0.0, time.time() - stats.started_ms / 1000))
    try:
        while True:
            time.sleep(0.5)
            newest = (session_logs(project) or [current])[-1]
            if newest != current:
                pos = pump(current, pos, stats)   # the session summary is the last line of the old log
                show(view.unfinished())
                current, pos, stats = newest, 0, events.Stats()
                view, writing = events.View(root, verbose), livetext.Reader(current)
                _header(current, project, True)
            run = runner_of(project)
            pos = pump(current, pos, stats)
            if run and sp.live:         # in a script, whole events are enough
                for piece in writing.new(run["pid"], pos):
                    view.stream(piece)
                show(view.settled())
            if run is None:
                sp.stop()
                show(view.unfinished())
                return _ended(project, settings, follow, replay=replay, steps=True, verbose=verbose, suite=suite)
            if stats.started_ms:
                sp.set_elapsed(max(0.0, time.time() - stats.started_ms / 1000))
            sp.update(text=stats.label or current.stem, detail=events.live_detail(stats))
    except KeyboardInterrupt:
        sp.stop()
        ui.say("")
        return 0


def _evals():
    """bonsai_evals.replay, or None where only bonsai itself is installed."""
    if importlib.util.find_spec("bonsai_evals") is None:
        return None
    from bonsai_evals import replay
    return replay


def _watch_pass(suite, evals, settings: Settings, replay: int | None, steps: bool, verbose: bool) -> int:
    """`--dir` names a suite's pass: follow it if it is going on, else show what it did."""
    suite.only = True
    for run in runners.running_tasks():
        if evals.of_run(run) == suite:
            return watch(Path(run["project"]), settings, replay, True, steps, verbose, suite if replay is None else None)
    if steps:
        suite.catch_up(verbose)
    else:
        suite.show_lines(settings)
        ui.hint("every step: the same command with `-v`")
    ui.say("")
    return 0


def _ended(project: Path, settings: Settings, follow: bool, suite=None, **how) -> int:
    """The run is over: say so, and with `follow` go on with the next one. Of a suite's run, the result
    follows as soon as it was checked."""
    if not suite:
        ui.say("")
        ui.info(f"the run in {ui.short_path(project, ui.width() - 30)} ended")
    nxt = wait_for_next_run(suite, how.get("verbose", False)) if follow else None
    return watch(nxt, settings, follow=True, suite=suite, **how) if nxt else 0


def wait_for_next_run(suite=None, verbose: bool = False) -> Path | None:
    """The project of the next bonsai run to start (within NEXT_RUN_WAIT), else None. It counts once
    it has a session: a run may load the model first, and a benchmark never has one. Meanwhile, what
    ends in `suite` is printed."""
    sp = ui.Spinner("waiting for the next run (an eval suite goes on with its next line)").begin()
    end = time.monotonic() + NEXT_RUN_WAIT
    try:
        while time.monotonic() < end:
            if suite:
                suite.catch_up(verbose)
            live = runners.running_tasks()
            ready = [r for r in live if session_logs(Path(r["project"]))]
            if ready:
                sp.stop()
                return Path(max(ready, key=lambda r: str(r.get("started", "")))["project"])
            if live:
                end = time.monotonic() + NEXT_RUN_WAIT
            time.sleep(1)
    except KeyboardInterrupt:
        pass
    sp.stop()
    return None


def show_last(project: Path, logs: list[Path], root: str, replay: int | None, steps: bool, verbose: bool) -> int:
    """Nothing runs: say so, and show the last run: its tasks, or its `steps`."""
    ui.say(ui.rule(ui.style("last run", "leaf", "bold") + " " + ui.muted(ui.short_path(project, ui.width() - 30))))
    ui.hint("no bonsai task is running here or anywhere else on this Mac; this is what the last one did")
    plan = Plan(Path(root))
    if steps or not plan.exists():      # a single session has no tasks
        history(logs, project, root, False, verbose, replay)
    else:
        taskview.TaskView(plan, started=0, minutes=0, ends_at=0).print_tasks()
    try:
        ended = datetime.fromtimestamp(logs[-1].stat().st_mtime)
        ago = ui.duration((datetime.now() - ended).total_seconds())
        ui.say("")
        sessions = f"{len(logs)} session" + ("" if len(logs) == 1 else "s")
        ui.say(f"  {ui.muted('ended')} {ui.clock(ended)} {ui.muted(f'({ago} ago) · {sessions}')}")
    except OSError:
        pass
    if not steps and plan.exists():
        ui.hint("every step: `bonsai watch -v`")
    if Plan(project).exists():
        ui.hint("the plan and its progress: `bonsai status` · go on with it: `bonsai task --resume`")
    ui.say("")
    return 0
