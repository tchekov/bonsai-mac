#!/usr/bin/env python3
"""Flatten every eval run and benchmark into CSV tables for the figures.

    python3 tools/figures/extract.py
    python3 tools/figures/extract.py --out DIR

Without --out it writes build/figures/data/*.csv.

Reads evals/runs, evals/benches (the older ones in a folder of their own too) and the runs'
logs; writes one table per level, each row keyed by the run id (`run`):

  runs.csv           one row per run: setup, status, score on the hidden checks, metrics, the size
                     of its diff, what came before its first edit (see before_first_edit()) and
                     when it was at work (see stretches())
  sessions.csv       one row per session (logs/iterations.jsonl)
  steps.csv          one row per model step (logs/iter-NN.jsonl): context, tokens, tools,
                     characters of reasoning, text and tool arguments,
                     and `commands`, the programs each bash call ran (`make+tail;grep`: two
                     calls; see programs())
  calls.csv          one row per tool call: what it was for (see call_kind())
  tests.csv          every time the model ran the project's own tests: passed, and how many
  words.csv          how often each of WORDS comes up in a run's reasoning; the row
                     without a word has the number of all words
  phases.csv         a task-loop run's model time by phase (see phase_rows())
  benches.csv        one row per benchmark size (evals/benches)
  checks.csv         each result line of a hidden check (checks/*.txt): every FAIL, and
                     the `ok` lines where a check lists them; or each milestone, level or
                     requirement of a problem that has them; `label` is for sorting by hand
  milestones.csv     when a run first reached each milestone or level it still had at the end,
                     in hours of work (see milestone_rows())
  tasks.csv          the tasks T0 planned (plan/state.json)

Every row says model (bonsai, qwen-35b), quant (Q2_0, PTQ1_0, …) and profile (fast, long, …),
as the run or benchmark recorded them. Standard library only, like bonsai.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from bonsai_evals import names, scoring, timing  # noqa: E402

SCORE = re.compile(r"(\d+) passed, (\d+) failed")
METRICS = [
    "sessions", "failed_sessions", "tasks_done", "steps", "requests", "tools", "tool_errors",
    "input_tokens", "cache_read_tokens", "output_tokens", "reasoning_chars", "reasoning_share",
    "budget_hits", "length_stops", "peak_context", "compactions", "context_full",
    "startup_seconds", "prefill_seconds", "prefill_tokens", "decode_seconds", "decode_tokens",
    "tool_seconds", "avg_tok_per_s", "peak_wired_gb", "min_available_gb", "swap_growth_gb",
    "peak_swap_gb", "peak_server_footprint_gb", "memory_pressure", "peak_power_w", "avg_power_w", "energy_wh",
]
FIELDS = {      # each table's columns
    "runs": [
        "run", "date", "started", "finished", "stretches", "suite", "suite_run", "problem", "mode",
        "harness", "model", "model_name", "quant", "profile", "setup", "context", "kv", "variant",
        "spec", "cpu_moe", "bonsai", "llama_server", "status", "stop_reason", "hours",
        "score_passed", "score_total", "score", "score_unit", "check_name", "check_summary", "all_checks_passed",
        *METRICS, "diff_lines", "diff_chars", "tokens_before_edit", "looks_before_edit"],
    "sessions": [
        "run", "n", "task", "title", "started", "at", "seconds", "rc", "task_status", "plan_status",
        "next", "interrupted", "ended_early", "timed_out", "context_full", "replan", "nudged",
        "memory_full", "steps", "tools", "tool_errors", "context", "peak_context", "input_tokens",
        "cache_read_tokens", "output_tokens", "tok_per_s", "avg_tok_per_s", "first_step_s",
        "compactions", "peak_wired_gb", "min_available_gb", "peak_swap_gb", "swap_growth_gb",
        "peak_server_footprint_gb", "memory_pressure", "peak_power_w", "avg_power_w", "energy_wh", "files_edited"],
    "steps": [
        "run", "session", "step", "t", "context", "input", "output", "cache_read", "tok_per_s",
        "reasoning_chars", "text_chars", "tool_chars", "tools", "tool_errors", "commands", "finish"],
    "calls": ["run", "session", "kind"],
    "tests": ["run", "session", "t", "passed", "tests"],
    "words": ["run", "word", "count"],
    "phases": ["run", "phase", "reading", "writing"],
    "benches": [
        "bench", "suite", "suite_run", "started", "model", "quant", "profile", "setup",
        "llama_server", "spec", "cpu_moe", "context", "kv", "ubatch", "target_tokens",
        "prompt_tokens", "prefill_tps", "decode_tps", "decode_tokens", "wall_s", "load_s",
        "peak_wired_gb", "min_free_gb", "swap_growth_gb", "peak_swap_gb", "peak_server_footprint_gb",
        "paged_in_gb", "pressure", "draft_tokens", "draft_accepted", "error", "idle_wired_gb"],
    "checks": ["run", "check_file", "result", "group", "check", "label"],
    "milestones": ["run", "name", "at"],
    "tasks": ["run", "task", "title", "status", "estimate_pct", "files"],
}


def read_json(path: Path) -> dict | None:
    try:
        data = json.loads(path.read_text())
    except (OSError, ValueError):
        return None
    return data if isinstance(data, dict) else None


def read_jsonl(path: Path):
    try:
        lines = path.read_text().splitlines()
    except OSError:
        return
    for line in lines:
        try:
            item = json.loads(line)
        except ValueError:
            continue
        if isinstance(item, dict):
            yield item


def hidden_check(info: dict) -> dict | None:
    """The check the agent never saw: the one named "hidden …" (every problem has one)."""
    return next((c for c in info.get("checks") or [] if str(c.get("name", "")).startswith("hidden")), None)


def score(info: dict) -> tuple[int | None, int | None, str]:
    """(passed, total, unit) of a run. The unit is a check's kind (milestone, levels, requirement;
    see bonsai_evals.scoring), or empty for hidden tests: those come from the check's summary
    ("43 passed, 1 failed"). A check that didn't run ("FAIL: … do not link") counts 0 passed of
    an unknown total."""
    unit = scoring.kind(info.get("checks") or [])
    if unit:
        passed, total = scoring.reached(info["checks"])
        return passed, total or None, unit
    check = hidden_check(info)
    if check is None:
        return None, None, ""
    m = SCORE.search(check.get("summary") or "")
    if m:
        passed, failed = int(m.group(1)), int(m.group(2))
        return passed, passed + failed, ""
    return 0, None, ""


def run_dirs() -> list[Path]:
    """Every run's folder: those in runs/, and in runs/legacy/."""
    base = ROOT / "evals" / "runs"
    return [p.parent for p in sorted([*base.glob("*/run.json"), *base.glob("*/*/run.json")])]


def session_logs(logs: Path) -> list[tuple[int, list[dict]]]:
    """The events of each session, by its number."""
    return [(int(p.stem[5:]), list(read_jsonl(p))) for p in sorted(logs.glob("iter-*.jsonl")) if p.stem[5:].isdigit()]


def stretches(info: dict) -> list[tuple[str, float]]:
    """When the run was at work: (start, seconds), more than one if it was interrupted and went on later."""
    out, start, done = [], info.get("started") or "", 0
    for gap in info.get("continued") or []:
        out.append((start, gap["after"] - done))
        start, done = gap["at"], gap["after"]
    return [*out, (start, (info.get("seconds") or 0) - done)]


def worked(when: str, info: dict) -> float:
    """How many seconds a run had worked by then: its pauses don't count."""
    at, before, out = datetime.fromisoformat(when), 0.0, 0.0
    for start, secs in stretches(info):
        began = datetime.fromisoformat(start)
        if at < began:
            break
        out, before = before + (at - began).total_seconds(), before + secs
    return out


def since(first: float | None, event: dict) -> float | None:
    """Seconds from an event's timestamp `first` (in ms) to this event."""
    ts = event.get("timestamp")
    return round((ts - first) / 1000, 1) if first and isinstance(ts, (int, float)) else None


def run_row(rdir: Path, info: dict) -> dict:
    check = hidden_check(info)
    passed, total, unit = score(info)
    checks = info.get("checks") or []
    row = {
        "run": info.get("id") or rdir.name,
        "stretches": ";".join(f"{start}+{secs}" for start, secs in stretches(info)),
        "date": (info.get("started") or "")[:10],
        "setup": names.setup(info),
        "hours": round((info.get("seconds") or 0) / 3600, 3),
        "score_passed": passed, "score_total": total, "score_unit": unit,
        "check_name": check.get("name") if check else "",
        "check_summary": (check.get("summary") or "") if check else "",
        "all_checks_passed": int(bool(checks) and all(c.get("passed") for c in checks)),
    }
    for key in ("started", "finished", "suite", "suite_run", "problem", "mode", "harness", "model",
                "model_name", "quant", "profile", "context", "kv",
                "variant", "spec", "cpu_moe", "bonsai", "llama_server", "status", "stop_reason"):
        row[key] = info.get(key)
    row["model_name"] = info.get("model_name") or info.get("model")     # a cloud model has only its id
    row["spec"] = row["spec"] or info.get("server_args")     # since 0.8, flags of any kind
    metrics = info.get("metrics") or {}
    for key in METRICS:
        row[key] = metrics.get(key)
    return row


def fill_totals(rows: list[dict]) -> None:
    """A check that didn't run has no total: take the problem's from its other runs."""
    totals: dict[str, int] = {}
    for r in rows:
        if r["score_total"]:
            totals[r["problem"]] = max(totals.get(r["problem"], 0), r["score_total"])
    for r in rows:
        if r["score_passed"] is not None and not r["score_total"]:
            r["score_total"] = totals.get(r["problem"])
        if r["score_passed"] is not None and r["score_total"]:
            r["score"] = round(r["score_passed"] / r["score_total"], 4)


def session_rows(run_id: str, logs: Path, info: dict):
    """`at`: when the session began, in seconds the run had worked by then."""
    for s in timing.undisturbed(logs.parent, list(read_jsonl(logs / "iterations.jsonl"))):
        row = {k: s.get(k) for k in FIELDS["sessions"]}
        row.update(run=run_id, at=worked(s["started"], info) if s.get("started") else None)
        row["files_edited"] = len(s.get("files_edited") or [])
        yield row


def _fresh() -> dict:
    return {"reasoning_chars": 0, "text_chars": 0, "tool_chars": 0, "tools": "", "tool_errors": 0, "commands": ""}


SKIP = {    # builtins and syntax whose whole simple command runs no program: `cd src`, `for f in *.c`
    "cd", "export", "set", "source", ".", "true", "false", ":", "echo", "printf", "exit", "return", "local",
    "read", "unset", "shift", "wait", "trap", "alias", "for", "case", "in", "esac", "fi", "done", "}", "]", "]]",
    "[", "[[", "test", "pushd", "popd", "declare", "break", "continue",
}
PREFIX = {"if", "then", "else", "elif", "do", "while", "until", "!", "time", "{", "exec", "eval"}   # then a command
WRAPPERS = {"timeout", "xargs", "env", "nohup", "nice", "sudo", "stdbuf"}    # programs that run another
HEREDOC = re.compile(r"(<<-?\s*['\"]?(\w+)['\"]?[^\n]*)(?=\n).*?(?:\n\s*\2\b|\Z)", re.S)


def without_heredocs(command: str) -> str:
    """A command without the bodies of its here-documents, which are not shell."""
    return HEREDOC.sub(r"\1", command)


def _segments(command: str) -> list[str]:
    """The simple commands of a bash call: split at unquoted |, ||, &&, ;, & and newlines,
    with here-document bodies left out."""
    out, cur, quote, escaped = [], [], "", False
    for ch in without_heredocs(command or ""):
        if escaped or (ch == "\\" and quote != "'"):        # the character after a backslash means itself
            cur.append(ch)
            escaped = not escaped
        elif quote:
            cur.append(ch)
            if ch == quote:
                quote = ""
        elif ch in "'\"":
            quote = ch
            cur.append(ch)
        elif ch in "|;&\n()`":
            out.append("".join(cur))
            cur = []
        else:
            cur.append(ch)
    out.append("".join(cur))
    return [seg.strip() for seg in out if seg.strip()]


def programs(command: str) -> list[str]:
    """Every program a bash call ran, once each, in order: `cd src && make test | tail -5`
    -> make, tail; `timeout 60 make` -> timeout, make. Shell builtins and syntax (cd, echo,
    if, for ...) are not programs."""
    found = []
    for seg in _segments(command):
        words = [w for w in seg.split() if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*=.*", w)]
        while words:
            while words and words[0] in PREFIX:
                words = words[1:]
            if not words or words[0] in SKIP or words[0][0] in "-<>$0123456789'\"*":
                break
            name = words[0].rsplit("/", 1)[-1]
            if not re.fullmatch(r"[A-Za-z_][\w.+-]*", name):
                break
            if name not in found:
                found.append(name)
            if name not in WRAPPERS:
                break
            words = [w for w in words[1:] if not w.startswith("-") and not re.fullmatch(r"[\d.]+[smh]?", w)]
    return found


def tool_input(part: dict) -> dict:
    """A tool call's arguments as the model wrote them (bonsai's Pi events repeat `path` as `filePath`)."""
    args = dict((part.get("state") or {}).get("input") or {})
    if "path" in args:
        args.pop("filePath", None)
    return args


RUN_TESTS = re.compile(r"make test|make check|unittest|\./test\b|node --test|npm test")
SAVE = re.compile(r"bonsai (checkpoint|plan)")
OTHER_COMMAND = re.compile(r"cat\s*>+|<<|python3 -|gcc|clang|sqlite3|sed -i")
LOOK = re.compile(r"\b(cat|sed -n|head|tail|grep|ls|wc|awk|find|git (diff|status|log|show))\b")


def call_kind(part: dict) -> str:
    """What a tool call was for. A bash call that does several things counts as the first
    that fits: running tests, saving progress, writing or running something else, looking."""
    tool = part.get("tool") or "?"
    if tool in ("edit", "write"):
        return "change files"
    if tool in ("read", "grep", "list"):
        return "look at files"
    command = str(tool_input(part).get("command") or "")
    if RUN_TESTS.search(command):
        return "run tests"
    if SAVE.search(command):
        return "save progress"
    if LOOK.search(command) and not OTHER_COMMAND.search(command):
        return "look at files"
    return "other commands"


def test_result(output: str) -> tuple[bool, int] | None:
    """(all passed, how many passed or ran) from the output of parson's test program,
    Python's unittest or Node's test runner; None if it holds no result."""
    ok, bad = re.findall(r"Tests passed: (\d+)", output), re.findall(r"Tests failed: (\d+)", output)
    if not (ok and bad):
        ok, bad = re.findall(r"ℹ pass (\d+)", output), re.findall(r"ℹ fail (\d+)", output)
    if ok and bad:
        return int(bad[-1]) == 0, int(ok[-1])
    ran = re.findall(r"Ran (\d+) tests? in[^\n]*\n+(OK|FAILED)", output)
    if ran:
        return all(r[1] == "OK" for r in ran), int(ran[-1][0])
    return None


def call_rows(run_id: str, sessions: list[tuple[int, list[dict]]]) -> tuple[list[dict], list[dict]]:
    """The run's tool calls, and the test results among them. `t`: seconds since the session's first event."""
    calls, tests = [], []
    for session, events in sessions:
        t0 = next((ev["timestamp"] for ev in events if isinstance(ev.get("timestamp"), (int, float))), None)
        for ev in events:
            if ev.get("type") != "tool_use":
                continue
            part = ev.get("part") or {}
            calls.append({"run": run_id, "session": session, "kind": call_kind(part)})
            result = test_result(str((part.get("state") or {}).get("output") or ""))
            if result:
                tests.append({"run": run_id, "session": session, "t": since(t0, ev),
                              "passed": int(result[0]), "tests": result[1]})
    return calls, tests


# What thinking-out-loud counts in the models' reasoning: the word or phrase, and how to find it
WORDS = {
    "wait": r"wait", "actually": r"actually", "hmm": r"hm+", "alright": r"alright", "no wait": r"no,? wait",
    "interesting": r"interesting", "hold on": r"hold on", "weird": r"weird(ly)?", "oh": r"oh", "ugh": r"ugh",
    "overkill": r"overkill", "overthinking": r"overthink(ing)?", "you know what?": r"you know what",
    "back and forth": r"back and forth", "confusing myself": r"confus(ing|ed) myself", "oops": r"oops",
    "damn": r"damn",
}


def word_rows(run_id: str, sessions: list[tuple[int, list[dict]]]) -> list[dict]:
    text = "\n".join(str((ev.get("part") or {}).get("text") or "") for _, events in sessions
                     for ev in events if ev.get("type") == "reasoning").lower()
    return [{"run": run_id, "word": "", "count": len(text.split())},
            *({"run": run_id, "word": word, "count": len(re.findall(rf"\b{pattern}\b", text))}
              for word, pattern in WORDS.items())]


# -- phases of the task loop --------------------------------------------------------------
WRITES = re.compile(r"sed -i|perl -[a-z]*i|\bgit (checkout|stash|apply|restore)|open\([^)]*['\"][wa]['\"]|write_text|"
                    r"writeFileSync|\btee\b")
REDIRECT = re.compile(r"(?:^|[^0-9&<>=-])>{1,2}\s*([\w./\"-]+\.\w+\"?)(?=[\s&;|)]|$)")
QUOTED = re.compile(r"(?<!>)(?<!> )(['\"]).*?\1", re.S)
DONE = re.compile(r"bonsai\s+checkpoint.*--status[ =]+[\"']?done", re.S)


def redirects(command: str) -> list[str]:
    """The files a command writes to with > or >>. Scripts and quoted text are skipped, where >
    means something else, and so is the > of <repo>, which stands for the project's folder in
    the published logs."""
    return REDIRECT.findall(QUOTED.sub(" ", without_heredocs(command.replace("<repo>/", ""))))


def is_edit(part: dict) -> bool:
    """Did this call change a file of the project? Not the plan's files and nothing in tmp."""
    args = tool_input(part)
    if part.get("tool") in ("edit", "write"):
        path = str(args.get("path") or args.get("filePath") or "")
        return (part.get("state") or {}).get("status") == "completed" and ".bonsai/" not in path and "tmp" not in path
    command = str(args.get("command") or "") if part.get("tool") == "bash" else ""
    if ".bonsai" not in command and "tmp" not in command.lower() and WRITES.search(command):
        return True
    return any(".bonsai" not in f and "tmp" not in f.lower() for f in redirects(command))


def passes(part: dict, verify: str) -> bool:
    """Did this call run the task's verify command, or the last part of it, without an error?"""
    state = part.get("state") or {}
    if part.get("tool") != "bash" or verify in ("", "true") or state.get("status") != "completed":
        return False
    if (state.get("metadata") or {}).get("exit") not in (0, None):
        return False
    command = re.split(r"\S*bonsai\s+checkpoint", " ".join(str(tool_input(part).get("command") or "").split()))[0]
    last = [p.strip() for p in re.split(r"&&|;", verify) if p.strip()][-1:]
    return verify in command or any(len(p) > 6 and p in command for p in last)


def phase_rows(run_id: str, rdir: Path, info: dict, sessions: list[tuple[int, list[dict]]]):
    """A task-loop run's model time by phase: `reading` (prompts) and `writing` seconds. The
    phases of a task session are `before` its first edit, `work` from there until the task's
    verify command passes, `after` that, and `done` after the task was checked off; `planning`
    is all of T0, `no edit` a session that changed nothing. The step with the first edit counts
    as work. The seconds come from server.log, matched to the steps by their tokens; a step
    without a match gets the run's average speeds."""
    logs, metrics = rdir / "logs", info.get("metrics") or {}
    tasks = {s.get("n"): s.get("task") for s in read_jsonl(logs / "iterations.jsonl")}
    verify = {t.get("id"): " ".join(str(t.get("verify") or "").split())
              for t in (read_json(rdir / "plan" / "state.json") or {}).get("tasks") or [] if isinstance(t, dict)}
    read_speed = (metrics.get("prefill_tokens") or 0) / (metrics.get("prefill_seconds") or 1) or 100
    write_speed = metrics.get("avg_tok_per_s") or 10
    requests, at = timing.server_requests(logs / "server.log"), 0
    total: dict[str, list[float]] = {}
    for session, events in sessions:
        steps, parts = [], []           # (reading, writing, the step's tool calls)
        for ev in events:
            part = ev.get("part") or {}
            if ev.get("type") == "step_finish":
                tok = part.get("tokens") or {}
                read, wrote = int(tok.get("input") or 0), int(tok.get("output") or 0) + int(tok.get("reasoning") or 0)
                took = (read / read_speed, wrote / write_speed)
                for i, r in enumerate(requests[at:at + 5], at):
                    if abs(r.gen_tokens - wrote) <= 2 and abs(r.prompt_tokens - read) <= 2:
                        took, at = (r.prompt_s, r.gen_s), i + 1
                        break
                parts = []              # Pi reports a step's tool calls after its end
                steps.append((*took, parts))
            elif ev.get("type") == "tool_use":
                parts.append(part)
        task = tasks.get(session)
        if task == "T0":
            phase = "planning"
        else:
            phase = "before" if any(is_edit(p) for _, _, ps in steps for p in ps) else "no edit"
        for reading, writing, calls in steps:
            edits = phase == "before" and any(is_edit(p) for p in calls)
            spent = total.setdefault("work" if edits else phase, [0.0, 0.0])
            spent[0] += reading
            spent[1] += writing
            for p in calls:
                if phase == "before" and is_edit(p):
                    phase = "work"
                if phase == "work" and passes(p, verify.get(task, "")):
                    phase = "after"
                if phase in ("before", "work", "after") and DONE.search(str(tool_input(p).get("command") or "")):
                    phase = "done"
    for phase, (reading, writing) in total.items():
        yield {"run": run_id, "phase": phase, "reading": round(reading, 1), "writing": round(writing, 1)}


def before_first_edit(sessions: list[tuple[int, list[dict]]]) -> dict:
    """What a run did before it first changed a file of the project, planning included: the tokens it
    wrote, with the step that made the change, and how often it opened a file, searched or ran a
    command. Empty for a run that changed nothing."""
    tokens = looks = 0
    for _, events in sessions:
        for ev in events:
            part = ev.get("part") or {}
            if ev.get("type") == "step_finish":
                tok = part.get("tokens") or {}
                tokens += int(tok.get("output") or 0) + int(tok.get("reasoning") or 0)
            elif ev.get("type") == "tool_use":
                if is_edit(part):
                    return {"tokens_before_edit": tokens, "looks_before_edit": looks}
                args = tool_input(part)
                looks += (part.get("tool") in ("read", "grep", "find", "ls", "list", "glob", "bash")
                          and ".bonsai/" not in str(args.get("path") or args.get("filePath") or ""))
    return {"tokens_before_edit": None, "looks_before_edit": None}


def diff_size(rdir: Path) -> dict:
    """The lines a run's final diff adds, and their characters."""
    try:
        lines = (rdir / "changes.patch").read_text(errors="replace").splitlines()
    except OSError:
        lines = []
    added = [ln for ln in lines if ln.startswith("+") and not ln.startswith("+++")]
    return {"diff_lines": len(added), "diff_chars": sum(map(len, added))}


def step_rows(run_id: str, sessions: list[tuple[int, list[dict]]]):
    """One row per step_finish. Reasoning, text and tool calls before it belong to its step
    (Kilo reports tool calls before the step's end), and so do tool calls reported after it
    until the next step starts (Pi reports them after). Counted as bonsai.events counts."""
    for session, events in sessions:
        t0 = step = None
        pending = _fresh()
        n = 0
        for ev in events:
            kind = ev.get("type")
            ts = ev.get("timestamp")
            if t0 is None and isinstance(ts, (int, float)):
                t0 = ts
            part = ev.get("part") or {}
            if kind in ("reasoning", "text", "step_start"):
                if step is not None:
                    yield step
                    step = None
                if kind != "step_start":
                    pending[kind + "_chars"] += len(part.get("text") or "")
            elif kind == "step_finish":
                if step is not None:
                    yield step
                n += 1
                tok = part.get("tokens") or {}
                gen = (part.get("metrics") or {}).get("generation")
                step = {
                    "run": run_id, "session": session, "step": n,
                    "t": since(t0, ev),
                    "context": tok.get("total"), "input": tok.get("input"),
                    "output": int(tok.get("output") or 0) + int(tok.get("reasoning") or 0),
                    "cache_read": (tok.get("cache") or {}).get("read"),
                    "tok_per_s": round(gen, 2) if isinstance(gen, (int, float)) and gen > 0 else None,
                    "finish": part.get("reason") or "", **pending,
                }
                pending = _fresh()
            elif kind == "tool_use":
                state = part.get("state") or {}
                failed = state.get("status") == "error" or (state.get("metadata") or {}).get("exit") not in (None, 0)
                into = step if step is not None else pending
                into["tools"] = ";".join(filter(None, [into["tools"], part.get("tool") or "?"]))
                into["tool_errors"] += int(failed)
                into["tool_chars"] += len(json.dumps(tool_input(part), ensure_ascii=False))
                if part.get("tool") == "bash":
                    ran = "+".join(programs(str((state.get("input") or {}).get("command") or ""))) or "?"
                    into["commands"] = ";".join(filter(None, [into["commands"], ran]))
        if step is not None:
            yield step


CHECK_LINE = re.compile(r"^(ok|FAIL)\b:?\s+(?:(visible|inferred|safety|hygiene)\s+)?(.*)$")


def check_rows(run_id: str, rdir: Path, info: dict):
    """Each result line of a hidden check: every FAIL line, and the `ok` lines of checks
    that list them (ledger-import, with its group: visible, inferred, ...). In a problem
    whose checks have a kind: each milestone, level or requirement."""
    passed, total, unit = score(info)
    if unit:
        parts = ([(f"level {n}", n <= passed) for n in range(1, (total or 0) + 1)] if unit == "levels" else
                 [(c.get("name", ""), bool(c.get("passed"))) for c in scoring.counted(info["checks"])])
        for name, ok in parts:
            yield {"run": run_id, "check_file": unit, "result": "ok" if ok else "fail", "group": "", "check": name, "label": ""}
        return
    for path in sorted((rdir / "checks").glob("*.txt")):
        if not path.name.startswith("hidden"):
            continue
        for line in path.read_text(errors="replace").splitlines():
            m = CHECK_LINE.match(line.strip())
            if m:
                yield {"run": run_id, "check_file": path.name, "result": m.group(1).lower(),
                       "group": m.group(2) or "", "check": m.group(3)[:300], "label": ""}


def milestone_rows(run_id: str, info: dict):
    """The milestones or levels a run had at the end, and when it first reached each. The scorer
    looks at a copy of the project every 10 to 20 minutes, so that is how exact the times are. A
    level that was skipped counts as reached with the next one."""
    for c in info.get("checks") or []:
        first = c.get("first") or []
        if c.get("kind") == "milestone" and c.get("passed") and first:
            yield {"run": run_id, "name": c["name"], "at": round(first[0][0] / 3600, 2)}
        elif c.get("kind") == "levels":
            for n in range(1, scoring.level(c)[0] + 1):
                at = next((secs for secs, level in first if level >= n), None)
                if at is not None:
                    yield {"run": run_id, "name": f"level {n}", "at": round(at / 3600, 2)}


def task_rows(run_id: str, rdir: Path):
    state = read_json(rdir / "plan" / "state.json") or {}
    for t in state.get("tasks") or []:
        if isinstance(t, dict):
            yield {"run": run_id, "task": t.get("id"), "title": t.get("title"), "status": t.get("status"),
                   "estimate_pct": t.get("estimate_pct"),
                   "files": len(t.get("files") or [])}


def bench_rows():
    base = ROOT / "evals" / "benches"
    for path in sorted(base.rglob("*.json")):
        info = read_json(path)
        if info is None:
            continue
        for r in info.get("results") or []:
            if not isinstance(r, dict):
                continue
            row = {k: r.get(k) for k in FIELDS["benches"]}
            row.update({"bench": path.stem, "suite": info.get("suite"),
                        "suite_run": info.get("suite_run"), "started": info.get("started"),
                        "model": info.get("model"), "quant": info.get("quant"),
                        "profile": info.get("profile"), "setup": names.setup(info),
                        "llama_server": info.get("llama_server"), "idle_wired_gb": info.get("idle_wired_gb"),
                        "spec": r.get("spec") or info.get("spec") or info.get("server_args"),
                        "cpu_moe": r.get("cpu_moe") if r.get("cpu_moe") is not None else info.get("cpu_moe")})
            yield row


def write(out: Path, name: str, rows: list[dict]) -> None:
    with (out / f"{name}.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS[name], extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, default=ROOT / "build" / "figures" / "data")
    a = ap.parse_args(argv)
    a.out.mkdir(parents=True, exist_ok=True)

    tables: dict[str, list[dict]] = {name: [] for name in FIELDS}
    for rdir in run_dirs():
        info = read_json(rdir / "run.json")
        if info is None:
            continue
        row = run_row(rdir, info)
        rid, logs = row["run"], rdir / "logs"
        sessions = session_logs(logs)
        row.update(diff_size(rdir), **before_first_edit(sessions))
        calls, tests = call_rows(rid, sessions)
        for name, rows in {
            "runs": [row], "sessions": session_rows(rid, logs, info), "steps": step_rows(rid, sessions),
            "calls": calls, "tests": tests, "words": word_rows(rid, sessions),
            "phases": phase_rows(rid, rdir, info, sessions) if info.get("mode") == "multi" and row["harness"] == "pi" else (),
            "checks": check_rows(rid, rdir, info), "tasks": task_rows(rid, rdir), "milestones": milestone_rows(rid, info),
        }.items():
            tables[name].extend(rows)
    tables["benches"].extend(bench_rows())
    fill_totals(tables["runs"])

    for name, rows in tables.items():
        write(a.out, name, rows)
    try:
        shown = a.out.relative_to(ROOT)
    except ValueError:
        shown = a.out
    print(f"wrote {shown}/: " + ", ".join(f"{k} {len(v)}" for k, v in tables.items()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
