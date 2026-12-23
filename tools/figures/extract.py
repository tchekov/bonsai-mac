#!/usr/bin/env python3
"""Flatten every eval run and benchmark into CSV tables for the figures.

    python3 tools/figures/extract.py              # writes build/figures/data/*.csv
    python3 tools/figures/extract.py --out DIR

Reads evals/runs (legacy/ too), evals/benches and the runs' logs; writes one table per
level, each row keyed by the run id (`run`):

  runs.csv           one row per run: setup, status, score on the hidden checks, metrics, the size
                     of its diff and what came before its first edit (see before_first_edit())
  decode.csv         generation speed by context depth (run.json's decode_by_context)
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
  memory.csv         the 60 s memory samples (logs/memory-NN.jsonl)
  benches.csv        one row per benchmark size (evals/benches)
  checks.csv         each result line of a hidden check (checks/*.txt): every FAIL, and
                     the `ok` lines where a check lists them; or each milestone, level or
                     requirement of a problem that has them; `label` is for sorting by hand
  tasks.csv          the tasks T0 planned (plan/state.json)

Records from before 0.7 name model and profile the old way; bonsai.evals.names reads
both, so every row says model (bonsai, qwen-35b), quant (Q2_0, PTQ1_0, …) and profile
(fast, long, …). A run's harness comes from its run.json (pass records before patch
0027 say kilo for every pass). Standard library only, like bonsai.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from bonsai.evals import names, scoring  # noqa: E402

SCORE = re.compile(r"(\d+) passed, (\d+) failed")
CAUGHT = re.compile(r"(\d+) of (\d+)")

RUN_FIELDS = [
    "run", "legacy", "date", "started", "finished", "suite", "suite_run", "problem", "mode",
    "harness", "model", "model_name", "quant", "profile", "setup", "context", "kv", "variant",
    "spec", "cpu_moe", "bonsai", "llama_server", "status", "stop_reason", "hours",
    "score_passed", "score_total", "score", "score_unit", "check_name", "check_summary", "all_checks_passed",
]
METRICS = [
    "sessions", "failed_sessions", "tasks_done", "steps", "requests", "tools", "tool_errors",
    "input_tokens", "cache_read_tokens", "output_tokens", "reasoning_chars", "reasoning_share",
    "budget_hits", "length_stops", "peak_context", "compactions", "context_full",
    "startup_seconds", "prefill_seconds", "prefill_tokens", "decode_seconds", "decode_tokens",
    "tool_seconds", "avg_tok_per_s", "peak_wired_gb", "min_available_gb", "swap_growth_gb",
    "peak_swap_gb", "peak_server_footprint_gb", "memory_pressure", "peak_power_w", "avg_power_w", "energy_wh",
]
SESSION_FIELDS = [
    "run", "n", "task", "title", "started", "seconds", "rc", "task_status", "plan_status",
    "next", "interrupted", "ended_early", "timed_out", "context_full", "replan", "nudged",
    "memory_full", "steps", "tools", "tool_errors", "context", "peak_context", "input_tokens",
    "cache_read_tokens", "output_tokens", "tok_per_s", "avg_tok_per_s", "first_step_s",
    "compactions", "peak_wired_gb", "min_available_gb", "peak_swap_gb", "swap_growth_gb",
    "peak_server_footprint_gb", "memory_pressure", "peak_power_w", "avg_power_w", "energy_wh", "files_edited",
]
STEP_FIELDS = [
    "run", "session", "step", "t", "context", "input", "output", "cache_read", "tok_per_s",
    "reasoning_chars", "text_chars", "tool_chars", "tools", "tool_errors", "commands", "finish",
]
MEMORY_FIELDS = [
    "run", "session", "s", "step", "context", "wired_gb", "available_gb", "swap_gb",
    "compressed_gb", "server_gb", "pressure", "power_w", "power_from",
]
BENCH_FIELDS = [
    "bench", "legacy", "suite", "suite_run", "started", "model", "quant", "profile", "setup",
    "llama_server", "spec", "cpu_moe", "context", "kv", "ubatch", "target_tokens",
    "prompt_tokens", "prefill_tps", "decode_tps", "decode_tokens", "wall_s", "load_s",
    "peak_wired_gb", "min_free_gb", "swap_growth_gb", "peak_swap_gb", "peak_server_footprint_gb",
    "paged_in_gb", "pressure", "draft_tokens", "draft_accepted", "error", "idle_wired_gb",
]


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
    """(passed, total, unit) of a run. The unit is a check's kind (milestone, levels, critical;
    see bonsai.evals.scoring), or empty for hidden tests: those come from the check's summary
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


def run_dirs():
    base = ROOT / "evals" / "runs"
    for d in sorted(base.iterdir()):
        if d.name == "legacy":
            for dd in sorted(d.iterdir()):
                if (dd / "run.json").is_file():
                    yield dd, True
        elif (d / "run.json").is_file():
            yield d, False


def run_row(rdir: Path, legacy: bool, info: dict) -> dict:
    check = hidden_check(info)
    passed, total, unit = score(info)
    checks = info.get("checks") or []
    row = {
        "run": info.get("id") or rdir.name, "legacy": int(legacy),
        "date": (info.get("started") or "")[:10],
        "harness": info.get("harness") or "kilo",       # runs from before Pi recorded none
        "model": names.model_of(info), "model_name": names.model_name_of(info),
        "quant": names.quant_of(info), "profile": names.profile_of(info), "setup": names.setup(info),
        "hours": round((info.get("seconds") or 0) / 3600, 3),
        "score_passed": passed, "score_total": total, "score_unit": unit,
        "check_name": check.get("name") if check else "",
        "check_summary": (check.get("summary") or "") if check else "",
        "all_checks_passed": int(bool(checks) and all(c.get("passed") for c in checks)),
    }
    for key in ("started", "finished", "suite", "suite_run", "problem", "mode", "context", "kv",
                "variant", "spec", "cpu_moe", "bonsai", "llama_server", "status", "stop_reason"):
        row[key] = info.get(key)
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


def decode_rows(run_id: str, info: dict):
    for item in (info.get("metrics") or {}).get("decode_by_context") or []:
        if len(item) < 4:
            continue
        start, tokens, seconds, requests = item[:4]
        yield {"run": run_id, "context_from": start, "tokens": tokens, "seconds": seconds,
               "requests": requests, "tok_per_s": round(tokens / seconds, 3) if seconds else None}


def session_rows(run_id: str, logs: Path):
    for s in read_jsonl(logs / "iterations.jsonl"):
        row = {k: s.get(k) for k in SESSION_FIELDS}
        row["run"] = run_id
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
HEREDOC_START = re.compile(r"<<-?\s*['\"]?(\w+)['\"]?")


def _segments(command: str) -> list[str]:
    """The simple commands of a bash call: split at unquoted |, ||, &&, ;, & and newlines,
    with here-document bodies left out."""
    lines, end = [], None
    for line in (command or "").split("\n"):
        if end is not None:
            if line.strip() == end:
                end = None
            continue
        lines.append(line)
        m = HEREDOC_START.search(line)
        if m:
            end = m.group(1)
    out, cur, quote, escaped = [], [], "", False
    text = "\n".join(lines)
    for ch in text:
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


def call_rows(run_id: str, logs: Path) -> tuple[list[dict], list[dict]]:
    """The run's tool calls, and the test results among them. `t`: seconds since the run's
    first event."""
    calls, tests = [], []
    t0 = None
    for path in sorted(logs.glob("iter-*.jsonl")):
        m = re.match(r"iter-(\d+)\.jsonl$", path.name)
        if not m:
            continue
        n = 0
        for ev in read_jsonl(path):
            ts = ev.get("timestamp")
            if t0 is None and isinstance(ts, (int, float)):
                t0 = ts
            if ev.get("type") != "tool_use":
                continue
            part = ev.get("part") or {}
            t = round((ts - t0) / 1000, 1) if isinstance(ts, (int, float)) and t0 else None
            calls.append({"run": run_id, "session": int(m.group(1)), "n": n, "t": t, "kind": call_kind(part)})
            n += 1
            result = test_result(str((part.get("state") or {}).get("output") or ""))
            if result:
                tests.append({"run": run_id, "session": int(m.group(1)), "t": t, "passed": int(result[0]),
                              "tests": result[1]})
    return calls, tests


# What thinking-out-loud counts in the models' reasoning: the word or phrase, and how to find it
WORDS = {
    "wait": r"wait", "actually": r"actually", "hmm": r"hm+", "alright": r"alright", "no wait": r"no,? wait",
    "interesting": r"interesting", "hold on": r"hold on", "weird": r"weird(ly)?", "oh": r"oh", "ugh": r"ugh",
    "overkill": r"overkill", "overthinking": r"overthink(ing)?", "you know what?": r"you know what",
    "back and forth": r"back and forth", "confusing myself": r"confus(ing|ed) myself", "oops": r"oops",
    "damn": r"damn",
}


def word_rows(run_id: str, logs: Path) -> list[dict]:
    texts = [str((ev.get("part") or {}).get("text") or "") for path in sorted(logs.glob("iter-*.jsonl"))
             for ev in read_jsonl(path) if ev.get("type") == "reasoning"]
    rows = [{"run": run_id, "word": "", "count": sum(len(t.split()) for t in texts)}]
    for word, pattern in WORDS.items():
        rx = re.compile(rf"\b{pattern}\b", re.I)
        rows.append({"run": run_id, "word": word, "count": sum(len(rx.findall(t)) for t in texts)})
    return rows


# -- phases of the task loop --------------------------------------------------------------
PROMPT_TIME = re.compile(r"prompt eval time =\s*([\d.]+) ms /\s*(\d+) tokens")
DECODE_TIME = re.compile(r"  eval time =\s*([\d.]+) ms /\s*(\d+) tokens")
WRITES = re.compile(r"sed -i|perl -[a-z]*i|\bgit (checkout|stash|apply|restore)|open\([^)]*['\"][wa]['\"]|write_text|"
                    r"writeFileSync|\btee\b")
REDIRECT = re.compile(r"(?:^|[^0-9&<>=-])>{1,2}\s*([\w./\"-]+\.\w+\"?)(?=[\s&;|)]|$)")
HEREDOC = re.compile(r"(<<-?\s*['\"]?(\w+)['\"]?[^\n]*)\n.*?(?:\n\s*\2\b|\Z)", re.S)
QUOTED = re.compile(r"(?<!>)(?<!> )(['\"]).*?\1", re.S)
DONE = re.compile(r"bonsai\s+checkpoint.*--status[ =]+[\"']?done", re.S)


def server_requests(logs: Path) -> list[tuple[int, float, int, float]]:
    """(prompt tokens, seconds, output tokens, seconds) of each request in server.log."""
    try:
        lines = (logs / "server.log").read_text(errors="replace").splitlines()
    except OSError:
        return []
    out, prompt = [], None
    for line in lines:
        m = PROMPT_TIME.search(line)
        if m:
            prompt = (int(m.group(2)), float(m.group(1)) / 1000)
            continue
        m = DECODE_TIME.search(line)
        if m and prompt:
            out.append((*prompt, int(m.group(2)), float(m.group(1)) / 1000))
            prompt = None
    return out


def redirects(command: str) -> list[str]:
    """The files a command writes to with > or >>. Scripts and quoted text are skipped, where >
    means something else, and so is the > of <repo>, which stands for the project's folder in
    the published logs."""
    return REDIRECT.findall(QUOTED.sub(" ", HEREDOC.sub(r"\1", command.replace("<repo>/", ""))))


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


def phase_rows(run_id: str, rdir: Path, info: dict):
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
    requests, at = server_requests(logs), 0
    total: dict[str, list[float]] = {}
    for path in sorted(logs.glob("iter-*.jsonl")):
        m = re.match(r"iter-(\d+)\.jsonl$", path.name)
        if not m:
            continue
        steps, parts = [], []           # (reading, writing, the step's tool calls)
        for ev in read_jsonl(path):
            part = ev.get("part") or {}
            if ev.get("type") == "step_finish":
                tok = part.get("tokens") or {}
                wrote = int(tok.get("output") or 0) + int(tok.get("reasoning") or 0)
                took = (int(tok.get("input") or 0) / read_speed, wrote / write_speed)
                for i in range(at, min(at + 5, len(requests))):
                    if abs(requests[i][2] - wrote) <= 2 and abs(requests[i][0] - int(tok.get("input") or 0)) <= 2:
                        took, at = (requests[i][1], requests[i][3]), i + 1
                        break
                parts = []              # Pi reports a step's tool calls after its end
                steps.append((*took, parts))
            elif ev.get("type") == "tool_use":
                parts.append(part)
        task = tasks.get(int(m.group(1)))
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


def before_first_edit(logs: Path) -> dict:
    """What a run did before it first changed a file of the project, planning included: the tokens it
    wrote, with the step that made the change, and how often it opened a file, searched or ran a
    command. Empty for a run that changed nothing."""
    tokens = looks = 0
    for path in sorted(logs.glob("iter-*.jsonl")):
        for ev in read_jsonl(path):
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


def step_rows(run_id: str, logs: Path):
    """One row per step_finish. Reasoning, text and tool calls before it belong to its step
    (Kilo reports tool calls before the step's end), and so do tool calls reported after it
    until the next step starts (Pi reports them after). Counted as bonsai.events counts."""
    for path in sorted(logs.glob("iter-*.jsonl")):
        m = re.match(r"iter-(\d+)\.jsonl$", path.name)
        if not m:
            continue
        session = int(m.group(1))
        t0 = None
        step = None
        pending = _fresh()
        n = 0
        for ev in read_jsonl(path):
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
                    "t": round((ts - t0) / 1000, 1) if isinstance(ts, (int, float)) and t0 else None,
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
            step = None


def memory_rows(run_id: str, logs: Path):
    for path in sorted(logs.glob("memory-*.jsonl")):
        m = re.match(r"memory-(\d+)\.jsonl$", path.name)
        if not m:
            continue
        for s in read_jsonl(path):
            yield {"run": run_id, "session": int(m.group(1)), "s": s.get("s"), "step": s.get("step"),
                   "context": s.get("context"), "wired_gb": s.get("wired_gb"),
                   "available_gb": s.get("available_gb"), "swap_gb": s.get("swap_gb"),
                   "compressed_gb": s.get("compressed_gb"), "server_gb": s.get("server_gb"),
                   "pressure": s.get("pressure"), "power_w": s.get("power_w"),
                   "power_from": s.get("power_from")}


CHECK_LINE = re.compile(r"^(ok|FAIL)\b:?\s+(?:(visible|inferred|safety|hygiene)\s+)?(.*)$")


def check_rows(run_id: str, rdir: Path, info: dict):
    """Each result line of a hidden check: every FAIL line, and the `ok` lines of checks
    that list them (ledger-import-vague, with its group: visible, inferred, ...). In a problem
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


def task_rows(run_id: str, rdir: Path):
    state = read_json(rdir / "plan" / "state.json") or {}
    for t in state.get("tasks") or []:
        if isinstance(t, dict):
            yield {"run": run_id, "task": t.get("id"), "title": t.get("title"), "status": t.get("status"),
                   "effort": t.get("effort"), "estimate_pct": t.get("estimate_pct"),
                   "files": len(t.get("files") or [])}


def bench_rows():
    base = ROOT / "evals" / "benches"
    for path in sorted(base.rglob("*.json")):
        info = read_json(path)
        if info is None:
            continue
        info.setdefault("kind", "bench")
        legacy = int("legacy" in path.relative_to(base).parts[:1])
        for r in info.get("results") or []:
            if not isinstance(r, dict):
                continue
            rec = dict(info, profile=r.get("profile") or info.get("profile"))
            row = {k: r.get(k) for k in BENCH_FIELDS}
            row.update({"bench": path.stem, "legacy": legacy, "suite": info.get("suite"),
                        "suite_run": info.get("suite_run"), "started": info.get("started"),
                        "model": names.model_of(rec), "quant": names.quant_of(rec),
                        "profile": names.profile_of(rec), "setup": names.setup(rec),
                        "llama_server": info.get("llama_server"), "idle_wired_gb": info.get("idle_wired_gb"),
                        "spec": r.get("spec") or info.get("spec"),
                        "cpu_moe": r.get("cpu_moe") if r.get("cpu_moe") is not None else info.get("cpu_moe")})
            yield row


def write(out: Path, name: str, fields: list[str], rows) -> int:
    path = out / f"{name}.csv"
    n = 0
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        for row in rows:
            w.writerow(row)
            n += 1
    return n


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, default=ROOT / "build" / "figures" / "data")
    a = ap.parse_args(argv)
    a.out.mkdir(parents=True, exist_ok=True)

    runs, decode, sessions, steps, memory, failed, tasks = [], [], [], [], [], [], []
    calls, tests, words, phases = [], [], [], []
    for rdir, legacy in run_dirs():
        info = read_json(rdir / "run.json")
        if info is None:
            continue
        row = run_row(rdir, legacy, info)
        rid = row["run"]
        row.update(diff_size(rdir), **before_first_edit(rdir / "logs"))
        runs.append(row)
        decode.extend(decode_rows(rid, info))
        logs = rdir / "logs"
        sessions.extend(session_rows(rid, logs))
        steps.extend(step_rows(rid, logs))
        memory.extend(memory_rows(rid, logs))
        run_calls, run_tests = call_rows(rid, logs)
        calls.extend(run_calls)
        tests.extend(run_tests)
        words.extend(word_rows(rid, logs))
        if info.get("mode") == "multi" and row["harness"] == "pi":
            phases.extend(phase_rows(rid, rdir, info))
        failed.extend(check_rows(rid, rdir, info))
        tasks.extend(task_rows(rid, rdir))
    fill_totals(runs)

    counts = {
        "runs": write(a.out, "runs", RUN_FIELDS + METRICS + ["diff_lines", "diff_chars", "tokens_before_edit", "looks_before_edit"], runs),
        "decode": write(a.out, "decode", ["run", "context_from", "tokens", "seconds", "requests", "tok_per_s"],
                        decode),
        "sessions": write(a.out, "sessions", SESSION_FIELDS, sessions),
        "steps": write(a.out, "steps", STEP_FIELDS, steps),
        "calls": write(a.out, "calls", ["run", "session", "n", "t", "kind"], calls),
        "tests": write(a.out, "tests", ["run", "session", "t", "passed", "tests"], tests),
        "words": write(a.out, "words", ["run", "word", "count"], words),
        "phases": write(a.out, "phases", ["run", "phase", "reading", "writing"], phases),
        "memory": write(a.out, "memory", MEMORY_FIELDS, memory),
        "benches": write(a.out, "benches", BENCH_FIELDS, bench_rows()),
        "checks": write(a.out, "checks", ["run", "check_file", "result", "group", "check", "label"], failed),
        "tasks": write(a.out, "tasks", ["run", "task", "title", "status", "effort", "estimate_pct", "files"],
                       tasks),
    }
    try:
        shown = a.out.relative_to(ROOT)
    except ValueError:
        shown = a.out
    print(f"wrote {shown}/: " + ", ".join(f"{k} {v}" for k, v in counts.items()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
