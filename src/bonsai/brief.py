"""What a session needs to know about the plan, written by the runner into its first message.

Until December 2026 every session read state.json, PLAN.md and the end of the journal itself.
That was the largest thing it read: 5.7-7.0K tokens in 45 runs with up to 19 tasks, against
2.9-4.4K of source code, with the goal in it twice. It grows with the plan. With 45 tasks and
a goal of 10 KB it would be about 25K of the 43K a session on `fast` has; the brief is about 6K.
"""
from __future__ import annotations

import json
import re

from .plan import Plan, Task, read_text_safe

NOTES_CHARS = 4000      # PLAN.md's notes; the largest in 67 plans had 3.6K
RESULT_CHARS = 400      # of one checkpoint's result
TITLE_CHARS = 140       # of another task's title
CHECKPOINTS = 5         # the newest ones in the journal
POINTS_CHARS = 4000     # of the goal check's open points

_SECTION = re.compile(r"(?ms)^## ([^\n]*)\n(.*?)(?=^## |\Z)")
_KNOWN = re.compile(r"(tasks|policy|goal)\s*([(:].*)?$", re.I)     # but not "Goal check"
_PLACEHOLDER = re.compile(r"(?m)^- (\(T0: derive these from the goal\)|[\w ]+: \(none\))\n?")


def _cut(text, limit: int) -> str:
    text = " ".join(str(text or "").split())
    return text if len(text) <= limit else text[:limit - 1].rstrip() + "…"


def _list(value) -> str:
    return ", ".join(str(v) for v in value) if isinstance(value, list) else str(value or "")


def notes(plan_md: str) -> str:
    """PLAN.md without what the brief has already: the goal, the task list and the policy.

    Notes above the first heading go last, so that they are what gets cut. Three of 120 recorded
    plans have some, next to the goal; a goal the agent put in its own words isn't one."""
    top = re.split(r"(?m)^## ", plan_md, maxsplit=1)[0]
    top = re.sub(r"(?m)^Goal:\n(>.*\n?)+", "", top)              # as Plan.create quotes it
    top = re.sub(r"(?ms)^Goal:.*?(?=^Status:|\Z)", "", top)
    top = re.sub(r"(?m)^(# Plan\b|Status:|Next:).*\n*", "", top).strip()
    parts = []
    for title, body in _SECTION.findall(plan_md):
        body = _PLACEHOLDER.sub("", body).strip()
        if body and not _KNOWN.match(title.strip()):
            parts.append(f"### {title.strip()}\n{body}")
    if top:
        parts.append(f"### Other notes\n{top}")
    text = "\n\n".join(parts)
    if len(text) > NOTES_CHARS:
        text = text[:NOTES_CHARS].rsplit("\n", 1)[0] + "\n… (cut; the rest is in .bonsai/PLAN.md)"
    return text


def _task(task: Task) -> str:
    raw, progress = task.raw, task.progress
    rows = [("verify", raw.get("verify")), ("estimate", raw.get("estimate")), ("files", _list(raw.get("files"))),
            ("read", _list(raw.get("read_ranges") or raw.get("read_files"))),
            ("done so far", _list(progress.get("done"))), ("remaining", _list(progress.get("remaining"))),
            ("last command", progress.get("last_command")), ("its result", progress.get("result")),
            ("next step", task.next_action),
            *(("the user's answer", f"{a.get('answer')} (you had asked: {_cut(a.get('question'), RESULT_CHARS)})")
              for a in task.answers)]
    return "\n".join([f"{task.id} — {task.title}", *(f"- {k}: {v}" for k, v in rows if v)])


def _checkpoints(journal: str) -> str:
    rows = []
    for line in journal.splitlines()[-CHECKPOINTS:]:
        try:
            ev = json.loads(line)
        except ValueError:
            continue
        if not isinstance(ev, dict) or not ev.get("task_id"):       # "tasks_reopened" names none
            continue
        what = [f"next: {_cut(ev['next_action'], RESULT_CHARS)}" if ev.get("next_action") else "",
                _cut(ev.get("result"), RESULT_CHARS),
                f"files: {_cut(_list(ev['files_changed']), RESULT_CHARS)}" if ev.get("files_changed") else ""]
        rows.append(f"- {ev.get('task_id')} {ev.get('status')}: " + " · ".join(w for w in what if w))
    return "\n".join(rows)


def _open_points(plan: Plan, task: Task) -> str:
    """What a goal check that goes on still has to try."""
    points = plan.points() if task.is_goal_check else None
    if not points or not points.open:
        return ""
    rows, room = [], POINTS_CHARS
    for text in points.open:
        room -= len(text) + 7
        if room < 0:
            break
        rows.append(f"- [ ] {text}")
    if len(rows) < len(points.open):
        rows.append(f"… and {len(points.open) - len(rows)} more")
    return f"{len(points.open)} of {points.total} in .bonsai/CHECKS.md:\n" + "\n".join(rows)


def _read(path, project) -> str:
    try:
        return read_text_safe(path, project)
    except OSError:
        return ""


def brief(plan: Plan, state: dict, task: Task) -> str:
    """The goal, this task, the other tasks as one line each, PLAN.md's notes and the newest
    checkpoints, as the plan files have them now."""
    tasks = "\n".join(f"- {t.id} {t.status}: {_cut(t.title, TITLE_CHARS)}" + (" (this task)" if t.id == task.id else "")
                      for t in Plan.tasks(state))
    goal = str(state.get("goal") or "").strip()      # word for word; tagged, as it can have headings too
    parts = [("Goal", f"<goal>\n{goal}\n</goal>" if goal else ""), ("This task", _task(task)),
             ("Open points of the goal check", _open_points(plan, task)), ("All tasks", tasks),
             ("Notes in PLAN.md", notes(_read(plan.plan_path, plan.project))),
             ("Newest checkpoints", _checkpoints(_read(plan.journal_path, plan.project)))]
    return "\n\n".join(f"## {title}\n\n{body}" for title, body in parts if body)
