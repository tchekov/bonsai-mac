"""After a run: collect it (finalize: commit what's left, export the patch, logs and plan
without machine-specific paths) and report it (`bonsai eval report`: metrics, report.md)."""
from __future__ import annotations

import json
from pathlib import Path

from bonsai import ui
from . import interrupted, names, scoring
from bonsai.cloud import OPENROUTER
from bonsai.plan import Plan
from bonsai.proc import pid_alive
from bonsai.secretscan import scan_tree
from bonsai.summary import power_text, power_totals, session_result, session_table
from .checks import hidden_access, progress_stretch, score
from .collection import (NOISE_PATHSPEC, EvalError, NoSandbox, _write_info, effective_info, git, is_allowed,
                         load_problem, read_info, run_dirs, require_clean_git, resolve_run, scrub, scrub_personal)
from .timing import run_stats, time_lines

EARLY_SECS = 3 * 3600      # report.md of a longer run says how far it was by then: speed, next to the end result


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
    recs = session_records(rdir)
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


def _sessions_markdown(rdir: Path, window: int) -> list[str]:
    """A table of the sessions for report.md (from logs/iterations.jsonl)."""
    try:
        recs = [json.loads(x) for x in (rdir / "logs" / "iterations.jsonl").read_text().splitlines() if x.strip()]
    except (OSError, ValueError):
        return []
    if len(recs) < 2:
        return []
    head, rows = session_table(recs, window)
    out = ["", "## Sessions", "", "| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    out += ["| " + " | ".join(c.replace("|", "\\|") for c in row) + " |" for row in rows]
    return out


def _score_markdown(info: dict, checks: list[dict]) -> list[str]:
    """What the checks with a `kind` add up to, for report.md: the score, which state of the
    working copy it is about, and one row per milestone or requirement."""
    lines = [scored_text(info), ""] if scored_text(info) else []
    kind = scoring.kind(checks)
    if not kind:
        return lines
    lines += [f"**{scoring.text(checks)[:1].upper()}{scoring.text(checks)[1:]}**", ""]
    ours = scoring.counted(checks)
    if any(c.get("first") for c in ours) and (info.get("seconds") or 0) > EARLY_SECS:
        early = scoring.reached_within(checks, EARLY_SECS)
        lines += [f"After the first {ui.duration(EARLY_SECS)}: "
                  + (f"level {early}" if kind == "levels" else f"{early} of {len(ours)}") + ".", ""]
    if kind == "levels":
        steps = [f"level {n} at {ui.duration(s)}" for s, n in ours[0].get("first") or []]
        lines += [f"- {ours[0]['name']}: {ours[0].get('summary') or 'not measured'}"]
        lines += [f"- first reached: {', '.join(steps)}"] if steps else []
        return lines + [""]
    timed = any(c.get("first") for c in ours)
    lines += [f"| {'milestone' if kind == 'milestone' else 'critical requirement'} | reached | checks passed |"
              + (" first reached |" if timed else ""), "|---|---|---|" + ("---|" if timed else "")]
    for c in ours:
        found = scoring.cases(c)
        share = f"{found[0]}/{found[1]}" if found else c.get("summary") or "–"
        first = c.get("first")
        lines.append(f"| {c['name']} | {'yes' if c['passed'] else 'no'} | {share} |"
                     + (f" {ui.duration(first[0][0]) if first else '–'}"
                        f"{', lost later' if first and not c['passed'] else ''} |" if timed else ""))
    lines += ["", "*checks passed* is extra information: only a complete milestone counts."
              + (f" *first reached* is known to about {ui.duration(progress_stretch(info.get('seconds') or 0))}."
                 if timed else ""), ""] \
        if kind == "milestone" else [""]
    return lines


def scored_text(info: dict) -> str:
    """Which state was scored, when it wasn't a working final one."""
    scored = info.get("scored") or {"working": True}
    if scored["working"]:
        return ""
    if "copy" in scored:
        return (f"The final state doesn't work. Scored instead: the newest copy that does, from "
                f"{ui.duration(scored['copy'])} into the run. `changes.patch` shows the final state.")
    return "The final state doesn't work, nor does any copy made during the run. Scored: the final state."


def _first_compaction_text(fc: dict | None) -> str:
    if not fc:
        return ""
    when = f"{fc['minutes']:g} min, " if fc.get("minutes") is not None else ""
    return (f" (first in session {fc.get('session')} after {when}{fc.get('step')} steps and "
            f"{fc.get('tools')} tool calls, at {fc.get('context', 0):,} tokens of context)")


def report(rdir: Path, root: Path, unsafe: bool = False) -> int:
    info = effective_info(rdir)
    repo = rdir / "repo"
    if repo.is_dir() and not interrupted.waiting(info):
        if info.get("baseline"):
            require_clean_git(repo)
            export_changes(rdir, repo, info)
        score(rdir, root, info, unsafe)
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
    versions = ", ".join(x for x in (f"bonsai {info.get('bonsai')}" if info.get("bonsai") else "",
                                     f"kilo {info.get('kilo')}" if info.get("kilo") else "",
                                     f"pi {info.get('pi')}" if info.get("pi") else "",
                                     info.get("machine", "")) if x)
    lines = [
        f"# {info['id']}",
        "",
        f"- problem: `{info['problem']}` ({info.get('mode', '?')}-session)",
        (f"- model: {names.model_text(info)} (`{names.model_of(info)}`), profile `{names.profile_of(info)}` "
         if names.is_local(info) else f"- model: `{names.model_of(info)}` ")
        + "(" + (f"{info['context'] // 1024}K, " if info.get("context") else "")
        + (f"{info['kv']} KV, " if info.get("kv") else "")
        + f"variant {info.get('variant')})",
        f"- harness: {names.harness_of(info)}",
        f"- source: {info['repo']} @ `{info['commit']}`, problems v{names.problems_of(info)}",
        f"- status: **{info.get('status')}**" + (f" ({info['stop_reason']})" if info.get("stop_reason") else "")
        + (f", {ui.duration(seconds)} wall clock" if seconds else ""),
    ]
    if versions:
        lines.append(f"- {versions}")
    lines += interrupted.report_lines(info)
    if info.get("note"):
        lines += ["", f"> {info['note']}"]
    lines += ["", "## Checks", ""]
    if checks:
        lines += _score_markdown(info, checks)
        plain = [c for c in checks if not c.get("kind")]
        if plain:
            lines += ["| check | result | summary |", "|---|---|---|"]
        for c in plain:
            lines.append(f"| {c['name']} | {'pass' if c['passed'] else 'FAIL (exit %s)' % c['exit']} | "
                         f"{c.get('summary', '')} |")
    else:
        lines.append("Not checked yet: the run was interrupted." if interrupted.waiting(info) else
                     "Not checked (the working copy is not present).")
    lines += ["", "## Numbers", ""]
    if m.get("sessions"):
        lines += [
            f"- sessions: {m.get('sessions')} ({m.get('failed_sessions', 0)} failed); "
            f"tasks done: {m.get('tasks_done') or 'n/a'}",
            f"- tool calls: {m.get('tools')} ({m.get('tool_errors', 0)} errors)",
            f"- tokens processed: {m.get('input_tokens', 0):,} in"
            + (f" (+{m['cache_read_tokens']:,} from cache)" if m.get("cache_read_tokens") else "")
            + f", {m.get('output_tokens', 0):,} out; peak context {m.get('peak_context', 0):,}",
            f"- compactions: {m.get('compactions', 0)}" + _first_compaction_text(m.get("first_compaction")),
        ]
        if m.get("cost"):
            lines.append(f"- cost: ${m['cost']:.2f}, {_cost_source(info)}")
        if info.get("mode") == "multi":
            lines.append(f"- sessions ended at full context: {m.get('context_full', 0)}")
        if m.get("startup_seconds"):
            lines.append(f"- session start-up (until the first answer, mostly prefill of the agent's prompt): "
                         f"{ui.duration(m['startup_seconds'])} in total, "
                         f"{ui.duration(m['startup_seconds'] / max(1, m['sessions']))} per session")
        if m.get("avg_tok_per_s"):
            lines.append(f"- generation speed: {m['avg_tok_per_s']:.1f} tokens/s on average")
        lines += time_lines(m)
        if m.get("peak_wired_gb"):
            mem = f"- memory: wired peak {m['peak_wired_gb']:.1f} GB"
            if m.get("min_available_gb") is not None:
                mem += f", available at least {m['min_available_gb']:.1f} GB"
            mem += f", swap +{m.get('swap_growth_gb') or 0:.1f} GB"
            if m.get("peak_swap_gb") is not None:
                mem += f" (peak {m['peak_swap_gb']:.1f} GB in use)"
            if m.get("peak_server_footprint_gb"):
                mem += f", model server footprint {m['peak_server_footprint_gb']:.1f} GB"
            if m.get("memory_pressure"):
                mem += f", worst pressure {m['memory_pressure']}"
            lines.append(mem)
        if m.get("peak_power_w"):
            lines.append("- power (the whole Mac): " + power_text(
                m["peak_power_w"], m.get("avg_power_w"), m.get("energy_wh")).replace(" · ", ", "))
    else:
        lines.append("- no session logs were recorded for this run")
    lines.append(f"- files changed: {', '.join(info.get('changed_files', [])) or 'none'}")
    if outside:
        lines.append(f"- **outside the allowed files:** {', '.join(outside)}")
    lines += _sessions_markdown(rdir, info.get("context") or 0)
    if access:
        lines += ["", "## ⚠ Possible access to hidden checks", "",
                  "The agent's tool calls touched the problem's hidden checks, reference solution or other",
                  "runs. The result may not be a fair measurement:", ""]
        lines += [f"- {a['session']}: `{a['tool']}` {a['call']} ({a['where']} mentions `{a['marker']}`)"
                  for a in access[:30]]
    if findings:
        lines += ["", "## ⚠ Possible secrets", "",
                  "Do not publish this run before checking these lines:", ""]
        lines += [f"- `{f['file']}` line {f['line']}: {f['kind']}" for f in findings]
    lines += ["", "Artifacts: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`.", ""]
    (rdir / "report.md").write_text("\n".join(lines))

    ui.say("")
    color = "leaf" if scoring.full(checks) else "warn"
    result = scoring.text(checks).replace(" pass", " checks pass")
    ui.say(ui.rule(ui.style(f"{info['id']}", color, "bold"), ui.muted(result) if checks else ""))
    ui.kv([("status", info.get("status", "?") + (f" ({info['stop_reason']})" if info.get("stop_reason") else "")),
           ("time", (f"{ui.duration(seconds)} · " if seconds else "") +
                    f"{m.get('sessions') or 0} session{'' if m.get('sessions') == 1 else 's'} · {m.get('compactions', 0)} compactions"),
           *ui.kv_items("changed", info.get("changed_files", []), pad=len("changed")),
           ("report", ui.home_path(rdir / "report.md"))])
    if scored_text(info):
        ui.warn(scored_text(info))
    if outside:
        ui.warn(f"changed files outside the allowed set: {', '.join(outside)}")
    if access:
        ui.warn(f"the agent touched hidden checks or other runs in {len(access)} tool call(s); "
                "see report.md before trusting this result")
    if findings:
        ui.warn(f"possible secrets in {len(findings)} place(s) of this run's artifacts; "
                "do not publish it before checking report.md")
    ui.say("")
    return 0 if scoring.full(checks) else 1


def unchecked(rdir: Path, info: dict) -> bool:
    """Has this run ended without its checks, though they can still run? (bonsai was stopped, or the
    Mac restarted, while they ran.)"""
    return "checks" not in info and (rdir / "repo" / ".git").is_dir()


def checking(rdir: Path, info: dict) -> bool:
    """Are this run's checks going on right now? Until they are done it keeps its process's pid."""
    pid = info.get("pid")
    return isinstance(pid, int) and pid_alive(pid, (rdir / "run.json").stat().st_mtime)


def report_cmd(root: Path, ref: str, unsafe: bool = False) -> int:
    return _report_one(root, resolve_run(root, ref), unsafe)


def _report_one(root: Path, rdir: Path, unsafe: bool = False) -> int:
    interrupted.close(rdir)
    info = effective_info(rdir)
    if (rdir / "repo").is_dir() and info.get("status") != "running":
        finalize(rdir, root, unsafe)
        return 0
    return report(rdir, root, unsafe)


def report_all(root: Path, force: bool = False, unsafe: bool = False) -> int:
    """`bonsai eval report` without a run: write report.md for every finished run that has none,
    or with `force` for every finished run. Runs still marked running are left alone.

    Returns 1 if a run could not be reported; failing checks are results, not errors."""
    runs = run_dirs(root)
    todo, have, running, waits, broken = [], [], [], [], []
    for rdir in runs:
        try:
            info = effective_info(rdir)
        except (OSError, ValueError) as exc:
            broken.append((rdir.name, f"run.json: {exc}"))
            continue
        if info.get("status") == "running":
            running.append(rdir.name)
        elif interrupted.waiting(info):     # its suite goes on with it; named, it is checked as it is
            waits.append(rdir.name)
        elif (rdir / "report.md").exists() and not (unchecked(rdir, info) or force):
            have.append(rdir.name)
        else:
            todo.append(rdir)
    if not runs:
        ui.hint("no runs yet: bonsai eval run <problem>")
        return 0
    done = passed = 0
    for i, rdir in enumerate(todo, 1):
        ui.title(f"{rdir.name}  {ui.muted(f'{i}/{len(todo)}')}")
        try:
            _report_one(root, rdir, unsafe)
            checks = read_info(rdir).get("checks") or []
        except NoSandbox as exc:
            ui.fail(str(exc))
            ui.hint("no run can be checked on this machine; stopped before the other runs")
            return 1
        except (OSError, ValueError, EvalError) as exc:
            ui.fail(f"{rdir.name}: {exc}")
            broken.append((rdir.name, str(exc)))
            continue
        done += 1
        passed += scoring.full(checks)
    ui.say("")
    if todo:
        ui.ok(f"reported {done} run{'' if done == 1 else 's'}"
              + (f", {passed} with every check passing" if done else ""))
    else:
        ui.ok("every finished run already has a report")
    if have:
        ui.hint(f"{len(have)} run{' has' if len(have) == 1 else 's have'} a report already; "
                "--force rewrites those too")
    for name in running:
        ui.hint(f"skipped {name}: still marked running; once it has ended: bonsai eval report {name}")
    for name in waits:
        ui.hint(f"skipped {name}: interrupted, its suite continues it; to check it as it is: bonsai eval report {name}")
    for name, why in broken:
        ui.warn(f"{name}: not reported ({why})")
    ui.say("")
    return 1 if broken else 0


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
            bon = repo / ".bonsai"
            if (bon / "logs").is_dir():
                (rdir / "logs").mkdir(exist_ok=True)
                for p in (bon / "logs").glob("*"):
                    if p.is_file() and not p.is_symlink():      # the agent's links point elsewhere
                        (rdir / "logs" / p.name).write_text(p.read_text(errors="replace"))
            if (bon / "state.json").is_file():
                (rdir / "plan").mkdir(exist_ok=True)
                for name in ("state.json", "PLAN.md", "JOURNAL.jsonl"):
                    if (bon / name).is_file() and not (bon / name).is_symlink():
                        (rdir / "plan" / name).write_text(scrub((bon / name).read_text(errors="replace"), repo))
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
    scrub_personal([rdir])


def _cost_source(info: dict) -> str:
    if names.harness_of(info) == "kilo":
        return "as Kilo priced the requests"
    if info.get("service") == OPENROUTER:
        return "as OpenRouter billed it"
    return "at the listed prices"


def drop_sessions(rdir: Path) -> None:
    """Delete the run's agent sessions once its logs are collected: logs/ keeps
    everything that happened in them, and the run has ended. A Pi run's
    settings folder goes too."""
    from bonsai import harness as harnesses
    try:
        if names.harness_of(read_info(rdir)) == "kilo":
            return      # an old run's: Kilo keeps its sessions in a list of its own
    except (OSError, ValueError):
        return
    harnesses.forget_project(rdir / "repo")
    sessions = _run_sessions(rdir)
    if not sessions:
        return
    h = harnesses.current()
    deleted = {sid for sid in sessions if h.delete_session(rdir / "repo", sid)}
    path = rdir / "logs" / "iterations.jsonl"
    if deleted and path.exists():
        recs = session_records(rdir)
        for r in recs:
            if r.get("session_id") in deleted:
                r["session_deleted"] = True
        path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in recs))
    if deleted:
        ui.ok(f"deleted the run's {len(deleted)} {h.title} session{'s' if len(deleted) != 1 else ''} "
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


def _run_sessions(rdir: Path) -> list[str]:
    return [r["session_id"] for r in session_records(rdir) if r.get("session_id") and not r.get("session_deleted")]
