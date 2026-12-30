"""A session that was cut off: by Ctrl-C, the time limit, a crash or a restart.

Its conversation is still in Pi's session file, so the next start goes on in it (goes_on) and sends NOTE.
A note is a user message, so the server reads the conversation again, less the model's older reasoning
(--no-reasoning-preserve). That is still less work than finding the way back in: a new session on a task
that the one before hadn't finished took 10 to 12 steps to its first edit, 12 minutes for Qwen 35B, 19 for
Glimmer and 20 for Bonsai (medians of 33, 14 and 14 recorded sessions, most of them after a full context).

The task loop (task.py) and eval runs (bonsai_evals/interrupted.py) use it.
"""
from __future__ import annotations

import time
from pathlib import Path

from . import events, harness, rules, summary
from .plan import Plan, Task
from .session import log_event

NOTE = (f"{events.RUNNER_NOTE} This session was interrupted and goes on now. Your file edits are kept; "
        "an answer or a command you were in the middle of was cut off. Look at the current files where "
        "you aren't sure, then continue the task from where you stopped.")
# In the task loop the brief (brief.py) follows: the user may have edited the plan in between.
PLAN_NOW = " The code and the plan may have changed in the meantime. This is what the plan files say now:"


def lost_record(logs: Path) -> dict | None:
    """The record of a session that a crash cut off: it has a log, but nobody wrote its line in
    iterations.jsonl, so its tokens and tool calls are counted from the log."""
    paths = sorted(p for p in logs.glob("iter-*.jsonl") if p.is_file() and not p.is_symlink())
    if not paths:
        return None
    try:
        n = int(paths[-1].stem.split("-")[1])
    except ValueError:
        return None
    parts: list[list[dict]] = []        # a single eval session that was reopened has several in one log
    for ev in events.read_log(paths[-1])[0]:
        if ev.get("type") == "session_meta":
            parts.append([])
        if parts:
            parts[-1].append(ev)
    if len(parts) <= sum(1 for r in summary.read_records(logs) if r.get("n") == n):
        return None
    stats = events.Stats()
    for ev in parts[-1]:
        stats.add(ev)
    stamps = [ev["timestamp"] for ev in parts[-1] if isinstance(ev.get("timestamp"), (int, float))]
    task, _, title = stats.label.partition(" · ")
    return {"n": n, "task": task, "title": title, "model": parts[-1][0].get("model"),
            "profile": parts[-1][0].get("profile"),
            "started": time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime(min(stamps, default=0) / 1000)),
            "seconds": round((max(stamps, default=0) - min(stamps, default=0)) / 1000, 1),
            "rc": None, "interrupted": True, **stats.as_dict()}


def last_session(plan: Plan) -> dict | None:
    """The record of the plan's last session if it was cut off. One that was cut off before its first step
    is passed over: somebody who presses Ctrl-C twice still means the conversation before it. Not if the
    user had asked for a new one (`--fresh`)."""
    records = summary.read_records(plan.logs)
    lost = lost_record(plan.logs)
    last = None
    for r in reversed(records + ([lost] if lost else [])):
        if summary.session_result(r) not in ("interrupted", "time limit"):
            break
        if last is None or r.get("steps"):
            last = r
        if r.get("steps") or r.get("fresh"):
            break
    return last


def goes_on(plan: Plan, state: dict, task: Task, last: dict | None, model: str, limit: int) -> bool:
    """Is it worth reopening `last`, a session that was cut off, for `task`? Not for another task or
    model, with little room left before `limit` (ContextNudge would come at once), if the agent had
    finished, or if the code changed under an older plan (task.CODE_CHANGED)."""
    if not last or last.get("task") != task.id or last.get("model") != model or state.get("code_changed"):
        return False
    context = last.get("context")
    if not isinstance(context, int) or not 0 < context < limit * rules.NUDGE_SHARE:
        return False
    return not _finished(plan.logs, last.get("n")) and harness.can_reopen(plan.project, str(last.get("session_id") or ""))


def _finished(logs: Path, n) -> bool:
    """Did the agent end session `n` itself, with an answer that calls no tool?"""
    path = logs / f"iter-{n:02d}.jsonl" if isinstance(n, int) else logs
    if path.is_symlink() or not path.is_file():
        return True
    steps = [ev for ev in events.read_log(path)[0] if ev.get("type") == "step_finish"]
    return bool(steps) and (steps[-1].get("part") or {}).get("reason") == "stop"


def log_note(log: Path, root: Path | None = None) -> None:
    """The note in the session's log, for `bonsai watch` and for whoever reads it later."""
    log_event(log, {"type": "status", "timestamp": int(time.time() * 1000),
                    "text": "bonsai told the agent: " + NOTE}, root)
