"""After a run: collect it (finalize: commit what's left, export the patch, logs and plan
without machine-specific paths), run its checks and write its report.md (runpage.py)."""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

from bonsai import harness, ui
from bonsai.plan import Plan, PlanError, read_text_safe
from bonsai.secretscan import scan_tree
from bonsai.summary import power_totals, session_result
from . import collection, interrupted, runpage, scoring
from .checks import hidden_access, score
from .collection import (NOISE_PATHSPEC, _write_info, effective_info, git, is_allowed,
                         load_problem, release_to_git, require_clean_git, scrub, scrub_personal)
from .timing import disturbed_text, run_stats, undisturbed


def session_records(rdir: Path) -> list[dict]:
    """One record per session of a run (logs/iterations.jsonl)."""
    recs = []
    try:
        for line in (rdir / "logs" / "iterations.jsonl").read_text().splitlines():
            try:
                recs.append(json.loads(line))
            except ValueError:
                pass
    except OSError:
        pass
    return recs


def token_volume(rdir: Path) -> dict | None:
    """What a run sent and received, for cost estimates (None without session logs).

    prompt: prompt tokens over all requests, cached or not (every request resends the conversation)
    fresh:  the part no prompt cache could serve, at least: each session's largest context
    output: generated tokens, reasoning included
    """
    recs = session_records(rdir)
    prompt = sum((r.get("input_tokens") or 0) + (r.get("cache_read_tokens") or 0) for r in recs)
    if not prompt:
        return None
    return {"prompt": prompt,
            "fresh": min(prompt, sum(r.get("peak_context") or 0 for r in recs)),
            "output": sum(r.get("output_tokens") or 0 for r in recs)}


def metrics(rdir: Path) -> dict:
    recs = undisturbed(rdir, session_records(rdir))
    tasks_done = None
    try:
        state = json.loads((rdir / "plan" / "state.json").read_text())
        d, t = Plan.counts(state)
        tasks_done = f"{d}/{t}"
    except (OSError, ValueError):
        pass
    return {
        "sessions": len(recs),
        # A session the runner ended on purpose (task done, context nearly full, midnight)
        # exits non-zero too; only the others failed.
        "failed_sessions": sum(1 for r in recs if session_result(r) == "failed"),
        "seconds": round(sum(r.get("seconds", 0) for r in recs)),
        "tools": sum(r.get("tools", 0) for r in recs),
        "tool_errors": sum(r.get("tool_errors", 0) for r in recs),
        "input_tokens": sum(r.get("input_tokens", 0) for r in recs),
        "cache_read_tokens": sum(r.get("cache_read_tokens") or 0 for r in recs),
        "output_tokens": sum(r.get("output_tokens", 0) for r in recs),
        "cost": round(sum(r.get("cost") or 0 for r in recs), 2),
        "peak_context": max((r.get("peak_context", 0) for r in recs), default=0),
        "compactions": sum(r.get("compactions", 0) for r in recs),
        "first_compaction": next(({"session": r.get("n", i + 1), **r["first_compaction"]}
                                  for i, r in enumerate(recs) if r.get("first_compaction")), None),
        "context_full": sum(1 for r in recs if r.get("context_full")),
        "startup_seconds": round(sum(r.get("first_step_s") or 0 for r in recs)),
        "tasks_done": tasks_done,
        **_speed_and_memory(recs),
        **run_stats(rdir),
    }


def _speed_and_memory(recs: list[dict]) -> dict:
    """Average generation speed and memory peaks over sessions (absent in older runs)."""
    speeds = [r["avg_tok_per_s"] for r in recs if r.get("avg_tok_per_s")]
    wired = [r["peak_wired_gb"] for r in recs if r.get("peak_wired_gb")]
    avail = [r["min_available_gb"] for r in recs if r.get("min_available_gb") is not None]
    order = {"normal": 1, "warn": 2, "critical": 3}
    pressures = [r["memory_pressure"] for r in recs if r.get("memory_pressure")]
    return {
        "avg_tok_per_s": round(sum(speeds) / len(speeds), 2) if speeds else None,
        "peak_wired_gb": max(wired) if wired else None,
        "min_available_gb": min(avail) if avail else None,
        "swap_growth_gb": max((r.get("swap_growth_gb") or 0 for r in recs), default=0) if wired else None,
        "memory_pressure": max(pressures, key=lambda p: order.get(p, 0)) if pressures else None,
        "peak_swap_gb": _peak(recs, "peak_swap_gb"),
        "peak_server_footprint_gb": _peak(recs, "peak_server_footprint_gb"),
        **dict(zip(("peak_power_w", "avg_power_w", "energy_wh"), power_totals(recs))),
    }


def _peak(recs: list[dict], key: str) -> float | None:
    values = [r[key] for r in recs if r.get(key) is not None]
    return max(values) if values else None


def write_page(rdir: Path, info: dict) -> None:
    """Write report.md from what the run saved (runpage.py)."""
    collection.write_page(rdir / "report.md", runpage.render(info, undisturbed(rdir, session_records(rdir))))


def recount_disturbed(rdir: Path, info: dict) -> None:
    """Count an ended run's numbers again if the Mac was swapping or slept and they don't say so: runs
    recorded before 30 December 2026 counted that in the speeds."""
    said = disturbed_text(info.get("metrics") or {})
    if not said and disturbed_text(run_stats(rdir)) and session_records(rdir):
        info["metrics"] = metrics(rdir)
        _write_info(rdir, {**collection.read_info(rdir), "metrics": info["metrics"]})


def note_checks(root: Path, info: dict, before: list[dict] | None) -> None:
    """Keep in info["checked"] which checks scored the run: their version, fingerprint and date.
    `before`: the results so far. If other checks made them, "before" keeps their score too, so
    that a page can say what the run had by the checks it started with."""
    last = info.get("checked") or {"problems": info.get("problems"), "id": info.get("checks_id")}
    legacy = collection.LEGACY_DIR in collection.problem_dir(root, info["problem"]).relative_to(root).parts
    now = {"problems": info.get("problems") if legacy else collection.problems_version(root) or None,
           "id": collection.checks_fingerprint(root, info["problem"]),
           "at": datetime.now().isoformat(timespec="seconds")}
    if last["id"]:
        changed = last["id"] != now["id"]
    else:           # up to 0.8.0 a run doesn't say; another score needs an explanation too
        changed = (last["problems"] != now["problems"]
                   or bool(before) and scoring.text(before) != scoring.text(info["checks"]))
    if changed:
        now["before"] = {"problems": last["problems"], "id": last["id"], "result": scoring.text(before) if before else None}
    elif last.get("before"):
        now["before"] = last["before"]
    info["checked"] = now


def report(rdir: Path, root: Path, unsafe: bool = False) -> int:
    info = effective_info(rdir)
    repo = rdir / "repo"
    if repo.is_dir() and not interrupted.waiting(info):
        if info.get("baseline"):
            require_clean_git(repo)
            export_changes(rdir, repo, info)
        before = info.get("checks")
        score(rdir, root, info, unsafe)
        note_checks(root, info, before)
        info.pop("pid", None)           # only a run that is going on, or being checked, has one
    _, spec = load_problem(root, info["problem"])
    allowed = spec.get("allowed_files")
    outside = [f for f in info.get("changed_files", []) if allowed and not is_allowed(f, allowed)]
    info["outside_allowed"] = outside
    findings = [f for f in scan_tree(rdir) if f["file"] not in ("run.json", "report.md")]
    info["secret_findings"] = findings
    access = hidden_access(rdir, root, info["problem"])
    info["hidden_access"] = access
    _write_info(rdir, info)

    if session_records(rdir):      # recount: older runs stored fewer (or miscounted) metrics
        info["metrics"] = metrics(rdir)
        _write_info(rdir, info)
    m = info.get("metrics") or {}
    checks = info.get("checks") or []
    seconds = info.get("seconds") or m.get("seconds")
    write_page(rdir, info)

    if ui.Screen.active is None:        # else a suite's view shows the result, and here only what is wrong
        ui.say("")
        color = "leaf" if scoring.full(checks) else "warn"
        result = scoring.text(checks).replace(" pass", " checks pass")
        ui.say(ui.rule(ui.style(f"{info['id']}", color, "bold"), ui.muted(result) if checks else ""))
        ui.kv([("status", info.get("status", "?") + (f" ({info['stop_reason']})" if info.get("stop_reason") else "")),
               ("time", (f"{ui.duration(seconds)} · " if seconds else "") + f"{m.get('sessions') or 0} session"
                        f"{'' if m.get('sessions') == 1 else 's'} · {m.get('compactions', 0)} compactions"),
               *ui.kv_items("changed", info.get("changed_files", []), pad=len("changed")),
               ("report", ui.home_path(rdir / "report.md"))])
    if runpage.scored_text(info):
        ui.warn(runpage.scored_text(info))
    if runpage.checks_text(info):
        ui.info(f"checks: {runpage.checks_text(info)}")
    if outside:
        ui.warn(f"changed files outside the allowed set: {', '.join(outside)}")
    if access:
        ui.warn(f"the agent may have seen the hidden checks or other runs ({len(access)} tool call(s)); "
                "read them in report.md before you trust this result")
    if findings:
        ui.warn(f"possible secrets in {len(findings)} place(s) of this run's artifacts; "
                "look at them in report.md before you publish it")
    ui.say("")
    return 0 if scoring.full(checks) else 1


FINAL_REF = "refs/bonsai/final"      # in the working copy: the run's last state, as it was before the checks


def finalize(rdir: Path, root: Path, unsafe: bool = False) -> None:
    """Commit leftovers, export patch + logs + plan, run checks, write report.md. A run that
    waits to be continued (interrupted.py) only gets its logs and plan exported and a report
    without checks: its working copy and sessions stay as they are."""
    info = effective_info(rdir)
    waits = interrupted.waiting(info)
    repo = rdir / "repo"
    if repo.is_dir():
        require_clean_git(repo)
        with ui.Spinner("collecting results") as sp:
            # Once: after that, what is new in the working copy is what the checks left there
            if not waits and not git(repo, "rev-parse", "-q", "--verify", FINAL_REF, check=False):
                git(repo, "add", "-A", check=False)
                git(repo, "commit", "-q", "-m", "eval: final working tree", check=False)
                git(repo, "update-ref", FINAL_REF, "HEAD", check=False)
            changed = export_changes(rdir, repo, info)
            # Logs and plan from a multi-session run live inside the repo. A single run writes
            # its logs to rdir/logs, and with Pi its working copy has a .bonsai/ folder too
            # (Pi's settings and sessions), so that folder doesn't tell the two apart.
            _collect_plan(repo, rdir)
            for p in (rdir / "logs").glob("*"):
                if p.is_file() and not p.is_symlink():
                    p.write_text(scrub(p.read_text(errors="replace"), repo))
            sp.update(text=f"{len(changed)} files changed")
    info["metrics"] = metrics(rdir)
    _write_info(rdir, info)
    if not waits:
        drop_sessions(rdir)
    report(rdir, root, unsafe)
    # Last, over every file the run wrote, whatever the harness or mode: `ls -l` output
    # in a log carries the user name, which no path replacement catches.
    if waits:
        scrub_personal([rdir])
    else:
        release_to_git(rdir)


def _collect_plan(repo: Path, rdir: Path) -> None:
    """Copy a run's logs and plan out of its working copy. These files get published, so a file
    behind a link the agent planted (`.bonsai/logs -> ~/.ssh`) is left out, with a warning."""
    bon = repo / ".bonsai"
    for source, dest, names_ in ((bon / "logs", rdir / "logs", None),
                                 (bon, rdir / "plan", ("state.json", "PLAN.md", "JOURNAL.jsonl", "CHECKS.md"))):
        for p in sorted(source.glob("*")):
            if not p.is_file() or (names_ and p.name not in names_):
                continue
            try:
                text = read_text_safe(p, repo)
            except PlanError as exc:
                ui.warn(f"not collected: {exc}")
                continue
            dest.mkdir(exist_ok=True)
            (dest / p.name).write_text(scrub(text, repo) if names_ else text)


def sessions_left(rdir: Path) -> list[str]:
    """The ids of the run's agent sessions that weren't deleted yet."""
    return [r["session_id"] for r in session_records(rdir) if r.get("session_id") and not r.get("session_deleted")]


def drop_sessions(rdir: Path) -> None:
    """Delete the run's agent sessions and Pi settings once its logs are collected: logs/ keeps
    everything that happened in them, and the run has ended."""
    harness.forget_project(rdir / "repo")
    deleted = {sid for sid in sessions_left(rdir) if harness.delete_session(rdir / "repo", sid)}
    if not deleted:
        return
    recs = [{**r, "session_deleted": True} if r.get("session_id") in deleted else r for r in session_records(rdir)]
    (rdir / "logs" / "iterations.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in recs))
    ui.ok(f"deleted the run's {len(deleted)} Pi session{'s' if len(deleted) != 1 else ''} "
          f"{ui.muted('(logs/ keeps them)')}")


def export_changes(rdir: Path, repo: Path, info: dict) -> list[str]:
    """Write changes.patch and commits.txt and set info["changed_files"], without build noise."""
    base = info["baseline"]
    pathspec = ["--", ".", *NOISE_PATHSPEC]
    patch = git(repo, "diff", base, "HEAD", *pathspec, check=False)
    (rdir / "changes.patch").write_text(scrub(patch, repo))
    log = git(repo, "log", "--reverse", "--format=%h %ad %s", "--date=format:%H:%M", "--stat",
              f"{base}..HEAD", *pathspec, check=False)
    (rdir / "commits.txt").write_text(scrub(log, repo))
    changed = [f for f in git(repo, "diff", "--name-only", base, "HEAD", *pathspec,
                              check=False).splitlines() if f]
    info["changed_files"] = changed
    return changed
