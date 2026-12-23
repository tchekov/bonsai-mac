"""What `bonsai eval` and `bonsai eval list` show: the collection, its problems, suites and runs,
and one suite with its lines and passes. Nothing here starts or writes anything. (One problem:
info.py.)
"""
from __future__ import annotations

import re
from pathlib import Path

from bonsai import bench, ui
from bonsai import config as cfg
from bonsai.clihelp import name_rows
from bonsai.config import Settings
from bonsai.models import MODELS
from . import costs, interrupted, names, scoring, suites
from .collection import (LEGACY_DIR, EvalError, effective_info, load_problem, problem_names, run_dirs, seconds,
                         short_ref)
from .suites import FIRST, Entry, Pass, Suite

PREFILL_TPS = 50    # for time estimates: cold prefill on an M1 Pro, slower past 60K tokens


# --------------------------------------------------------------------------
# The collection

def no_collection() -> None:
    """What to do when there is no evals/ folder (e.g. after installing with uv)."""
    ui.fail("no evals/ folder here or in a folder above")
    ui.hint("evals live next to your projects, not in the installed tool. The example problems and suites")
    ui.hint("are in the bonsai-mac repository:")
    ui.say(f"      {ui.accent(f'git clone {cfg.REPO_URL} && cd bonsai-mac && bonsai eval')}")
    ui.hint("or start your own collection in this folder: `bonsai eval new <name> --repo <git url>`")
    ui.hint("or point at one: `bonsai eval --evals DIR …`")


NEWEST = 12     # runs that `bonsai eval list` shows without --all


def list_runs(root: Path, settings: Settings, every: bool = False) -> int:
    """`bonsai eval list`, and `bonsai eval` alone: the problems, the suites with their latest
    pass, and the newest runs (`every`: all of them)."""
    problems = problem_names(root)
    ui.title(f"Evals  {ui.muted(ui.home_path(root))}")
    ui.heading("Problems")
    pad = max((len(p) for p in problems), default=0)
    for p in problems:
        _, spec = load_problem(root, p)
        ui.say(f"    {ui.accent(p.ljust(pad))}  {ui.shorten(spec.get('description', ''), max(30, ui.width() - 6 - pad))}")
    if not problems:
        ui.hint("none yet: `bonsai eval new <name> --repo <git url>`")
    if suites.names(root):
        ui.heading("Suites")
        suites_table(root, settings)
    _runs(root, every)
    ui.heading("Commands")
    first = (suites.names(root) or problems or ["<name>"])[0]
    commands = [(f"bonsai eval list {first}", "a suite or problem: what it asks, and its results"),
                (f"bonsai eval run {first}", "run it, or go on with it; --dry-run shows what it would do"),
                ("bonsai eval report <run>", "check a run again and rewrite its report.md"),
                ("bonsai eval --help", "everything else")]
    for line in name_rows([(ui.accent(cmd), what) for cmd, what in commands],
                          col=min(40, 3 + max(len(cmd) for cmd, _ in commands))):
        ui.say(line)
    ui.say("")
    return 0


def _runs(root: Path, every: bool) -> None:
    runs = run_dirs(root)
    shown = runs if every else runs[:NEWEST]
    ui.heading("Runs" + (f"  {ui.muted(f'newest {len(shown)} of {len(runs)}' if len(shown) < len(runs) else 'newest first')}"
                         if len(runs) > 1 else ""))
    ids, rows = [r.name for r in runs], []
    for r in shown:
        run = ui.accent(short_ref(r.name, ids))
        try:
            info = effective_info(r)
        except (OSError, ValueError):
            rows.append([run, ui.error_text("unreadable run.json"), "", "", "", "", ""])
            continue
        m = info.get("metrics") or {}
        rows.append([run, info.get("problem", "?"),
                     names.setup(info, quant=False) + (f" {ui.DOT} single" if info.get("mode") == "single" else ""),
                     info.get("status", "?"), verdict(info), ui.duration(m["seconds"]) if m.get("seconds") else "–",
                     f"${m['cost']:.2f}" if m.get("cost") else ""])
    if rows:
        headers = ["run", "problem", "setup", "status", "checks", "time", "cost"]
        if not any(row[-1] for row in rows):        # only local runs
            headers, rows = headers[:-1], [row[:-1] for row in rows]
        ui.table(headers, rows, align="lllllrr", indent=4, shrink=[2, 1])
    else:
        ui.hint("none yet")
    old = len(run_dirs(root, legacy=True))
    more = ([f"all {len(runs)}: `bonsai eval list --all`"] if len(shown) < len(runs) else []) + (
        [f"{old} older ones: {ui.home_path(root / 'runs' / LEGACY_DIR / 'README.md')}"] if old else [])
    if more:
        ui.hint(f" {ui.DOT} ".join(more))


def verdict(info: dict) -> str:
    checks = info.get("checks") or []
    if not checks:
        return ui.muted("not checked")
    return (ui.leaf if scoring.full(checks) else ui.error_text)(scoring.text(checks))


def suites_table(root: Path, settings: Settings) -> None:
    """The suites of a collection with the progress of their latest pass (`bonsai eval list`).
    The pass's id and dates are in `bonsai eval list <suite>`; here the description gets the room."""
    rows = []
    for name in suites.names(root):
        try:
            suite = suites.parse(root, name, settings)
        except EvalError as exc:
            rows.append([ui.accent(name), "", ui.error_text(str(exc)), ""])
            continue
        bad = sum(1 for e in suite.entries if e.error) + len(suite.errors)
        progress = _progress(suite) + (f" · {bad} invalid" if bad else "")
        if suite.pass_.id:
            status = suites.pass_status(root, suite.pass_)
            if status != "complete":                     # a complete pass: its count says so
                progress += f" · {status}"
        # a cloud model's id is long and the suite's name says it: the description keeps the room
        models = ", ".join(dict.fromkeys("cloud" if "/" in m else m for m in suite.models().split(", ")))
        rows.append([ui.accent(name) + (ui.leaf(" ←") if name == FIRST else ""), models, progress,
                     suite.about[0] if suite.about else ""])
    if rows:
        head = ["suite", "model", "latest pass"]
        used = 4 + sum(max(ui.visible_len(r[i]) for r in rows + [head]) + 2 for i in (0, 1, 2))
        room = max(24, ui.width() - used)
        rows = [r[:3] + [ui.muted(ui.shorten(r[3], room))] for r in rows]
        ui.table(head + [""], rows, align="llll", indent=4)
        if FIRST in suites.names(root):
            ui.hint(f"start with {FIRST} (←): a few hours, the numbers to share")
    else:
        ui.hint(f"none yet: put run lines in {ui.home_path(root / 'suites')}/<name>.txt")
    retired = suites.retired_names(root)
    if retired:
        ui.hint(f"{len(retired)} retired: {ui.home_path(root / 'suites' / LEGACY_DIR)}")


def _progress(suite: Suite) -> str:
    return f"{suite.done}/{len(suite.entries)} done" + (f" · {suite.failed} failed" if suite.failed else "")


# --------------------------------------------------------------------------
# One suite

def list_suite(root: Path, name: str, settings: Settings, pass_ref: str = "") -> int:
    """`bonsai eval list <suite>`: what the suite compares, its lines in the latest pass (or
    `pass_ref`) with their runs and estimates, then every pass, newest first."""
    preview(root, name, settings, pass_ref)
    passes = suites.read_passes(root, name)
    _about(suites.parse(root, name, settings), passes)
    if passes:
        rows = []
        for p in passes:
            suite = suites.parse(root, name, settings, p)
            time = sum(seconds(info) for e in suite.entries for _, info in e.runs + e.failed)
            rows.append([ui.accent(p.id), suite.models(), p.started, suites.pass_status(root, p), _progress(suite),
                         ui.duration(time) if time else ""])
        ui.heading("Passes" + (f"  {ui.muted('newest first')}" if len(rows) > 1 else ""))
        ui.table(["pass", "model", "started", "status", "progress", "agent time"], rows, align="llllrl", indent=4,
                 shrink=[1])
        ui.hint(f"another pass: `bonsai eval list {name} --pass <pass>` {ui.DOT} "
                f"its report: `bonsai eval report {name} --pass <pass>`")
    ui.say("")
    return 0


def preview(root: Path, name: str, settings: Settings, pass_ref: str = "", model_flag: str = "") -> int:
    """The suite's lines in its latest pass (or `pass_ref`), and the command that goes on with it."""
    suite = suites.parse(root, name, settings, suites.find_pass(root, name, pass_ref) if pass_ref else None)
    est = costs.estimates(root, suite)
    show(suite, about=True, est=est)
    for line in costs.cost_lines(suite, est):
        ui.hint(line.strip())
    if suite.retired:
        ui.hint(f"retired ({ui.home_path(suite.path)}): kept for its runs and passes; "
                "an unfinished pass can be finished, no new one starts")
    unfinished = suite.pass_.path is not None and suite.pass_.status != "complete"
    if suite.todo and (unfinished or not suite.retired):
        again = f" --pass {suite.pass_.id}" if pass_ref else ""
        again += f" -m {model_flag}" if model_flag and not pass_ref and suite.follows_model else ""
        ui.hint(f"start or continue: `bonsai eval run {name}{again}`")
    return 0


def show(suite: Suite, about: bool = False, est: dict | None = None) -> None:
    """A suite's lines in one pass: the comment above each group of lines as its heading,
    each line's state, time and result, and for a line still to run its time limit."""
    bits = [f"{suite.done}/{len(suite.entries)} done"]
    if suite.follows_model and suite.settings.model in MODELS:    # its lines without -m run on this model
        bits.insert(0, MODELS[suite.settings.model].name)
    if suite.failed:
        bits.append(f"{suite.failed} failed")
    if suite.pass_.id:
        bits.append(suite.pass_.id)
    tags = ([ui.warn_text("retired")] if suite.retired else []) + ([ui.leaf("start here")] if suite.name == FIRST else [])
    ui.title(f"suite {suite.name}  " + "  ".join(tags + [ui.muted(' · '.join(bits))]))
    if about and suite.about:
        # The suite file's own "Start or continue: bonsai eval …" lines: bonsai shows
        # the command at the end, so they would only repeat it.
        text = [l for l in suite.about
                if not re.match(r"(Start or continue|Progress|Share the results):\s+bonsai eval\b", l)]
        text = [l for i, l in enumerate(text) if l.strip() or (i and text[i - 1].strip())]
        while text and not text[-1].strip():
            text.pop()
        for line in _paragraphs(text):
            ui.say(f"    {ui.muted(line)}" if line else "")
        ui.say("")
    sections, heading, rows = _sections(suite.path), "", []
    ids = [r.name for r in run_dirs(suite.root) + run_dirs(suite.root, legacy=True)]
    for i, e in enumerate(suite.entries, 1):
        if sections.get(e.line, "") != heading:
            heading = sections.get(e.line, "")
            if rows:
                rows.append("")
            if heading:
                rows.append(ui.bold(heading))
        state, took, detail = _state(suite, e, ids, est or {})
        if e.error and not e.problem:
            rows.append([str(i), e.text, "", "", "", state, took, detail])
            continue
        how = e.how
        if e.kind == "bench":
            how = f"{_k(e.sizes[0])}–{_k(e.sizes[-1])}, {len(e.sizes)} sizes" if len(e.sizes) > 1 else \
                _k(e.sizes[0]) if e.sizes else ""
        rows.append([str(i), ui.accent(e.problem), how, *suite.who(e), state, took, detail])
    headers = ["#", "problem", "mode", "model", "profile", "state", "time", "result"]
    # Columns with nothing in them: a cloud suite has no profiles, a pass not started no times.
    for col in (6, 4):
        if not any(r[col] for r in rows if not isinstance(r, str)):
            del headers[col]
            rows = [r if isinstance(r, str) else r[:col] + r[col + 1:] for r in rows]
    ui.table(headers, rows, align="r" + "l" * (len(headers) - 1), indent=4, shrink=[1, 3])
    for i, e in enumerate(suite.entries, 1):
        if e.error:
            ui.warn(f"#{i}: {e.error}")
    for error in suite.errors:
        ui.warn(error)
    ui.say("")


def _paragraphs(lines: list[str]) -> list[str]:
    """A comment's lines without their line breaks: one string per paragraph, list item or
    indented line, and '' between paragraphs."""
    out: list[str] = []
    for line in lines:
        if out and out[-1] and line.strip() and not re.match(r"\s|[-*•] |\d+[.)] ", line):
            out[-1] += " " + line.strip()
        else:
            out.append(line.rstrip())
    return out


def _state(suite: Suite, e: Entry, ids: list[str], est: dict) -> tuple[str, str, str]:
    """(state, time, result) of a line. `ids`: every run's, to name its run by the shortest
    unique part (the columns already show its problem, mode and model)."""
    if e.error:
        return ui.error_text("invalid"), "", ui.muted("see below")
    if e.runs or e.failed:
        rid, info = (e.runs or e.failed)[0]
        # benchmarks are not runs: their results are the point, not their id
        detail = _bench_result(info) if e.kind == "bench" else f"{verdict(info)}  {ui.muted(short_ref(rid, ids))}"
        full = (info.get("metrics") or {}).get("context_full")
        if e.failed and full:
            detail += ui.muted(f"  {ui.DOT} context full ×{full}")
        status = info.get("status", "?")
        return (ui.leaf if e.runs else ui.error_text)(status), ui.duration(seconds(info)) if seconds(info) else "", detail
    if e.live:
        return ui.warn_text("running"), "", ui.muted("a run is going on now")
    tried = len(e.attempts)
    kept = interrupted.latest(suite.root, e.attempts)
    details = [
        ui.muted("continues after " + ui.duration(interrupted.time_used(kept))) if kept else
        ui.muted(f"{tried} unfinished attempt" + ("s" if tried != 1 else "")) if tried else "",
        ui.muted(f"{e.profile}: defined in this suite") if e.profile in suite.profiles else "",
        ui.muted("≤ " + _span(suite.limit_minutes(e))) if e.kind == "run" else "",
        ui.warn_text("≈ " + costs.money(est[e.line])) if est.get(e.line) else ""]
    return ui.warn_text("interrupted") if tried else ui.muted("pending"), "", "  ".join(filter(None, details))


def _bench_result(info: dict) -> str:
    """'6.5–4.0 t/s · wired ≤ 12.4 GB' for a finished bench line."""
    results = info.get("results") or []
    good = [r for r in results if not r.get("error")]
    if not good:
        return ui.error_text("failed")
    decode = [f"{r['decode_tps']:.1f}" for r in good if r.get("decode_tps")]
    wired = max(r.get("peak_wired_gb") or 0 for r in good)
    text = f" {ui.DOT} ".join(filter(None, [
        "–".join(decode[:1] + decode[1:][-1:]) + " t/s" if decode else "", f"wired ≤ {wired:.1f} GB" if wired else ""]))
    return text + (ui.error_text(f" {ui.DOT} {len(results) - len(good)} failed") if len(good) < len(results) else "")


def _about(suite: Suite, passes: list[Pass]) -> None:
    """What a whole pass of the suite takes, what it defines, and where it is written up."""
    facts = []
    runs = [e for e in suite.entries if e.kind == "run" and not e.error]
    benches = [e for e in suite.entries if e.kind == "bench" and not e.error]
    if benches:
        facts.append(("benchmarks", f"{len(benches)}, about {_span(sum(bench_minutes(suite, e) for e in benches))}"))
    if runs:
        facts.append(("agent runs", f"{len(runs)}, at most {_span(sum(suite.limit_minutes(e) for e in runs))} "
                      "together (their time limits)"))
    for name, p in suite.profiles.items():
        facts.append((f"profile {name}", f"{ui.ctx(p.context)} · {p.kv} KV · ~{p.wired_gb:g} GB wired"
                      + (f" · -ub {p.ubatch}" if p.ubatch else "") + (f" · {p.setup}" if p.setup else "")))
    for model, price in suite.prices.items():
        cache = f", cached ${price.cache_read:g}" if price.cache_read is not None else ""
        facts.append(("price", f"{model}: ${price.input:g} in, ${price.output:g} out{cache} per million tokens"))
    folder = suites.results_dir(suite.root, "passes", suite.name)
    docs = [folder / p.id / f for p in passes for f in ("analysis.md", "report.md")]
    doc = next((d for d in docs if d.is_file()), None)      # the newest pass that is written up
    if doc:
        facts.append(("written up" if doc.name == "analysis.md" else "report", ui.home_path(doc)))
    facts.append(("file", ui.home_path(suite.path)))
    ui.heading("About")
    ui.kv(facts)


def bench_minutes(suite: Suite, e: Entry) -> float:
    fits = [s for s in e.sizes if s <= bench.usable(suite.profile(e), e.max_tokens)]
    return 1 + sum(fits) / PREFILL_TPS / 60


def _k(n: int) -> str:
    """Prompt sizes as people say them: 4000 → 4K, 46000 → 46K, 1500 → 1.5K."""
    return f"{n / 1000:g}K" if n >= 1000 else str(n)


def _span(minutes: float) -> str:
    """90 → '1.5 h', 26 → '26 min'."""
    return f"{minutes / 60:.3g} h" if minutes >= 60 else f"{minutes:.0f} min"


def _heading(block: list[str]) -> str:
    """A comment block above suite lines as a heading: its first sentence, without its number."""
    text = re.sub(r"^\(?\d+[.)]\s*", "", " ".join(block).strip())
    m = re.search(r"[.?!](\s|$)", text)
    return text[:m.start() + 1] if m else text


def _sections(path: Path) -> dict[int, str]:
    """The heading of each line, from the comment block above it ('# 1. Speed and memory …' → 'Speed and memory …'). The block at the top of the file
    is the suite's description, not a heading."""
    lines = path.read_text().splitlines()
    out, heading, block, top = {}, "", [], True
    for n, raw in enumerate(lines, 1):
        text = raw.strip()
        if text.startswith("#"):
            block.append(text.lstrip("#").strip())
            continue
        if not text:
            if top and block:
                top = False         # the description ends at the first blank line after it
            elif block:
                heading = _heading(block)
            block = []
            continue
        if block and not top:
            heading = _heading(block)
        top, block = False, []
        if not text.startswith(("profile ", "price ")):
            out[n] = heading
    return out
