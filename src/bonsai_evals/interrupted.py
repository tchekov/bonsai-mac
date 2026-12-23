"""Continuing a suite's run that was interrupted: by Ctrl-C, a crash, a restart or an empty battery.

A suite's run writes what its result depends on (setup) to run.json as "continue" and keeps
it there until the run has really ended. While it is there and no process works on the run,
the run is waiting: its working copy, plan and agent session stay as they are, its hidden
checks haven't run (they write into the working copy, where the agent could read them), and
the suite's next start goes on with it instead of starting the problem again.

- Task loop: the plan carries it. The task that was cut off gets a fresh session, told that
  the last one was interrupted (task.RESUME_NOTE), and the loop's counts go on (rules.Progress).
- Single session: Pi reopens the same conversation (harness.saved_session), less the answer
  or command it was in.

The time limit counts the time the run was working, not the pause. A run whose setup changed
in between starts over: its two halves would answer different questions.
"""
from __future__ import annotations

import hashlib
import json
import time
from dataclasses import asdict
from datetime import datetime
from pathlib import Path

from bonsai import config as cfg
from bonsai import events, ui
from bonsai.harness import saved_session
from bonsai.plan import Plan
from bonsai.session import log_event
from bonsai.task import record_iteration
from .collection import _write_info, effective_info, read_info, run_path

KEY = "continue"
VERSIONS = ("bonsai", "pi", "llama_server", "macos")     # noted when they change in between

CONTINUE = (f"{events.RUNNER_NOTE} This session was interrupted and goes on now. Your file edits are kept; "
            "an answer or a command you were in the middle of was cut off. Look at the current files where "
            "you aren't sure, then continue the task from where you stopped.")


def setup(prompt: str, spec: dict, target) -> dict:
    """What a run's result depends on, as short hashes by name: the name says what changed."""
    def short(text: str) -> str:
        return hashlib.sha256(text.encode()).hexdigest()[:12]
    rules = "".join(p.read_text() for p in sorted(cfg.package_data("").glob("*.md")))
    model = json.dumps(asdict(target.profile), sort_keys=True, default=str) if target.profile else target.name
    now = {"prompt": short(prompt), "source": spec["commit"], "worker prompt": short(rules),
           "profile" if target.profile else "model": short(model)}
    if spec.get("local_ports"):
        now["local ports"] = short(json.dumps(spec["local_ports"]))
    return now


def changed(rdir: Path, now: dict) -> list[str]:
    """What of a waiting run's setup is different now."""
    before = read_info(rdir).get(KEY) or {}
    return [name for name in {**before, **now} if before.get(name) != now.get(name)]


def waiting(info: dict) -> bool:
    """Was this run interrupted, and can it still go on? `info` as effective_info gives it."""
    return bool(info.get(KEY)) and info.get("status") == "interrupted"


def latest(root: Path, attempts: list) -> Path | None:
    """The newest of a suite line's unfinished attempts [(run id, info)] that can go on. Read
    again from disk: an earlier line may have finished it since the suite was read."""
    for rid, _ in sorted(attempts, key=lambda a: a[0], reverse=True):
        rdir = run_path(root, rid)
        try:
            if waiting(effective_info(rdir)) and (rdir / "repo" / ".git").is_dir():
                return rdir
        except (OSError, ValueError):
            continue
    return None


def _live_logs(rdir: Path, info: dict) -> Path:
    """Where the run's sessions write: a task loop's logs are in the working copy until it ends."""
    return rdir / "repo" / ".bonsai" / "logs" if info.get("mode") == "multi" else rdir / "logs"


def time_used(rdir: Path) -> float:
    """Seconds the run has worked so far. After a crash nobody wrote them down: then until
    its logs last grew (they get a line a minute at least)."""
    info = read_info(rdir)
    used = float(info.get("seconds") or 0)
    if info.get("status") != "running":
        return used
    began = datetime.fromisoformat((info.get("continued") or [{}])[-1].get("at") or info["started"]).timestamp()
    grew = max((p.lstat().st_mtime for p in _live_logs(rdir, info).glob("*.jsonl")), default=began)
    return used + max(0.0, grew - began)


def reopen(rdir: Path, fresh: dict, used: float) -> dict:
    """run.json's content for a run that goes on: as it started, plus this interruption.
    `fresh`: what a new run would record now."""
    info = read_info(rdir)
    _record_cut_off(rdir, info)
    gap = {"after": round(used), "at": fresh["started"]}
    if info.get("finished"):
        gap["stopped"] = info["finished"]
    versions = {k: [info.get(k), fresh.get(k)] for k in VERSIONS if info.get(k) != fresh.get(k)}
    if versions:
        gap["versions"] = versions
    for key in ("finished", "stop_reason", "metrics"):
        info.pop(key, None)
    info.update(status="running", pid=fresh["pid"], max_minutes=fresh["max_minutes"], seconds=round(used),
                continued=[*(info.get("continued") or []), gap])
    return info


def _record_cut_off(rdir: Path, info: dict) -> None:
    """A session that a crash cut off has a log but no record in iterations.jsonl: count it
    from the log, or the run would lose its tokens and tool calls."""
    logs = _live_logs(rdir, info)
    paths = sorted(p for p in logs.glob("iter-*.jsonl") if not p.is_symlink())
    if not paths:
        return
    n = int(paths[-1].stem.split("-")[1])
    parts: list[list[dict]] = []        # the log of a reopened single session holds several
    for ev in events.read_log(paths[-1])[0]:
        if ev.get("type") == "session_meta":
            parts.append([])
        if parts:
            parts[-1].append(ev)
    try:
        records = [json.loads(x) for x in (logs / "iterations.jsonl").read_text().splitlines() if x.strip()]
    except (OSError, ValueError):
        records = []
    if len(parts) <= sum(1 for r in records if r.get("n") == n):
        return
    stats = events.Stats()
    for ev in parts[-1]:
        stats.add(ev)
    stamps = [ev["timestamp"] for ev in parts[-1] if isinstance(ev.get("timestamp"), (int, float))]
    task = "single" if info.get("mode") == "single" else stats.label.split(" ")[0]
    record = {"n": n, "task": task, "model": info.get("model"), "profile": info.get("profile"),
              "started": time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime(min(stamps, default=0) / 1000)),
              "seconds": round((max(stamps, default=0) - min(stamps, default=0)) / 1000, 1),
              "rc": None, "interrupted": True, **stats.as_dict()}
    if info.get("mode") == "multi":
        record_iteration(Plan(rdir / "repo"), record)
        return
    with open(logs / "iterations.jsonl", "a") as fh:
        fh.write(json.dumps(record) + "\n")


def goal(repo: Path, prompt: str) -> str:
    """The goal for run_task: none when there is a plan to go on with (interrupted before the
    model was loaded, there is none yet)."""
    return "" if Plan(repo).exists() else prompt


def message(repo: Path, prompt: str, log: Path) -> str:
    """A single session's prompt: a note (also in its log) when Pi reopens the conversation, which
    has the prompt already."""
    if not saved_session(repo):
        return prompt
    log_event(log, {"type": "status", "timestamp": int(time.time() * 1000),
                    "text": "bonsai told the agent: " + CONTINUE})
    return CONTINUE


def close(rdir: Path) -> None:
    """The run won't go on (`bonsai eval report <run>` scores it as it is)."""
    info = effective_info(rdir)
    if waiting(info):
        ui.info("this run was interrupted; it is checked as it is now, and its suite can't continue it any more")
        info.pop(KEY)
        _write_info(rdir, info)


def give_up(rdir: Path) -> None:
    """The run's suite starts the problem over, so this run waits for nothing any more."""
    info = effective_info(rdir)
    info.pop(KEY, None)
    _write_info(rdir, info)


def report_lines(info: dict) -> list[str]:
    """For report.md: each interruption, and what else was different afterwards."""
    lines = []
    for gap in info.get("continued") or []:
        text = f"- interrupted after {ui.duration(gap['after'])}"
        text += f" ({gap['stopped'].replace('T', ' ')})" if gap.get("stopped") else ""
        text += f", continued {gap['at'].replace('T', ' ')}; the pause doesn't count"
        for name, (old, new) in (gap.get("versions") or {}).items():
            text += f"; {name.replace('_', '-')} {old} → {new}"
        lines.append(text)
    if waiting(info):
        lines.append("- waiting: its suite continues it, and the checks run once it has ended")
    return lines
