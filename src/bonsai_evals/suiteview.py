"""The live view of `bonsai eval run` in a terminal: the suite's lines with their results above, and
below them the problem that is worked on, as `bonsai task` shows it (bonsai/taskview.py).

suiterun.py says which line runs, the task loop and run_session what happens in it. While the view has
the terminal, the banner and the report of a run aren't printed: report.md has them. A problem without
a suite gets ProblemView, which is the view of `bonsai task` under the problem's name.
"""
from __future__ import annotations

import re
import shutil
import time

from bonsai import taskview, ui
from bonsai.plan import Plan
from . import interrupted, listing, suites
from .collection import DONE, EvalError, read_benches, read_runs, seconds
from .suites import Entry, Suite

DOT = f" {ui.DOT} "
MARKS = {"done": lambda: ui.leaf(ui.OK), "failed": lambda: ui.error_text(ui.FAIL), "now": lambda: ui.leaf("●"),
         "later": lambda: ui.muted("○")}
FEW = 5             # rows that each half should have before the window counts as too low for the rest
MORE_STEPS = 8      # without tasks to show: this many of the last steps, if there is room


class ProblemView(taskview.TaskView):
    """One problem, without a suite."""
    COMMAND = "bonsai eval run"

    def __init__(self, problem: str, plan: Plan, **about):
        super().__init__(plan, **about)
        self.problem = problem

    def name(self, room: int) -> str:
        return ui.shorten(self.problem, room)


class Half(taskview.Content):
    """The lower half: the line that is worked on. The task loop uses it like a TaskView, but the screen
    stays the suite's when the agent is done, because the checks come next."""

    def __init__(self, view: "SuiteView", plan: Plan | None = None, **about):
        super().__init__(plan, lock=view.lock, **about)
        self.view, self.checking = view, False

    def __bool__(self) -> bool:
        return bool(self.view)

    def __enter__(self) -> "Half":
        with self.lock:
            self._look()
            self.shown, self._steps, self.view.shows = True, self.view.shows._steps, self
        return self

    def __exit__(self, *exc) -> None:
        with self.lock:
            self._look()
            self._current, self.checking, self.idle = "", True, "collecting the results"

    def close(self) -> None:
        pass


class SuiteView(taskview.View):
    COMMAND = "bonsai eval run"
    HINT = "every step: `bonsai watch -v` · steer it: `bonsai steer \"…\"` · "
    STOP = "Ctrl-C stops, the same command goes on"

    def __init__(self, suite: Suite, place: str = ""):
        """`place`: "1 of 2" if several suites and problems run one after another."""
        super().__init__()
        self.suite, self.place = suite, place
        self.entry: Entry | None = None         # the line that is worked on
        self.before = earlier_times(suite)
        self._waiting: dict[int, float] = {}    # interrupted lines: how long they worked
        self._read(suite)
        self.shows = self._empty()

    # -- what the suite says
    def line(self, e: Entry | None) -> None:
        """The next line begins; None: no other one does. The last one's result is on disk."""
        try:
            suite = suites.parse(self.suite.root, self.suite.name, self.suite.settings, self.suite.pass_)
            suite.lines = self.suite.lines
        except (EvalError, OSError):        # someone edits the suite's file: the lines stay as they were
            suite = self.suite
        with self.lock:
            self._read(suite)
            self.entry = next((new for new in suite.entries if e and (new.line, new.key) == (e.line, e.key)), e)
            self.shows = self._empty()

    def half(self, plan: Plan, **about) -> Half:
        """What a run of the current line shows, for TaskOptions.view."""
        return Half(self, plan, **about)

    def _empty(self) -> Half:
        """Before the agent starts, and for a benchmark."""
        half = Half(self, started=time.monotonic() - self._waiting.get(self.entry.line if self.entry else 0, 0),
                    minutes=0, ends_at=0)
        half.idle = "measuring the speed" if self.entry and self.entry.kind == "bench" else "getting the next line ready"
        return half

    def _read(self, suite: Suite) -> None:
        self.suite, self._waiting = suite, {}
        seen = set()
        for e in suite.todo:                # of a line written twice, the first goes on with it
            kept = interrupted.latest(suite.root, e.attempts) if e.attempts and e.key not in seen else None
            seen.add(e.key)
            if kept:
                self._waiting[e.line] = interrupted.time_used(kept)

    def kept_line(self, line: str, kind: str) -> str:
        """With the problem's name, since the line stands among those of other problems at the end."""
        name = self.entry.problem if self.entry else ""
        return re.sub(rf"([{ui.WARN}{ui.FAIL}]\S*) ", lambda m: f"{m[1]} {name}: ", line, count=1) \
            if name and kind == "problem" else line

    # -- what it shows
    def print_end(self) -> None:
        ui.say("")
        ui.say(f"  {ui.style(f'suite {self.suite.name}', 'leaf', 'bold')}  {ui.muted(DOT.join(self._facts()))}")
        ui.say("")
        for line in self._line_rows():
            ui.say(line)

    def lines(self) -> list[str]:
        """The whole screen. Each list gets half of the rows that the rest leaves, and what one
        doesn't need goes to the other."""
        half, limit, height = self.shows, ui.width() - 1, shutil.get_terminal_size().lines
        half.look_again()
        tasks = half._task_lines() if half._tasks and not half.single else []
        context = half._context_lines() if half.plan else []
        steps, doing = half._steps, half._doing()
        hint = ["", *ui.wrap(taskview.PAD + ui.marked((self.HINT if half.plan else "") + self.STOP, ui.muted), limit)]
        many = len(self.suite.shown)
        # A low window leaves out the hint first, then the older steps, then the empty rows
        for last, foot, air in ((3, hint, 2), (3, [], 2), (2, [], 2), (1, [], 1), (1, [], 0)):
            gap = [""] if air else []
            top = [*gap, self._head(), *gap]
            middle = [*gap, self._rule(), *([""] if air == 2 else [])]
            below = [*(gap if tasks else []), *context, *(gap if context else [])]
            room = height - len(top) - len(middle) - len(below) - min(last, len(steps)) - 1 - len(foot)
            if room >= min(many, FEW) + min(len(tasks), FEW):
                break
        above = max(1, min(many, max(room // 2, room - len(tasks))))
        rows = self._line_rows(above)
        if tasks:
            tasks = half._task_lines(max(1, room - above))
        else:
            last = max(last, min(MORE_STEPS, last + room - len(rows)))
        out = [*top, *rows, *middle, *tasks, *below, *steps[-last:], doing, *foot]
        return [ui.clip(line, limit) for line in out]

    def _head(self) -> str:
        """The title. A narrow window leaves out its place in the queue and the model."""
        start = f"  {ui.style(self.COMMAND, 'leaf', 'bold')}  "
        queue = [f"suite {self.place}"] if self.place else []
        for before, common in ((queue, True), ([], True), ([], False)):
            text = DOT.join([self.suite.name, *before, *self._facts(common)])
            if ui.visible_len(start) + len(text) < ui.width():
                break
        return start + ui.muted(text)

    def _facts(self, common: bool = True) -> list[str]:
        """What all lines have in common, how many are done, and the time of all runs."""
        shown = self.suite.shown
        same = [names.pop() for names in map(set, zip(*map(self.suite.who, shown))) if len(names) == 1]
        failed = sum(1 for e in shown if e.failed)
        spent = sum(seconds(info) for e in shown for _, info in (e.runs or e.failed)[:1])
        if self.entry:
            spent += time.monotonic() - self.shows.started
        return [*(filter(None, same) if common else []),
                f"{sum(1 for e in shown if e.runs or e.failed)} of {len(shown)} lines done",
                *([f"{failed} failed"] if failed else []), ui.duration(spent)]

    def _rule(self) -> str:
        """Between the halves: the problem, and how far it is."""
        half, e = self.shows, self.entry
        if e is None:
            return ui.rule(limit=ui.width() - 1)
        facts = [prompts(e)] if e.kind == "bench" else ["single session"] if half.single else half.tasks_done()
        facts += ["checking the result"] if half.checking else [half.time_text()] if half.plan else []
        name = "benchmark" if e.kind == "bench" else e.problem
        for text in (DOT.join(facts), *facts[-1:], ""):
            room = ui.width() - 1 - len("  ──  ── ") - len(text) - len("  ──")
            if room >= len(name):
                break
        return ui.rule(ui.bold(ui.shorten(name, max(12, room))), ui.muted(text), limit=ui.width() - 1)

    def _line_rows(self, room: int = 0) -> list[str]:
        """A row per line of the suite. In `room` rows (0: as many as it takes) the oldest finished lines
        share a row, and so do the last ones to come."""
        rows = [(e, self._mark(e)) for e in self.suite.shown]
        ended = [e for e, mark in rows if mark in ("done", "failed")]
        done, later = ([e for e, m in rows if m == mark] for mark in ("done", "later"))
        first, last = [], []            # the lines that share the first row, and the last row
        over = len(rows) - room if room else 0
        if over > 0:
            n_done, n_later = folds(len(done), len(later), over)
            first, last = done[:n_done], later[len(later) - n_later:]
            if max(0, n_done - 1) + max(0, n_later - 1) < over:        # not even then: the failed ones too
                first, last = ended, later
        hidden = {e.line for e in first + last}
        shown = [(e, mark) for e, mark in rows if e.line not in hidden]
        cells = [self._cells(e, mark) for e, mark in shown]
        old = sum(seconds((e.runs or e.failed)[0][1]) for e in first)
        times = [c[3] for c in cells] + ([ui.duration(old)] if first else [])
        widths = [max((len(c[i]) for c in cells), default=0) for i in range(3)] + [max(map(len, times), default=0)]
        widest = max((ui.visible_len(c[4]) for c in cells), default=0)
        used = len(taskview.PAD) + 2 + sum(w + 2 for w in widths[1:] if w) + (widest + 2 if widest else 0)
        widths[0] = max(min(widths[0], 12), min(widths[0], ui.width() - 1 - used))
        out = []
        if first:
            failed = sum(1 for e in first if e.failed)
            text = f"{len(first)} line{'s' if len(first) != 1 else ''} done" + (f", {failed} failed" if failed else "")
            pad = sum(w + 2 for w in widths[:3] if w) - 2
            out.append(f"{taskview.PAD}{ui.leaf(ui.OK)} " + ui.muted(f"{text.ljust(pad)}  {ui.duration(old).rjust(widths[3])}"))
        for (_, mark), (name, *middle, took, result) in zip(shown, cells):
            texts = [ui.middle(name, widths[0]).ljust(widths[0]), *(c.ljust(w) for c, w in zip(middle, widths[1:]) if w),
                     took.rjust(widths[3])]
            text = "  ".join([ui.bold(texts[0]), *texts[1:]]) if mark == "now" else ui.muted("  ".join(texts))
            out.append(f"{taskview.PAD}{MARKS[mark]()} {text}" + (f"  {result}" if result else ""))
        if last:
            out.append(taskview.PAD + ui.muted(f"○ {len(last)} more line{'s' if len(last) != 1 else ''}"
                                               + self._last_times(last)))
        if room and len(out) > room:        # hardly any room at all: the current line, then what is done
            out = [out[i] for i in sorted([i for i, (_, m) in enumerate(shown, bool(first)) if m == "now"][:1]
                                          + ([0] if first and room > 1 else []))] or out[:room]
        return out

    def _mark(self, e: Entry) -> str:
        if self.entry and e.line == self.entry.line:
            return "now"
        return "done" if e.runs else "failed" if e.failed or e.error else "later"

    def _cells(self, e: Entry, mark: str) -> tuple[str, str, str, str, str]:
        """(name, mode, model and profile, time, result). A mode, model or profile that all lines
        share is left out: the title names it."""
        shown = self.suite.shown
        name = f"bench {prompts(e)}" if e.kind == "bench" else e.problem or e.text
        mode = e.mode if len({x.mode for x in shown if x.mode}) > 1 else ""
        who = DOT.join(filter(None, (own for own, all_ in zip(self.suite.who(e), zip(*map(self.suite.who, shown)))
                                     if len(set(all_)) > 1)))
        if mark == "now":
            return name, mode, who, ui.duration(time.monotonic() - self.shows.started), ui.muted(self._last_time(e))
        if e.runs or e.failed:
            info = (e.runs or e.failed)[0][1]
            return name, mode, who, ui.duration(seconds(info)) if seconds(info) else "", result_text(info)
        text = ("invalid line" if e.error else f"interrupted after {ui.duration(self._waiting[e.line])}"
                if e.line in self._waiting else self._last_time(e))
        return name, mode, who, "", ui.error_text(text) if e.error else ui.muted(text)

    def _last_time(self, e: Entry) -> str:
        return f"{ui.duration(self.before[e.line])} last time" if e.line in self.before else ""

    def _last_times(self, entries: list[Entry]) -> str:
        """The same for several lines, if it is known for each."""
        known = [self.before.get(e.line) for e in entries]
        return f"{DOT}{ui.duration(sum(known))} last time" if all(known) else ""


def folds(done: int, later: int, over: int) -> tuple[int, int]:
    """How many of the oldest `done` rows and of the last `later` rows have to share a row at each end to
    save `over` rows. The list gets shorter where it is longer, so that the current line stays in the
    middle, and only two rows or more are worth sharing one."""
    a = b = 0
    while max(0, a - 1) + max(0, b - 1) < over:
        left_done, left_later = done - a if done > 1 else 0, later - b if later > 1 else 0
        if not left_done and not left_later:
            break
        if left_done >= left_later:
            a += 1 if a else 2
        else:
            b += 1 if b else 2
    return a, b


def earlier_times(suite: Suite) -> dict[int, float]:
    """How long each line took in the newest earlier pass that finished it, on the same model."""
    found: dict[int, float] = {}
    records = [info for _, info in read_runs(suite.root) + read_benches(suite.root)[::-1]       # the newest first
               if info.get("suite") == suite.name and info.get("suite_run") != suite.pass_.id
               and info.get("status") in DONE and seconds(info)]
    for e in suite.entries:
        info = next((i for i in records if (i.get("suite_entry"), i.get("model")) == (e.key, suite.model(e))), None)
        if info and not e.error:
            found[e.line] = seconds(info)
    return found


def prompts(e: Entry) -> str:
    """The prompt sizes of a benchmark: "4K–46K"."""
    return "–".join(dict.fromkeys(map(listing.size_text, (e.sizes[0], e.sizes[-1])))) if e.sizes else ""


def result_text(info: dict) -> str:
    """"2/2 pass", "13.5–5.8 t/s", "1/2 pass · stopped" or "failed"."""
    status = info.get("status", "?")
    if status == "failed":
        return ui.error_text("failed")
    if info.get("kind") == "bench":
        return listing.decode_text(info.get("results") or [])
    return listing.verdict(info) + (ui.muted(f"{DOT}{status}") if status != "complete" else "")


def standalone(problem: str):
    """What makes the live view of a problem without a suite, for run.run."""
    return lambda plan, **about: ProblemView(problem, plan, **about)
