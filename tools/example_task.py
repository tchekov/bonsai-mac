#!/usr/bin/env python3
"""Print an example of `bonsai task` output for the README animation: a recorded
session (recorded.py) from ten minutes in, without its closing message, and the start of the next."""
from datetime import datetime, timedelta

from recorded import RECORDS, RUN, WINDOW

from bonsai import events, machine
from bonsai.plan import Task
from bonsai.session import status_line
from bonsai.summary import session_line, session_summary
from bonsai.task import outcome_line, task_header

GB = 2**30
N = 3                      # the session: T2, whose first test run fails


def header(n: int) -> str:
    record = RECORDS[n - 1]
    return task_header(Task(record["task"], record["title"], "in_progress", "small", 8, {}), n)


def main() -> None:
    record, view, stats = RECORDS[N - 1], events.View("/project"), events.Stats()
    print(header(N))
    shown = False
    for line in (RUN / f"logs/iter-{N:02d}.jsonl").read_text().splitlines():
        ev = events.parse(line)
        if ev["type"] == "session_end":
            break
        stats.add(ev)
        if ev["type"] == "status":          # printed again, as the log has it in an older format
            memory = machine.Memory(wired=int(10.2 * GB), free=int(2.1 * GB), swap_used=0, pressure="normal")
            print(status_line(600, stats, WINDOW, memory))
            shown = True
        elif shown and not (stats.steps == record["steps"] - 1 and ev["type"] in ("reasoning", "text")):
            for text in view.lines(ev):
                print(text)
    stats.add_memory(int(record["peak_wired_gb"] * GB), int(record["min_available_gb"] * GB), 0, "normal", 0)
    ended = datetime.fromisoformat(record["started"]) + timedelta(seconds=record["seconds"])
    ended = datetime.combine(datetime.now(), ended.time())       # an older session shows its weekday
    print(outcome_line(record["task"], "done", session_summary(record["seconds"], ended=ended), record["next"],
                       N, len(RECORDS)))
    print(f"    {session_line(stats, WINDOW)}\n")
    print(header(N + 1))
    first = next(ev for ev in map(events.parse, (RUN / f"logs/iter-{N + 1:02d}.jsonl").open())
                 if ev["type"] == "reasoning")
    print(*events.View("/project").lines(first), sep="\n")


if __name__ == "__main__":
    main()
