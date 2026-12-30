#!/usr/bin/env python3
"""Draw the README's and the guide's pictures of `bonsai task` from a recorded run: Bonsai on the `fast`
profile adding JSON Pointer to parson.c, in six sessions, on an M1 Pro with 16 GB.

    python3 tools/example_run.py docs/images

run.svg          the whole run with -v as a sped-up recording; the first steps and a few later ones play slowly enough to read
view.svg         the live view, in the middle of a session
session.svg      the end of one session and the start of the next
task-end.svg     the end of the run: sessions, trends and the summary
context.svg      a chart of how full the context was

bonsai's own code prints every line. Not real: the pace, and what only moves on a live screen. The log has
only whole answers, so where run.svg shows them being written, they are cut into pieces here.
"""
import atexit
import io
import json
import math
import os
import re
import shutil
import sys
import tempfile
import time
from contextlib import redirect_stdout
from datetime import datetime, timedelta
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / "evals/runs/legacy/2026-12-21-0153-m1pro-16g-parson-json-pointer-multi-pi-bonsai-fast"
RECORDS = [json.loads(line) for line in (RUN / "logs/iterations.jsonl").read_text().splitlines()]
WINDOW = json.loads((RUN / "run.json").read_text())["context"]

HOME = Path(tempfile.mkdtemp(prefix="bonsai-example-"))
atexit.register(shutil.rmtree, HOME, True)
os.environ["HOME"] = str(HOME)            # paths print as ~/code/parson
os.environ.setdefault("FORCE_COLOR", "1")
sys.path.insert(0, str(ROOT / "src"))

from termshot import BAR, BG, CW, DIM, FG, LH, PAD, frame, line_svg, parse_line, static_svg  # noqa: E402

from bonsai import events, harness, machine, preflight, task, taskview, ui  # noqa: E402
from bonsai.models import PROFILES  # noqa: E402
from bonsai.plan import Plan, Task  # noqa: E402
from bonsai.session import status_line  # noqa: E402
from bonsai.summary import session_line, session_summary  # noqa: E402

GB = 2**30
SHOWN = 3                  # the session to watch, T2: its first test run fails
PIECES = 10                # at most so many for one thought, text or tool call
BLUE, LINE, YELLOW = "#89b4fa", "#45475a", "#f9e2af"
PROFILE = PROFILES["bonsai"]["fast"]


def printed(call, *args) -> list[str]:
    out = io.StringIO()
    with redirect_stdout(out):
        call(*args)
    return out.getvalue().split("\n")[:-1]


def pieces(ev: dict) -> list[dict]:
    """A thought, a text or a tool call from the log as if it came from the model just now."""
    part, adapter = ev.get("part") or {}, harness.PiAdapter(deltas=True)
    kind = {"reasoning": "thinking", "text": "text", "tool_use": "toolcall"}.get(ev["type"])
    if not kind:
        return []
    text = part.get("text") or json.dumps({k: v for k, v in part["state"]["input"].items() if k != "filePath"})
    size = math.ceil(len(text) / min(PIECES, max(3, len(text) // 40)))
    updates = [{"type": f"{kind}_delta", "delta": text[i:i + size]} for i in range(0, len(text), size)]
    if kind == "toolcall":
        updates.insert(0, {"type": "toolcall_start", "toolName": part["tool"]})
    return [out for u in updates for out in adapter.feed({"type": "message_update", "assistantMessageEvent": u})]


class Run:
    """What `bonsai task` printed: (session, minutes since the start, line) for every line at `width` columns."""

    def __init__(self, width: int):
        os.environ["COLUMNS"] = str(width)
        self.lines: list[tuple[int, float, str]] = []
        self.tokens: list[list[tuple[float, int]]] = []       # each session's (minute, context)
        # Line where a thought, a text or a tool call begins -> where it ends, and while it is being
        # written: (lines so far, live rows)
        self.written: dict[int, tuple[int, list[tuple[int, list[str]]]]] = {}
        self.plan = Plan(HOME / "code" / "parson")
        if not self.plan.dir.exists():
            shutil.copytree(RUN / "plan", self.plan.dir)
            self.plan.logs.mkdir()
            shutil.copy(RUN / "logs/iterations.jsonl", self.plan.logs)
        self.zero = datetime.fromisoformat(RECORDS[0]["started"])
        self.end = 0.0
        self.banner()
        for n in range(1, len(RECORDS) + 1):
            self.session(n)
        seconds = sum(record["seconds"] for record in RECORDS)
        self.final = printed(task._final, self.plan, time.monotonic() - seconds, len(RECORDS), 0, "plan complete", WINDOW)
        self.add(len(RECORDS) + 1, self.end, self.final)

    def add(self, n: int, minute: float, lines: list[str]) -> None:
        self.lines += [(n, minute, line) for line in lines]

    def banner(self) -> None:
        state = json.loads((RUN / "plan/state.json").read_text())
        state["tasks"] = [dict(state["tasks"][0], status="pending")]
        options = task.TaskOptions(self.plan.project)
        ends = self.zero + timedelta(minutes=options.max_minutes)
        self.add(0, 0.0, [re.sub(r"until [^,]*,", f"until {ends:%H:%M},", line) for line in printed(
            task.print_banner, self.plan, state, preflight.Target.local(PROFILE), options)][1:])

    def span(self, i: int) -> tuple[float, float]:
        """When a session began and ended, in minutes since the run did."""
        start = (datetime.fromisoformat(RECORDS[i]["started"]) - self.zero).total_seconds() / 60
        return start, start + RECORDS[i]["seconds"] / 60

    def session(self, n: int) -> None:
        record, view, stats, tokens = RECORDS[n - 1], events.View("/project"), events.Stats(), []
        begun = datetime.fromisoformat(record["started"])
        start, self.end = self.span(n - 1)
        memory = [json.loads(line) for line in (RUN / f"logs/memory-{n:02d}.jsonl").read_text().splitlines()]
        self.add(n, start, ["", task.task_header(Task(record["task"], record["title"], "in_progress", {}), n)])
        first = 0
        for ev in filter(None, map(events.parse, (RUN / f"logs/iter-{n:02d}.jsonl").open())):
            if ev["type"] == "session_end":
                break
            first = first or ev["timestamp"]
            seconds = (ev["timestamp"] - first) / 1000
            stats.add(ev)
            if ev["type"] == "step_finish":
                tokens.append((start + seconds / 60, stats.context))
            if ev["type"] == "status":          # printed again, as the log has it in an older format
                m = min(memory, key=lambda m, s=seconds: abs(m["s"] - s))
                now = machine.Memory(wired=int(m["wired_gb"] * GB), free=int(m["available_gb"] * GB),
                                     pressure=m["pressure"])
                self.add(n, start + seconds / 60, [status_line(round(seconds), stats, WINDOW, now)])
            else:
                begin, moments = len(self.lines), []
                for piece in pieces(ev):
                    view.stream(piece)
                    self.add(n, start + seconds / 60, view.settled())
                    moments.append((len(self.lines), view.live()))
                self.add(n, start + seconds / 60, view.lines(ev))
                if moments:
                    self.written[begin] = len(self.lines), moments
        stats.add_memory(int(record["peak_wired_gb"] * GB), int(record["min_available_gb"] * GB), 0, "normal", 0)
        ended = datetime.combine(datetime.now(), (begun + timedelta(seconds=record["seconds"])).time())
        self.add(n, self.end, [
            task.outcome_line(record["task"], "done", session_summary(record["seconds"], ended=ended),
                              record.get("next"), n, len(RECORDS)),      # `ended` today: other days show the weekday
            *ui.wrap(f"    {session_line(stats, WINDOW)}")])
        self.tokens.append(tokens)


    def excerpt(self) -> tuple[int, int]:
        """The end of a session: from its last status line to the first thought of the next."""
        lines = [(n, ui.strip_ansi(line).strip()) for n, _, line in self.lines]
        start = max(i for i, (n, line) in enumerate(lines) if n == SHOWN and line.startswith("⏱"))
        end = next(i for i, (n, line) in enumerate(lines) if n == SHOWN + 1 and line.startswith("∴"))
        return start, end + 1


def run_svg(run: Run) -> str:
    """The recording: lines scroll through a window, fast except for the first steps and one
    part to watch. The clock in the title bar shows how much time has really passed."""
    cols, rows, command = 80, 30, "bonsai task -v @goal.md"
    lines = [(0, 0.0, f"{ui.accent('$')} {ui.bold(command)}"), (0, 0.0, "")] + run.lines
    written = {i + 2: (end + 2, [(n + 2, live) for n, live in moments])
               for i, (end, moments) in run.written.items()}
    while not lines[-1][2]:
        lines.pop()
    last = len(RECORDS) + 1

    first, end = (next(i for i, (n, _, _) in enumerate(lines) if n == which) for which in (1, last))
    start, stop = run.excerpt()
    watch = range(start + 2, (start + stop) // 2 + 2)       # until the tests pass again
    # Seconds: the command, then after a line of the first steps, of the part to watch, and of a full screen;
    # and a piece of what the model writes
    typing, slow, read, quick, piece = 1.2, 0.5, 0.32, 0.07, 0.09
    # When, lines printed so far, minute of the run, live rows
    shown: list[tuple[float, int, float, list[str]]] = [(0.0, 1, 0.0, [])]
    now = typing + 0.4

    def show(count: int, wait: float, live: list[str] = []) -> None:
        nonlocal now
        shown.append((now, count, max(shown[-1][2], lines[count - 1][1]), live))
        now += wait

    def line_by_line(start: int, stop: int, wait: float) -> None:
        for i in range(start, stop):
            show(i + 1, wait if lines[i][2] else 0.0)

    def as_written(start: int, stop: int, wait: float) -> int:
        """Lines as the model writes them. Returns where it stopped: what begins before `stop` is finished."""
        while start < stop:
            start, moments = written.get(start, (start + 1, []))
            for count, live in moments:
                show(count, piece, live)
            show(start, wait if lines[start - 1][2] else 0.0)
        return start

    def fast_forward(start: int, stop: int, before: float, after: float, seconds: float) -> None:
        """From a line in `before` seconds up to a top speed, and down to a line in `after`."""
        nonlocal now
        frames = round(seconds * 30)

        def pace(top: float) -> list[float]:      # lines in each frame
            return [math.exp(top * math.sin(math.pi * k / frames) ** 4) * (before / after) ** (k / frames) / before / 30
                    for k in range(frames)]

        low, high = 0.0, 20.0                     # find the top speed that gets through all lines in time
        for _ in range(40):
            top = (low + high) / 2
            low, high = (top, high) if sum(pace(top)) < stop - start else (low, top)
        done = float(start)
        for lines_now in pace(high):
            done += lines_now
            if min(round(done), stop) > shown[-1][1]:
                show(min(round(done), stop), 0.0)
            now += 1 / 30

    line_by_line(1, first, quick)
    full = as_written(first, rows, slow)          # until the first screen is full, its top stays
    fast_forward(full, watch.start, slow, read, 5.5)
    fast_forward(as_written(watch.start, watch.stop, read), end, read, quick, 6.5)
    line_by_line(end, len(lines), quick)
    total = now + 15

    def steps(name: str, values: list[tuple[float, float]]) -> str:
        """Keyframes that move a group up or down to each value at its time."""
        out, before = [], None
        for when, value in values:
            if value != before:
                out.append(f"{100 * when / total:.2f}%{{transform:translateY({value:g}px)}}")
                before = value
        return f"@keyframes {name}{{{''.join(out)}100%{{transform:translateY({before:g}px)}}}}"

    top, width = BAR + PAD / 2, PAD * 2 + cols * CW
    minutes = sorted({int(m) for _, _, m, _ in shown})
    scrolled = [max(0, n + len(live) - rows) for _, n, _, live in shown]
    # The live rows are a film: a screen for every moment, one below the other, and the first one is empty.
    film: list[tuple[int, list[str]]] = [(0, [])]
    frames = []
    for (_, n, _, live), up in zip(shown, scrolled):
        if live and film[-1] != (n - up, live):
            film.append((n - up, live))
        frames.append(len(film) - 1 if live else 0)
    css = [f".a{{animation-duration:{total:.1f}s;animation-iteration-count:infinite;animation-timing-function:step-end}}",
           steps("scroll", [(when, -up * LH) for (when, *_), up in zip(shown, scrolled)]),
           steps("cover", [(when, (n - up) * LH) for (when, n, *_), up in zip(shown, scrolled)]),
           steps("live", [(when, -i * rows * LH) for (when, *_), i in zip(shown, frames)]),
           steps("clock", [(when, -minutes.index(int(m)) * BAR) for when, _, m, _ in shown]),
           f"@keyframes type{{0%{{transform:none;animation-timing-function:steps({len(command)},end)}}"
           f"{100 * typing / total:.2f}%,100%{{transform:translateX({len(command) * CW:.1f}px);opacity:0}}}}",
           "@media print,(prefers-reduced-motion:reduce){.a{animation:none}"
           f"#scroll{{transform:translateY({-(len(lines) - rows) * LH}px)}}#cover,#type{{display:none}}"
           f"#clock{{transform:translateY({-(len(minutes) - 1) * BAR}px)}}}}"]
    body = "".join(line_svg(parse_line(line), top + i * LH)[0] for i, (_, _, line) in enumerate(lines))
    drawn: dict[str, int] = {}                    # a row that several moments show is drawn once
    for row in (row for _, live in film for row in live):
        drawn.setdefault(row, len(drawn))
    defs = "".join(f'<g id="r{i}">{line_svg(parse_line(row), 0)[0]}</g>' for row, i in drawn.items())
    live = "".join(f'<use href="#r{drawn[row]}" y="{top + (i * rows + at + k) * LH:g}"/>'
                   for i, (at, live) in enumerate(film) for k, row in enumerate(live))
    clock = "".join(f'<text x="{width - PAD:.0f}" y="{BAR / 2 + 4 + i * BAR:g}" text-anchor="end" font-size="12" '
                    f'fill="{FG}">{m // 60}h{m % 60:02d}m</text>' for i, m in enumerate(minutes))
    height = BAR + PAD + rows * LH
    return frame(width, height, "bonsai task", (
        f'<clipPath id="w"><rect y="{top:g}" width="{width:g}" height="{rows * LH}"/></clipPath>'
        f'<clipPath id="b"><rect width="{width:g}" height="{BAR}"/></clipPath>'
        f'<g clip-path="url(#w)"><g id="scroll" class="a" style="animation-name:scroll">{body}</g>'
        f'<rect id="cover" class="a" style="animation-name:cover" y="{top:g}" width="{width:g}" height="{height}" fill="{BG}"/>'
        f'<defs>{defs}</defs><g id="live" class="a" style="animation-name:live">{live}</g>'
        f'<g id="type" class="a" style="animation-name:type"><rect id="typed" x="{PAD + 2 * CW:.1f}" y="{top:g}" '
        f'width="{len(command) * CW + 2:.1f}" height="{LH}" fill="{BG}"/></g></g>'
        f'<g clip-path="url(#b)"><g id="clock" class="a" style="animation-name:clock">{clock}</g></g>'),
        f"<style>{''.join(css)}</style>")


def context_svg(run: Run) -> str:
    """Tokens in the context over the run: one hump per session."""
    w, h, left, right, top, bottom = 560, 260, 44, 16, 40, 34
    minutes, high = run.end, 46_000
    limit = harness.context_limit(PROFILE)

    def px(minute: float) -> float:
        return left + (w - left - right) * minute / minutes

    def py(tokens: float) -> float:
        return h - bottom - (h - top - bottom) * tokens / high

    def label(x: float, y: float, words: str, anchor: str = "middle", color: str = DIM, size: int = 13) -> str:
        return f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" fill="{color}" font-size="{size}">{escape(words)}</text>'

    out = [f'<rect width="{w}" height="{h}" rx="9" fill="{BG}"/>']
    for tokens in range(0, 40_001, 10_000):
        out.append(f'<path d="M{left} {py(tokens):.1f}H{w - right}" stroke="{LINE}" stroke-width="{1 if tokens else 1.5}" '
                   f'opacity="{0.6 if tokens else 1}"/>' + label(left - 8, py(tokens) + 4, f"{tokens // 1000}K", "end"))
    out.append(f'<path d="M{left} {py(limit):.1f}H{w - right}" stroke="{YELLOW}" stroke-width="1.5" stroke-dasharray="5 4"/>'
               + label(left + 4, py(limit) - 7, "at this point bonsai would end a session", "start", YELLOW))
    for minute in range(0, int(minutes), 15):
        out.append(label(px(minute), h - 13, f"{minute} min", "middle" if minute else "start"))
    for n, (record, tokens) in enumerate(zip(RECORDS, run.tokens)):
        start, end = run.span(n)
        points = [(start, tokens[0][1]), *tokens, (end, tokens[-1][1])]
        line = "".join(f"{'L' if i else 'M'}{px(m):.1f} {py(t):.1f}" for i, (m, t) in enumerate(points))
        out.append(f'<path d="{line}V{py(0):.1f}H{px(start):.1f}Z" fill="{BLUE}" opacity=".22"/>'
                   f'<path d="{line}" fill="none" stroke="{BLUE}" stroke-width="2" stroke-linejoin="round"/>'
                   + label(px((start + end) / 2), py(max(t for _, t in points)) - 9, record["task"], color=FG))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'font-family="Inter, -apple-system, \'Segoe UI\', sans-serif">{"".join(out)}</svg>\n')


def view_svg(run: Run, n: int = 4, seconds: float = 400) -> str:
    """The live view `seconds` into session `n`, from the log up to there."""
    os.environ.update(COLUMNS="80", LINES="40")
    record, state = RECORDS[n - 1], json.loads((RUN / "plan/state.json").read_text())
    for i, t in enumerate(state["tasks"], 1):
        t["status"] = "done" if i < n else "in_progress" if i == n else "pending"
    plan = Plan(HOME / "view" / "code" / "parson")
    plan.logs.mkdir(parents=True)
    plan.state_path.write_text(json.dumps(state))
    (plan.logs / "iterations.jsonl").write_text("".join(json.dumps(r) + "\n" for r in RECORDS[:n - 1]))
    now, stats, last = time.monotonic(), events.Stats(), 0.0
    view = taskview.TaskView(plan, started=now - run.span(n - 1)[0] * 60 - seconds, ends_at=harness.context_limit(PROFILE),
                             minutes=task.TaskOptions(plan.project).max_minutes)
    view.session(next(t for t in Plan.tasks(state) if t.id == record["task"]))
    log = [ev for ev in map(events.parse, (RUN / f"logs/iter-{n:02d}.jsonl").open()) if ev]
    for ev in log:
        at = (ev["timestamp"] - log[0]["timestamp"]) / 1000
        if at > seconds:
            break
        stats.add(ev)
        view.step(ev)
        last = at
    memory = [json.loads(line) for line in (RUN / f"logs/memory-{n:02d}.jsonl").read_text().splitlines()]
    m = min(memory, key=lambda m: abs(m["s"] - seconds))
    # The log has no tokens before a step is finished: counted from the time and the speed
    view.update(stats, ("thinking", now - (seconds - last), int((seconds - last) * stats.tok_per_s)), None,
                machine.Memory(wired=int(m["wired_gb"] * GB), free=int(m["available_gb"] * GB), pressure=m["pressure"]), 0)
    view._since = now - seconds
    return static_svg(["", *(line.replace("~/view/", "~/") for line in view.lines()[1:])], "bonsai task", 80)


def main(out: Path) -> None:
    run, wide = Run(80), Run(108)
    start, end = wide.excerpt()
    for name, svg in (("run", run_svg(run)), ("view", view_svg(run)), ("context", context_svg(run)),
                      ("session", static_svg([line for _, _, line in wide.lines[start:end]], "bonsai task", 108)),
                      ("task-end", static_svg(wide.final, "bonsai task", 108))):
        (out / f"{name}.svg").write_text(svg, encoding="utf-8")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
