"""The live view of `bonsai task` in a terminal: how far the plan is, what went wrong, how full the
context is and what the agent does right now, on a screen that changes in place.

The task loop (task.py) and run_session (session.py) tell it what happens; a thread draws it ten times
a second. It has a screen of its own (ui.Screen), so it survives a resized window, and close() puts
the finished list into the terminal, above the table and the summary. What bonsai prints meanwhile
arrives in message(): it shows among the last steps, and warnings and errors are printed again at the end.

Nothing here reaches the agent or the logs. With `-v` and in scripts there is no view, and every step is
printed. `bonsai watch` shows the same view of a run in another process (watch.py), and `bonsai eval run`
shows it under the lines of its suite (bonsai_evals/suiteview.py), where there is no room for the tree.

View is the screen, Content is what a run shows on it, and TaskView is both.
"""
from __future__ import annotations

import itertools
import os
import threading
import time
from datetime import datetime
from typing import Sequence

from . import events, summary, tasktree, ui
from .plan import Plan, PlanError, Task
from .rules import NUDGE_SHARE
from .session import memory_trouble, running_text

STEPS = 3                 # of the agent's last steps
SLOW_TOOL_SECS = 60       # from here on a running command is marked, and its limit shown
EVERY_SECS = 0.1          # as often as the spinner turns
WHOLE_EVERY = 50          # times it is drawn: 5 seconds
PLAN_SECS = 1.0           # how often state.json is looked at
BAR = 10
PAD = "    "
TASK_ROWS = 8             # at least so many are left for the tasks when their tree stands above them


def possible() -> bool:
    """A terminal that can show it."""
    return ui.TTY and os.environ.get("TERM") != "dumb"


def _fit(line: str) -> str:
    """One row of the screen: its last column stays free, since some terminals wrap there."""
    return ui.clip(line, ui.width() - 1)


def _fold(over: int, rows: int) -> int:
    """How many of `rows` have to share one row to save `over` rows; 0 or at least two."""
    return min(rows, over + 1) if over > 0 and rows > 1 else 0


class View(ui.Screen):
    """A screen that is drawn ten times a second until close(), which leaves in the terminal what
    print_end() prints and the warnings and errors so far."""

    def __init__(self) -> None:
        super().__init__()
        self.shown = False
        self.shows: Content | None = None       # what gets the lines that are printed meanwhile
        self._kept: list[tuple[datetime, str]] = []     # warnings and errors, for the end
        self._end = threading.Event()
        self._thread = threading.Thread(target=self._run, daemon=True)

    def __bool__(self) -> bool:
        """False once it has given the terminal back: then everything is printed again."""
        return self.shown

    def __enter__(self):
        self.opening()
        ui.Screen.active, self.shown = self, True
        self.enter()
        self._thread.start()
        return self

    def __exit__(self, *exc) -> None:
        self.close()

    def opening(self) -> None:
        """Before it is drawn for the first time."""

    def lines(self) -> list[str]:
        """The whole screen."""
        raise NotImplementedError

    def print_end(self) -> None:
        raise NotImplementedError

    def _run(self) -> None:
        try:
            for n in itertools.count():
                if self._end.wait(EVERY_SECS):
                    return
                with self.lock:
                    if self.shown and not self.waiting:     # now and then every row, in case something else wrote there
                        self.draw(self.lines(), whole=n % WHOLE_EVERY == 0)
        except (OSError, ValueError):
            pass            # the terminal is gone; bonsai ends the run cleanly (cli.main)
        except Exception as exc:        # a mistake in here must not cost the run, or leave a frozen screen
            self._kept.append((datetime.now(), f"  {ui.warn_text(ui.WARN)} the live view stopped ({exc!r}); "
                                               f"{ui.marked('`bonsai watch -v` follows the run')}"))
            self.close()

    def close(self) -> None:
        """Give the terminal back and print how far it got, and the warnings so far."""
        with self.lock:
            if not self.shown:
                return
            self.shown, ui.Screen.active = False, None
        self._end.set()
        try:
            if threading.current_thread() is not self._thread:
                self._thread.join(timeout=1)
        finally:        # also when a second Ctrl-C comes just now
            self.leave()
        self.print_end()
        if self._kept:
            ui.heading("Messages")
            for when, line in self._kept:
                ui.say(f"{line}  {ui.muted(ui.clock(when))}")

    def message(self, line: str, kind: str) -> None:
        if not line.strip():
            return
        with self.lock:
            if self.shows.add_message(line, kind):
                self._kept.append((datetime.now(), self.kept_line(line, kind)))

    def last_said(self) -> list[str]:
        with self.lock:
            return self.shows._steps[-8:]

    def kept_line(self, line: str, kind: str) -> str:
        """`line` as it is printed again at the end."""
        return line


class Content:
    """What a run shows: its tasks, how full the context is, the last steps and what goes on right now.
    The task loop and run_session tell it."""

    def __init__(self, plan: Plan | None, *, started: float, minutes: float, ends_at: int, tool_limit: float = 0,
                 model: str = "", single: str = "", lock: threading.RLock | None = None):
        """`started`: the run's start (time.monotonic); `ends_at`: the context that ends a session.
        `model`: Target.model, for the tree. `single`: the problem of an eval run that is one session: it has no
        plan, and one row."""
        self.plan, self.started, self.minutes = plan, started, minutes
        self.ends_at, self.tool_limit, self.model, self.single = ends_at, tool_limit, model, single
        self.lock = lock or threading.RLock()
        self.shown = False
        self.stopping = ""                  # what to say while Ctrl-C ends the session
        self.idle = "getting the next session ready"    # what goes on between two sessions
        self._state: dict = {}
        self._tasks: list[Task] = []
        self._records: list[dict] = []
        self._plan_seen: tuple = ()         # (when, state.json's mtime) at the last look
        self._current, self._note, self._since = "", "", 0.0
        self._steps: list[str] = []
        self._problem = False               # there was one just now: a hint after it belongs to it
        self._stats, self._now, self._call = events.Stats(), ("reading", 0.0, 0), None
        self._memory, self._swap = None, 0
        self._frames = itertools.cycle(ui.Spinner.FRAMES)

    # -- what the loop and the session tell
    def add_message(self, line: str, kind: str) -> bool:
        """What bonsai would have printed goes under the last steps. True: it is worth keeping for the end."""
        self._steps.append(PAD + line.strip())
        self._problem = self._problem or kind == "problem"
        return kind == "problem" or (kind == "note" and self._problem)

    def begin_single(self) -> None:
        """The only session of a `single` run begins."""
        self._look()
        self.session(self._tasks[0])

    def session(self, task: Task, replan: str = "") -> None:
        """A session on `task` begins. `replan`: why it only re-plans the task."""
        records = summary.read_records(self.plan.logs)
        before = [r for r in records if r.get("task") == task.id]
        ended = summary.early_endings(before[-1:])
        n = f"session {len(before) + 1}"
        with self.lock:
            self._records, self._current, self._since = records, task.id, time.monotonic()
            self._note = (f"{n} only re-plans it: it {replan}" if replan else
                          f"{n}, its second try" if task.retried else
                          f"{n}; the last one {ended[0][1]}" if ended else n if before else "")
            self._steps, self._problem = [], False
            self._stats, self._now, self._call = events.Stats(), ("reading", self._since, 0), None
            self._look()

    def ended(self) -> None:
        """The session is over, and its record written."""
        with self.lock:
            self._records, self._current = summary.read_records(self.plan.logs), ""
            self._problem = False
            self._look()

    def step(self, ev: dict) -> None:
        """An event of the session: its first line goes under the last steps."""
        rows = events.render(ev, str(self.plan.project))
        if rows:
            with self.lock:
                self._steps.append(rows[0] + (ui.muted(" …") if len(rows) > 1 and "…" not in rows[0][-6:] else ""))

    def update(self, stats: events.Stats, now: tuple, call: tuple | None, memory, swap_before: int) -> None:
        """The session's figures. `now`: what the model does (PiAdapter.now); `call`: since when a tool
        call runs, and its tool_start part."""
        self._stats, self._now, self._call = stats, now, call
        self._memory, self._swap = memory, swap_before

    # -- what it shows
    def _look(self) -> None:
        """Read the plan again if it changed. The agent writes it, so it can be broken for a moment."""
        if self.single or self.plan is None:
            self._plan_seen = (time.monotonic(), None)
            self._tasks = [Task(self.single, "single session", "in_progress", {})] if self.single else []
            return
        try:
            changed = self.plan.state_path.stat().st_mtime_ns
            if not self._plan_seen or changed != self._plan_seen[1]:
                self._state = self.plan.load()
                self._tasks = Plan.tasks(self._state)
        except (OSError, PlanError):
            changed = None
        self._plan_seen = (time.monotonic(), changed)

    def look_again(self) -> None:
        if not self._plan_seen or time.monotonic() - self._plan_seen[0] >= PLAN_SECS:
            self._look()

    def tasks_done(self) -> list[str]:
        """["3 of 7 tasks done"], or nothing before there is a plan."""
        done = sum(t.status == "done" for t in self._tasks)
        return [f"{done} of {len(self._tasks)} tasks done"] if len(self._tasks) > 1 else []

    def time_text(self) -> str:
        """"52m10s of 12 h": how long the run has worked, and its limit."""
        ran = ui.duration(time.monotonic() - self.started)
        return ran + (f" of {ui.limit_text(self.minutes)}" if self.minutes else "")

    def _task_lines(self, room: int = 0) -> list[str]:
        """A row per task, and under it what went wrong. In `room` rows (0: as many as it takes) the
        oldest finished tasks share a row, and so do the last ones to come."""
        spent: dict = {}
        for r in self._records:
            spent[r.get("task")] = spent.get(r.get("task"), 0) + float(r.get("seconds") or 0)
        if self._current:
            spent[self._current] = spent.get(self._current, 0) + time.monotonic() - self._since
        tasks = [(t, self._task_note(t)) for t in self._tasks]
        done = [t for t in tasks if self._mark(t[0]) == "done"]
        later = [t for t in tasks if self._mark(t[0]) == "later"]
        over = len(tasks) + sum(bool(note) for _, note in tasks) - room if room else 0
        fold_done = _fold(over, len(done))
        fold_later = _fold(over - max(0, fold_done - 1), len(later) - 1)      # the next one stays
        folded = {t.id for t, _ in done[:fold_done]} | {t.id for t, _ in later[len(later) - fold_later:]}
        rows = [(t.id, t.title, spent.get(t.id, 0), self._mark(t), note) for t, note in tasks if t.id not in folded]
        id_width = max((len(r[0]) for r in rows), default=2)
        times = {r[0]: ui.duration(r[2]) if r[2] else "" for r in rows}
        old = sum(spent.get(t.id, 0) for t, _ in done[:fold_done])
        time_width = max(map(len, [*times.values(), ui.duration(old) if old else ""]), default=0)
        space = ui.width() - len(PAD) - 2 - id_width - 2 - 2 - time_width - 1
        title_width = min(max((ui.visible_len(r[1]) for r in rows), default=0), max(20, space))
        out = []
        if fold_done:
            text = f"{fold_done} tasks done"
            out.append(f"{PAD}{ui.leaf(ui.OK)} " + ui.muted(
                f"{text.ljust(id_width + 2 + title_width)}  {(ui.duration(old) if old else '').rjust(time_width)}"))
        for tid, title, _, mark, note in rows:
            title = ui.shorten(title, title_width).ljust(title_width)
            took = "  " + times[tid].rjust(time_width)
            tid = tid.ljust(id_width)
            symbol = {"done": ui.leaf(ui.OK), "now": ui.leaf("●"), "aside": ui.warn_text(ui.WARN)}.get(mark, ui.muted("○"))
            if not took.strip():
                title, took = title.rstrip(), ""
            text = (f"{ui.style(tid, 'leaf', 'bold')}  {ui.bold(title)}{took}" if mark == "now" else
                    f"{tid}  {title}{ui.muted(took)}" if mark == "aside" else ui.muted(f"{tid}  {title}{took}"))
            out.append(f"{PAD}{symbol} {text}")
            if note:
                note = f"{PAD}  {' ' * id_width}  {ui.muted(note)}"
                out += [_fit(note)] if room else ui.wrap(note)
        if fold_later:
            out.append(f"{PAD}{ui.muted(f'○ {fold_later} more tasks')}")
        return out

    def _mark(self, task: Task) -> str:
        return ("now" if task.id == self._current else "done" if task.status == "done" else
                "aside" if task.status == "blocked" else "later")

    def _task_note(self, task: Task) -> str:
        if task.id == self._current:
            return self._note
        if task.status != "blocked":
            return ""
        why = ui.safe(task.question)
        if task.waits_for_answer:
            return "the agent marked it blocked" + (f": {why}" if why else "")
        # "for now": it gets a second try once other tasks are done (Plan.to_retry)
        return f"set aside{'' if task.retried or not self.shown else ' for now'}: it {why}"

    def _context_lines(self) -> list[str]:
        """How full the context is, up to where bonsai ends the session (or the window, if it doesn't)."""
        used, limit = self._stats.context, self.ends_at or self._stats.context_limit
        near = bool(self.ends_at) and used >= self.ends_at * NUDGE_SHARE
        text = f"{ui.tokens(used)} of {ui.tokens(limit)}"
        bits = [ui.warn_text(f"{ui.WARN} {text}, then a new session") if near else text]
        if self._stats.tok_per_s and not near:      # the warning needs the room
            bits.append(f"{self._stats.tok_per_s:.1f} t/s")
        if self._stats.cost:
            bits.append(summary.cost_text(self._stats.cost))
        if self._memory is not None:
            bits += [f"{ui.gib(self._memory.wired)} wired", *memory_trouble(self._memory, self._swap)]
        bar = ui.progress_bar(used / limit if limit else 0, BAR, "warn" if near else "leaf")
        return ui.kv_lines([("context", f"{bar}  " + ui.muted(f" {ui.DOT} ").join(bits))], limit=ui.width() - 1)

    def _doing(self) -> str:
        """The last line: what goes on, and for how long."""
        now, bits = time.monotonic(), []
        spinner = ui.Spinner._active
        if self.stopping:
            what = self.stopping
        elif not self._current:
            what = spinner.text if spinner else self.idle
            bits = [ui.duration(spinner.elapsed)] if spinner else []
        elif self._call:
            since, part = self._call
            what, ran = running_text(part), now - since
            bits = [ui.duration(ran)]
            if ran >= SLOW_TOOL_SECS:
                what = ui.warn_text(what)
                if self.tool_limit:
                    bits.append(f"at {ui.duration(self.tool_limit)} bonsai ends the session")
        else:
            what, since, n = self._now
            what = "reading the context" if what == "reading" else what
            bits = [ui.duration(now - since)] + ([f"{ui.tokens(n)} tokens"] if n else [])
        tail = "".join(f" {ui.DOT} {b}" for b in bits)
        room = ui.width() - 1 - len(PAD) - 2 - len(tail)
        return f"{PAD}{ui.leaf(next(self._frames))} {ui.clip(what, room)}{ui.muted(tail)}"


class TaskView(Content, View):
    COMMAND = "bonsai task"
    HINT = "every step: `bonsai watch -v` · steer it: `bonsai steer \"…\"` · Ctrl-C ends the run"

    def __init__(self, plan: Plan, **about):
        """`about`: as for Content."""
        View.__init__(self)
        Content.__init__(self, plan, lock=self.lock, **about)
        self.shows = self
        self._with_tree = False         # is it on the screen?

    def opening(self) -> None:
        if self.plan:
            self._records = summary.read_records(self.plan.logs)
        self._look()

    def name(self, room: int) -> str:
        """What the run is about, in at most `room` columns: here its folder."""
        return ui.short_path(self.plan.project, room)

    def tree(self) -> tasktree.Tree | None:
        """None if there is no plan (yet), so nothing that grows."""
        return tasktree.of_plan(self._state, self._records, self.model, bool(self._current)) if self._state else None

    def print_end(self) -> None:
        self.print_tasks()

    def print_tasks(self) -> None:
        """The whole list, on no screen: when the view closes, for `bonsai task --dry-run`, and for the
        last run in `bonsai watch`. The finished tree stands above it if the view had room for it."""
        if self.single:             # its one row says nothing new
            return
        self._look()
        self._records, self._current = summary.read_records(self.plan.logs), ""
        tree = self.tree()
        if self._with_tree and tree and tree.state == "finished":
            for line in ["", *tree.lines(*tasktree.MEDIUM)]:
                ui.say(f"  {line}")
        ui.heading("Tasks")
        for line in self._task_lines():
            ui.say(line)

    def lines(self) -> list[str]:
        """The whole screen, with the tree at the right, or else above the tasks if there is room."""
        self.look_again()
        size, (cols, rows) = ui.shutil.get_terminal_size(), tasktree.MEDIUM
        tree = self.tree()
        art = tree.lines(cols, rows) if tree else []
        if not art or size.columns < 60 + cols + 2 or size.lines <= rows:
            return self._text(size.lines, art if size.columns > cols + 2 else [])
        with ui.room_beside(cols + 2):
            text, left = self._text(size.lines), ui.width()
        self._with_tree = True
        text += [""] * (rows - len(text))
        art += [""] * (len(text) - rows)
        return [line + " " * (left - ui.visible_len(line)) + part if part else line for line, part in zip(text, art)]

    def _text(self, height: int, art: Sequence[str] = ()) -> list[str]:
        """All but the tree at the right. The tasks get the rows that the rest leaves. `art`: the tree, if it may
        stand above them."""
        facts = f" {ui.DOT} ".join([*self.tasks_done(), self.time_text()])
        room = ui.width() - len(f"  {self.COMMAND}  ") - len(facts) - 4
        path = [self.name(room)] if room >= 12 else []
        head = ["", f"  {ui.style(self.COMMAND, 'leaf', 'bold')}  {ui.muted(f' {ui.DOT} '.join([*path, facts]))}", ""]
        steps = [_fit(s) for s in self._steps[-STEPS:]] + [self._doing()]
        hint = ["", *ui.wrap(PAD + ui.marked(self.HINT, ui.muted), ui.width() - 1)]
        context = self._context_lines()
        # A low window leaves out the hint first, then the older steps
        for shown, foot in ((steps, hint), (steps, []), (steps[-2:], [])):
            below = ["", *context, "", *shown, *foot]
            room = height - len(head) - len(below)
            if room >= 5:
                break
        spare = room - len(art) - 1 - max(0, STEPS - len(self._steps))      # with room for the steps to come
        self._with_tree = bool(art) and spare >= min(TASK_ROWS, len(self._task_lines()))
        if self._with_tree:
            head += [*(f"  {line}" for line in art), ""]
            room -= len(art) + 1
        return head + self._task_lines(max(1, room)) + below
