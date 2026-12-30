"""A run's report.md, from what the run saved: run.json and the records of its sessions.

The outcome comes first, then what is missing and what to be careful about, then the tables.
Nothing is run or measured here, so the page of a finished run can be written again at any time,
without its working copy (suitereport.write_all)."""
from __future__ import annotations

import re
from datetime import datetime

from bonsai import ui
from bonsai.cloud import OPENROUTER
from bonsai.summary import TREND_HEAD, TREND_MAX_BARS, power_text, session_table, trend_rows
from . import interrupted, names, scoring
from .checks import progress_stretch
from .timing import disturbed_text, hours, time_rows


def cells(row: list) -> str:
    """One row of a Markdown table. A number stays on one line with its unit."""
    text = [str(c).replace("|", "\\|").replace("\n", " ") for c in row]
    return "| " + " | ".join(re.sub(r"(?<=\d) (?=(h|min|GB|t/s)\b)", "\u00a0", c) for c in text) + " |"


def table(head: list[str], rows: list[list], align: str = "") -> list[str]:
    """A Markdown table; `align` has an "r" for each column of numbers."""
    marks = ["---:" if align[i:i + 1] == "r" else "---" for i in range(len(head))]
    return [cells(head), cells(marks), *[cells(row) for row in rows]]


def _time(seconds: float) -> str:
    return hours(seconds) if seconds >= 60 else ui.duration(seconds)


def scored_text(info: dict) -> str:
    """Which state was scored, when it wasn't a working final one."""
    scored = info.get("scored") or {"working": True}
    if scored["working"]:
        return ""
    if "copy" in scored:
        return (f"The final state doesn't work. Scored instead: the newest copy that does, from "
                f"{ui.duration(scored['copy'])} into the run. `changes.patch` shows the final state.")
    return "The final state doesn't work, nor does any copy made during the run. Scored: the final state."


def checks_text(info: dict) -> str:
    """Which checks scored the run, if not the ones it started with (report.note_checks)."""
    checked = info.get("checked") or {}
    before = checked.get("before")
    if not before:
        return ""
    old, new = before["problems"] or "1.0", checked["problems"] or "1.0"
    day = datetime.fromisoformat(checked["at"])
    changed = " (changed since, under the same version)" if new == old and before["id"] else ""
    text = f"v{new}{changed}, run {'again ' if before['result'] else ''}on {day.day} {day:%B}"
    if not before["result"]:
        return text + ("" if changed else f"; the run started with v{old}")
    return f"{text}. {f'By the checks of v{old}' if new != old else 'Before'}: {before['result']}"


def ending(info: dict) -> str:
    """How the run ended, in one sentence."""
    status, reason = info.get("status"), info.get("stop_reason") or ""
    if status == "complete":
        return "The agent said it was finished."
    if status == "timeout":
        limit = info.get("max_minutes")
        return f"It reached its time limit{f' of {_time(limit * 60)}' if limit else ''}."
    if status == "stopped":
        return f"It was stopped: {reason}." if reason else "It was stopped before the agent said it was finished."
    if interrupted.waiting(info):
        return "It was interrupted, and its suite continues it. The checks run once it has ended."
    if status in ("failed", "interrupted", "running"):
        return {"failed": "It failed", "interrupted": "It was interrupted",
                "running": "It is still going on"}[status] + (f": {reason}." if reason else ".")
    return ""


def _outcome(info: dict, seconds: float) -> list[str]:
    checks = info.get("checks") or []
    result = scoring.words(checks) if checks else "Not checked" + (
        " yet" if interrupted.waiting(info) or info.get("status") == "running" else "")
    took = f" {'after' if scoring.kind(checks) in ('requirement', '') else 'in'} {_time(seconds)}" if seconds else ""
    lines = [f"**{result}{took}.** {ending(info)}", ""]
    notes = []
    if checks and scoring.kind(checks):
        if scoring.kind(checks) == "levels":
            notes.append(f"measured: {scoring.measured(scoring.counted(checks)[0]) or 'nothing'}")
        elif scoring.missing(checks):
            notes.append("missing: " + ", ".join(_missed(c) for c in scoring.missing(checks)))
        if seconds > scoring.EARLY_SECS and scoring.allowed_longer(info) and any(c.get("first") for c in scoring.counted(checks)):
            early, of = scoring.reached_within(checks, scoring.EARLY_SECS), scoring.reached(checks)[1]
            notes.append(f"after the first {scoring.EARLY_SECS // 3600} hours: "
                         + (scoring.text(info["early"]["checks"]) if info.get("early") else f"level {early}" if scoring.kind(checks) == "levels" else f"{early} of {of}"))
    lines += [f"- {n}" for n in notes] + [""] * bool(notes)
    warnings = [scored_text(info)] if scored_text(info) else []
    if info.get("hidden_access"):
        warnings.append("The agent may have seen the hidden checks or other runs, so the result may not be a fair "
                        "measurement: see [below](#possible-access-to-hidden-checks).")
    if info.get("secret_findings"):
        warnings.append("Don't publish this run before you have looked at the [possible secrets](#possible-secrets).")
    if info.get("outside_allowed"):
        warnings.append(f"The agent changed files outside the allowed ones: {', '.join(info['outside_allowed'])}.")
    for w in warnings:
        lines += [f"> ⚠ {w}", ""]
    if info.get("note"):
        lines += [f"> {info['note']}", ""]
    return lines


def _missed(check: dict) -> str:
    """"import (3 of 11 tests)", "drafts (lost later)"."""
    found = scoring.cases(check)
    bits = (["lost later"] if check.get("first") else []) + ([f"{found[0]} of {found[1]} tests"] if found else [])
    return check["name"] + (f" ({', '.join(bits)})" if bits else "")


def _setup(info: dict) -> list[str]:
    window = [f"{ui.ctx(info['context'])} window"] if info.get("context") else []
    kv = [f"{info['kv']} KV cache"] if info.get("kv") else []
    how = ", ".join(window + kv + [f"effort {info.get('variant')}"])
    mode = {"multi": "task loop (`multi`)", "single": "one session (`single`)"}.get(info.get("mode"), "?")
    agent = info.get("harness") or "?"
    versions = [f"bonsai {info['bonsai']}"] if info.get("bonsai") else []
    versions += [f"{agent} {info[agent]}"] if info.get(agent) else []
    versions += [x for x in (names.server_text(info), info.get("machine"), f"macOS {info['macos']}" if info.get("macos") else "") if x]
    lines = [f"- run: `{info['id']}`" + (f", from suite `{info['suite']}`" if info.get("suite") else ""),
             f"- model: {names.model_text(info)}" + (f", profile `{info.get('profile')}`" if info.get("local") else "")
             + f" ({how})",
             f"- mode: {mode}" + (", ends at a full context" if info.get("no_compact") else "")
             + (f", {info['sandbox']} sandbox" if info.get("sandbox") else ""),
             f"- problem: `{info['problem']}` v{info.get('problems', '1.0')}, from {info['repo']} @ `{info['commit']}`"]
    lines += [f"- checks: {checks_text(info)}"] if checks_text(info) else []
    return lines + ([f"- versions: {', '.join(versions)}"] if versions else []) + interrupted.report_lines(info)


def _checks(info: dict) -> list[str]:
    checks = info.get("checks") or []
    if not checks:
        return []
    lines, what = [], scoring.kind(checks)
    if what == "levels":
        steps = scoring.counted(checks)[0].get("first") or []
        if steps:
            lines += ["## Levels", "", *table(["level", "first reached"], [[n, ui.duration(s)] for s, n in steps], "rr"), ""]
    elif what:
        ours = scoring.counted(checks)
        timed = any(c.get("first") for c in ours)
        rows = []
        for c in ours:
            found, first = scoring.cases(c), c.get("first")
            rows.append([c["name"], "yes" if c.get("passed") else "no",
                         f"{found[0]}/{found[1]}" if found else c.get("summary") or "–"]
                        + ([(ui.duration(first[0][0]) if first else "–")
                            + (", lost later" if first and not c.get("passed") else "")] if timed else []))
        name = "milestone" if what == "milestone" else "requirement"
        lines += [f"## {'Milestones' if what == 'milestone' else 'Requirements'}", "",
                  *table([name, "reached" if what == "milestone" else "met", "tests"] + ["first reached"] * timed, rows), ""]
        if what == "milestone":
            lines += [("The percentage in the result weighs every milestone the same, and leaves out tests that "
                       "passed before the agent started." if scoring.share(checks) is not None else
                       "Only a complete milestone counts; *tests* shows how close the others came.")
                      + (" *First reached* is known to about "
                         f"{ui.duration(progress_stretch(info.get('seconds') or 0))}." if timed else ""), ""]
    guards = [c for c in checks if c.get("kind") == "guard"]
    if guards:
        lines += ["## What worked before", "", "It gives no points. When it breaks, the result is 0.", "",
                  *table(["guard", "still works", "tests"],
                         [[c["name"], "yes" if c.get("passed") else "**no**",
                           "{}/{}".format(*scoring.cases(c)) if scoring.cases(c) else c.get("summary") or "–"]
                          for c in guards]), ""]
    plain = [c for c in checks if not c.get("kind")]
    if plain:
        lines += ["## Other checks" if what else "## Checks", ""]
        lines += ["They don't count towards the result.", ""] if what else []
        lines += [*table(["check", "result", "summary"],
                         [[c["name"], "pass" if c.get("passed") else f"**fail** (exit {c.get('exit')})", c.get("summary", "")]
                          for c in plain]), ""]
    return lines


def _sessions(info: dict, records: list[dict]) -> list[str]:
    """The trends that `bonsai task` draws at its end, and a row per session."""
    if len(records) < 2:
        return []
    head, rows = session_table(records, info.get("context") or 0)
    keep = [i for i in range(len(head)) if any(row[i] for row in rows)]         # no swap: no column for it
    lines = ["## Sessions", ""]
    trends, bars = trend_rows(records, columns=TREND_MAX_BARS * 3) if len(records) >= 3 else ([], 0)
    if trends:
        lines += [("One bar per session" if bars >= len(records) else f"{len(records)} sessions in {bars} bars")
                  + ", oldest first. Each line has its own scale.", "",
                  *table(["", "over the run", *TREND_HEAD[2:]],
                         [[ui.strip_ansi(name), f"`{ui.strip_ansi(bar)}`", *nums] for name, bar, *nums in trends], "llrrr"), ""]
    if disturbed_text(info.get("metrics") or {}):
        lines += ["The speeds leave out the time in which the Mac was swapping because other programs needed memory, and "
                  "steps in which it slept. A session without a speed had no other time.", ""]
    return lines + [*table([head[i] for i in keep], [[row[i] for i in keep] for row in rows]), ""]


def _first_compaction(fc: dict | None) -> str:
    if not fc:
        return ""
    when = f"{fc['minutes']:g} min, " if fc.get("minutes") is not None else ""
    return (f", the first in session {fc.get('session')} after {when}{fc.get('step')} steps and "
            f"{fc.get('tools')} tool calls, at {ui.tokens(fc.get('context', 0))}")


def _numbers(info: dict) -> list[str]:
    m = info.get("metrics") or {}
    if not m.get("sessions"):
        return ["## Numbers", "", "No session was recorded.", ""]
    n = m["sessions"]
    rows = [("sessions", f"{n}" + (f", {m['failed_sessions']} failed" if m.get("failed_sessions") else "")
             + (f"; {m['tasks_done']} tasks done" if m.get("tasks_done") and info.get("mode") == "multi" else ""))]
    by_name = dict(time_rows(m))
    if "time" in by_name:
        rows.append(("time", by_name["time"]))
    if m.get("startup_seconds"):
        rows.append(("start-up", f"{ui.duration(m['startup_seconds'] / n)} per session until the first answer"))
    if "speed" in by_name:
        rows.append(("speed", by_name["speed"]))
    elif m.get("avg_tok_per_s"):
        rows.append(("speed", f"{m['avg_tok_per_s']:.1f} tokens/s on average"))
    rows.append(("tokens", f"{ui.tokens(m.get('output_tokens'))} written, {ui.tokens(m.get('input_tokens'))} read"
                 + (f" and {ui.tokens(m['cache_read_tokens'])} from the cache" if m.get("cache_read_tokens") else "")))
    full, squeezed = m.get("context_full", 0), m.get("compactions", 0)
    rows.append(("context", f"at most {ui.tokens(m.get('peak_context'))}"
                 + (f" of {ui.ctx(info['context'])}" if info.get("context") else "")
                 + (f"; full in {full} session{'s' if full != 1 else ''}" if info.get("mode") == "multi" else "")
                 + (f"; compacted {squeezed}×{_first_compaction(m.get('first_compaction'))}" if squeezed else "")))
    if "thinking" in by_name:
        rows.append(("thinking", by_name["thinking"]))
    rows.append(("tool calls", f"{m.get('tools', 0)}, {m.get('tool_errors', 0)} failed"))
    if m.get("peak_wired_gb"):
        rows.append(("memory", ", ".join(filter(None, [
            f"wired at most {m['peak_wired_gb']:.1f} GB",
            f"available at least {m['min_available_gb']:.1f} GB" if m.get("min_available_gb") is not None else "",
            f"swap +{m.get('swap_growth_gb') or 0:.1f} GB"
            + (f" (at most {m['peak_swap_gb']:.1f} GB)" if m.get("peak_swap_gb") is not None else ""),
            f"model server {m['peak_server_footprint_gb']:.1f} GB" if m.get("peak_server_footprint_gb") else "",
            f"worst pressure {m['memory_pressure']}" if m.get("memory_pressure") else ""]))))
    if m.get("peak_power_w"):
        rows.append(("power, whole Mac", power_text(m["peak_power_w"], m.get("avg_power_w"), m.get("energy_wh"))
                     .replace(" · ", ", ")))
    if m.get("cost"):
        how = "as OpenRouter billed it" if info.get("service") == OPENROUTER else "at the listed prices"
        rows.append(("cost", f"${m['cost']:.2f}" + (f", {how}" if info.get("service") else "")))
    return ["## Numbers", "", *table(["what", "numbers"], rows), ""]


def _findings(info: dict) -> list[str]:
    lines = []
    if info.get("hidden_access"):
        lines += ["## Possible access to hidden checks", "",
                  "These tool calls touched the problem's hidden checks, its reference solution or other runs:", ""]
        lines += [f"- {a['session']}: `{a['tool']}` {a['call']} ({a['where']} mentions `{a['marker']}`)"
                  for a in info["hidden_access"][:30]] + [""]
    if info.get("secret_findings"):
        lines += ["## Possible secrets", ""]
        lines += [f"- `{f['file']}` line {f['line']}: {f['kind']}" for f in info["secret_findings"]] + [""]
    return lines


def render(info: dict, records: list[dict]) -> str:
    """The Markdown of report.md. `info` as effective_info gives it, `records` one per session."""
    seconds = info.get("seconds") or (info.get("metrics") or {}).get("seconds") or 0
    changed = info.get("changed_files") or []
    return "\n".join([
        f"# {info['problem']} · {names.setup(info)}", "",
        *_outcome(info, seconds), *_setup(info), "", *_checks(info), *_sessions(info, records), *_numbers(info),
        *_findings(info),
        "## Files", "",
        f"- changed by the agent: {', '.join(changed) or 'none'}",
        "- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`", ""])
