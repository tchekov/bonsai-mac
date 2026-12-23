#!/usr/bin/env python3
"""Draw the README's and the guide's pictures of `bonsai task` from a recorded run: Bonsai on the `fast`
profile adding JSON Pointer to parson.c, in six sessions, on an M1 Pro with 16 GB.

    python3 tools/example_run.py docs/images

run.svg          the whole run as a sped-up recording; one session plays slowly enough to read
session.svg      the end of one session and the start of the next
task-end.svg     the end of the run: sessions, trends and the summary
context.svg      a chart of how full the context was

bonsai's own code prints every line. Not real: the pace, and what only moves on a live screen.
"""
import atexit
import io
import json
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

from bonsai import events, harness, machine, preflight, task, ui  # noqa: E402
from bonsai.models import PROFILES  # noqa: E402
from bonsai.plan import Plan, Task  # noqa: E402
from bonsai.session import status_line  # noqa: E402
from bonsai.summary import session_line, session_summary  # noqa: E402

GB = 2**30
READ = 3                   # the session to read, T2: its first test run fails
BLUE, LINE, YELLOW = "#89b4fa", "#45475a", "#f9e2af"
PROFILE = PROFILES["bonsai"]["fast"]


def printed(call, *args) -> list[str]:
    out = io.StringIO()
    with redirect_stdout(out):
        call(*args)
    return out.getvalue().split("\n")[:-1]


class Run:
    """What `bonsai task` printed: (session, minutes since the start, line) for every line at `width` columns."""

    def __init__(self, width: int):
        os.environ["COLUMNS"] = str(width)
        self.lines: list[tuple[int, float, str]] = []
        self.tokens: list[list[tuple[float, int]]] = []       # each session's (minute, context)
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
                self.add(n, start + seconds / 60, view.lines(ev))
        stats.add_memory(int(record["peak_wired_gb"] * GB), int(record["min_available_gb"] * GB), 0, "normal", 0)
        ended = datetime.combine(datetime.now(), (begun + timedelta(seconds=record["seconds"])).time())
        self.add(n, self.end, [
            task.outcome_line(record["task"], "done", session_summary(record["seconds"], ended=ended),
                              record.get("next"), n, len(RECORDS)),      # `ended` today: other days show the weekday
            *ui.wrap(f"    {session_line(stats, WINDOW)}")])
        self.tokens.append(tokens)


    def reading(self) -> tuple[int, int]:
        """The part of a session to read: from its last status line to the first thought of the next."""
        lines = [(n, ui.strip_ansi(line).strip()) for n, _, line in self.lines]
        start = max(i for i, (n, line) in enumerate(lines) if n == READ and line.startswith("⏱"))
        end = next(i for i, (n, line) in enumerate(lines) if n == READ + 1 and line.startswith("∴"))
        return start, end + 1


def run_svg(run: Run) -> str:
    """The recording: lines scroll through a window, fast except for the part to read. The clock in
    the title bar shows how much time has really passed."""
    cols, rows, command = 80, 30, "bonsai task @goal.md"
    lines = [(0, 0.0, f"{ui.accent('$')} {ui.bold(command)}"), (0, 0.0, "")] + run.lines
    while not lines[-1][2]:
        lines.pop()
    slow = range(*(i + 2 for i in run.reading()))
    last = len(RECORDS) + 1

    now, typing = 1.4, 1.2                        # seconds; the command is typed first
    shown = [(0.0, 1, 0.0)]                       # (when, lines printed so far, minute of the run)
    minute, i = 0.0, 1
    while i < len(lines):
        session = lines[i][0]
        step = 1 if i in slow or session in (0, last) else min(3, slow.start - i if i < slow.start else 3)
        while step > 1 and lines[min(i + step, len(lines)) - 1][0] == last:
            step -= 1
        i = min(i + step, len(lines))
        minute = max(minute, lines[i - 1][1])
        shown.append((now, i, minute))
        now += (0.32 if i in slow else 0.06 if session else 0.12) + (2.0 if i < len(lines) and lines[i][0] > session == 0 else 0)
    total = now + 12

    def steps(name: str, values: list[tuple[float, float]]) -> str:
        """Keyframes that move a group up or down to each value at its time."""
        out, before = [], None
        for when, value in values:
            if value != before:
                out.append(f"{100 * when / total:.2f}%{{transform:translateY({value:g}px)}}")
                before = value
        return f"@keyframes {name}{{{''.join(out)}100%{{transform:translateY({before:g}px)}}}}"

    top, width = BAR + PAD / 2, PAD * 2 + cols * CW
    end = -(len(lines) - rows) * LH
    minutes = sorted({int(m) for _, _, m in shown})
    css = [f".a{{animation-duration:{total:.1f}s;animation-iteration-count:infinite;animation-timing-function:step-end}}",
           steps("scroll", [(when, -max(0, n - rows) * LH) for when, n, _ in shown]),
           steps("cover", [(when, min(n, rows) * LH) for when, n, _ in shown]),
           steps("clock", [(when, -minutes.index(int(m)) * BAR) for when, _, m in shown]),
           f"@keyframes type{{0%{{transform:none;animation-timing-function:steps({len(command)},end)}}"
           f"{100 * typing / total:.2f}%,100%{{transform:translateX({len(command) * CW:.1f}px);opacity:0}}}}",
           "@media print,(prefers-reduced-motion:reduce){.a{animation:none}"
           f"#scroll{{transform:translateY({end:g}px)}}#cover,#type{{display:none}}"
           f"#clock{{transform:translateY({-(len(minutes) - 1) * BAR}px)}}}}"]
    body = "".join(line_svg(parse_line(line), top + i * LH)[0] for i, (_, _, line) in enumerate(lines))
    clock = "".join(f'<text x="{width - PAD:.0f}" y="{BAR / 2 + 4 + i * BAR:g}" text-anchor="end" font-size="12" '
                    f'fill="{FG}">{m // 60}h{m % 60:02d}m</text>' for i, m in enumerate(minutes))
    height = BAR + PAD + rows * LH
    return frame(width, height, "bonsai task", (
        f'<clipPath id="w"><rect y="{top:g}" width="{width:g}" height="{rows * LH}"/></clipPath>'
        f'<clipPath id="b"><rect width="{width:g}" height="{BAR}"/></clipPath>'
        f'<g clip-path="url(#w)"><g id="scroll" class="a" style="animation-name:scroll">{body}</g>'
        f'<rect id="cover" class="a" style="animation-name:cover" y="{top:g}" width="{width:g}" height="{height}" fill="{BG}"/>'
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


def main(out: Path) -> None:
    run, wide = Run(80), Run(108)
    start, end = wide.reading()
    for name, svg in (("run", run_svg(run)), ("context", context_svg(run)),
                      ("session", static_svg([line for _, _, line in wide.lines[start:end]], "bonsai task", 108)),
                      ("task-end", static_svg(wide.final, "bonsai task", 108))):
        (out / f"{name}.svg").write_text(svg, encoding="utf-8")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
