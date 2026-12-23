"""`bonsai watch`: follow the running task from any terminal, from bonsai's own logs.

What it follows: a `bonsai task` loop, or a single-session eval run (its log is in the run
folder, next to repo/). With nothing running, it shows what the last run did.
"""
from __future__ import annotations

import json
import re
import time
from datetime import datetime
from pathlib import Path

from . import events, runners, ui
from .config import Settings
from .plan import Plan, PlanError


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
    task = title = ""
    try:
        for line in (path.parent / "iterations.jsonl").read_text().splitlines():
            rec = json.loads(line)
            if rec.get("n") == n:
                task, title = str(rec.get("task") or ""), str(rec.get("title") or "")
    except (OSError, ValueError):
        pass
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


def watch(directory: Path, settings: Settings, replay: int | None = None, follow: bool = False,
          verbose: bool = False) -> int:
    """`replay`: this many lines of what happened so far (default: all sessions of the task).
    `follow`: when the run ends, wait for the next one (e.g. in an eval suite) and watch that.
    `verbose`: every thought line, the whole tool command, its output and diffs."""
    project = Path(directory).resolve()
    logs = session_logs(project)
    if not logs:
        ui.fail(f"no bonsai sessions in {ui.home_path(project)}")
        ui.hint("start a task here with: bonsai task \"…\"")
        ui.hint("or watch another folder: bonsai watch --dir <project>")
        return 1
    root = str(project if not (project / "run.json").exists() else project / "repo")
    running = runner_of(project) is not None
    if not running:
        return show_last(project, logs, root, replay, verbose)

    ui.say(ui.rule(ui.style("watching", "leaf", "bold") + " " + ui.muted(ui.short_path(project, ui.width() - 40)),
                   ui.muted("Ctrl-C to stop")))
    current = logs[-1]
    view, stats, pos = history(logs, project, root, True, verbose, replay)

    def pump(path: Path, pos: int, st: events.Stats) -> int:
        """Render complete new lines from `path` into the terminal, updating `st`."""
        try:
            if path.stat().st_size <= pos:
                return pos
            with open(path, "rb") as fh:
                fh.seek(pos)
                chunk = fh.read()
        except OSError:
            return pos
        # Only consume complete lines.
        cut = chunk.rfind(b"\n") + 1
        for line in chunk[:cut].decode("utf-8", errors="replace").splitlines():
            ev = events.parse(line)
            if ev:
                st.add(ev)
                out = view.lines(ev)
            else:
                out = view.raw(line)
            for text in out:
                ui.say(text)
        return pos + cut

    sp = ui.Spinner(stats.label or current.stem).begin()
    if stats.started_ms:
        sp.set_elapsed(max(0.0, time.time() - stats.started_ms / 1000))
    try:
        while True:
            time.sleep(0.5)
            newest = (session_logs(project) or [current])[-1]
            if newest != current:
                pos = pump(current, pos, stats)   # the session summary is the last line of the old log
                current, pos, stats = newest, 0, events.Stats()
                view = events.View(root, verbose)
                _header(current, project, True)
            pos = pump(current, pos, stats)
            if runner_of(project) is None:
                sp.stop()
                ui.say("")
                ui.info(f"the run in {ui.short_path(project, ui.width() - 30)} ended")
                if not follow:
                    return 0
                nxt = wait_for_next_run(project)
                if nxt is None:
                    return 0
                return watch(nxt, settings, replay=replay, follow=True, verbose=verbose)
            if stats.started_ms:
                sp.set_elapsed(max(0.0, time.time() - stats.started_ms / 1000))
            sp.update(text=stats.label or current.stem, detail=events.live_detail(stats))
    except KeyboardInterrupt:
        sp.stop()
        ui.say("")
        return 0


def wait_for_next_run(previous: Path) -> Path | None:
    """The project of the next bonsai run to start (within NEXT_RUN_WAIT), else None."""
    sp = ui.Spinner("waiting for the next run (an eval suite goes on with its next line)").begin()
    end = time.monotonic() + NEXT_RUN_WAIT
    try:
        while time.monotonic() < end:
            live = runners.running_tasks()
            if live:
                sp.stop()
                return Path(max(live, key=lambda r: str(r.get("started", "")))["project"])
            time.sleep(1)
    except KeyboardInterrupt:
        pass
    sp.stop()
    return None


def show_last(project: Path, logs: list[Path], root: str, replay: int | None, verbose: bool = False) -> int:
    """Nothing runs: say so, and show the last run."""
    ui.say(ui.rule(ui.style("last run", "leaf", "bold") + " " + ui.muted(ui.short_path(project, ui.width() - 30))))
    ui.hint("no bonsai task is running here or anywhere else on this Mac; this is what the last one did")
    history(logs, project, root, False, verbose, replay)
    try:
        ended = datetime.fromtimestamp(logs[-1].stat().st_mtime)
        ago = ui.duration((datetime.now() - ended).total_seconds())
        ui.say("")
        sessions = f"{len(logs)} session" + ("" if len(logs) == 1 else "s")
        ui.say(f"  {ui.muted('ended')} {ui.clock(ended)} {ui.muted(f'({ago} ago) · {sessions}')}")
    except OSError:
        pass
    if Plan(project).exists():
        ui.hint("the plan and its progress:  bonsai status        resume it:  bonsai task")
    ui.say("")
    return 0
