"""One page for a pass through a suite, and which pages to rewrite when a run has ended.

evals/passes/<suite>/<pass>/report.md is made from the pass's runs and
benchmarks: first the results, then speed and memory, then the benchmarks. It is mechanical
and can be rewritten at any time; what the pass *means* goes in analysis.md next
to it, written by a person or a model, which bonsai never touches.
"""
from __future__ import annotations

import json
import os
import re
import statistics
from pathlib import Path

from bonsai import models, ui
from bonsai.config import ConfigError, Settings
from . import report as run_report
from . import names, runpage, scoring, suites, summary
from .collection import LEGACY_DIR, EvalError, read_runs, run_path, write_page
from .suites import Entry, Suite
from .timing import BANDS, band_label, disturbed_text, hours, write_speed


def _memory(rdir: Path) -> dict:
    """Median and peak wired memory, least available memory over all samples of a run."""
    wired, avail = [], []
    for p in sorted((rdir / "logs").glob("memory-*.jsonl")):
        for line in p.read_text(errors="replace").splitlines():
            try:
                row = json.loads(line)
            except ValueError:
                continue
            if isinstance(row.get("wired_gb"), (int, float)):
                wired.append(row["wired_gb"])
            if isinstance(row.get("available_gb"), (int, float)):
                avail.append(row["available_gb"])
    return {"wired_p50": statistics.median(wired) if wired else None,
            "wired_max": max(wired) if wired else None,
            "avail_min": min(avail) if avail else None}


def _gb(x) -> str:
    return f"{x:.1f}" if isinstance(x, (int, float)) else "–"


def _short(text: str) -> str:
    """A check's summary for a table. It can carry the author's home path, and this page is shared."""
    return ui.shorten(re.sub(r"(/Users|/home)/[^/\s]+", "~", text or "failed"), 60)


def _missing(info: dict) -> str:
    """What the run didn't reach: milestones and requirements by name, other checks with their summary.
    Not the hidden tests if the score counts them; for levels, what was measured."""
    checks = info.get("checks") or []
    if scoring.kind(checks) == "levels":
        return _short(scoring.measured(scoring.counted(checks)[0]) or "not measured")
    if scoring.kind(checks):
        return ", ".join(c["name"] for c in scoring.missing(checks))
    counted = scoring.hidden(checks) if scoring.points(checks) else None
    return "; ".join(f"{c['name']}: {_short(c.get('summary'))}" for c in scoring.missing(checks) if c is not counted)


def _line(suite: Suite, e: Entry) -> str:
    """A line's model and profile as the suite names them: "qwen-35b · fast"."""
    return f" {ui.DOT} ".join(filter(None, suite.who(e)))


def _table(head: list[str], rows: list[list], align: str) -> list[str]:
    """A Markdown table without the columns that say nothing in any row."""
    keep = [j for j in range(len(head)) if any(row[j] not in ("", "–", None) for row in rows)]
    return runpage.table([head[j] for j in keep], [[row[j] for j in keep] for row in rows], "".join(align[j] for j in keep))


def build(root: Path, suite: Suite) -> str:
    """The markdown for the pass that `suite` is looked at in."""
    totals = summary.test_counts(root)
    p = suite.pass_
    lines = [f"# {suite.name}, pass `{p.id}`", "",
             f"- status: {p.status}; started {p.started or '?'}" + (f", finished {p.finished}" if p.finished else "")]
    if p.model in models.MODELS:
        lines.append(f"- model: {models.MODELS[p.model].name} (`{p.model}`): the lines without -m ran on it")
    folder = suites.results_dir(root, "passes", suite.name) / p.id
    results, costs, speeds, notes, versions, machines = [], [], [], [], set(), set()
    disturbed = []
    benches = []
    for i, e in enumerate(suite.entries, 1):
        if e.kind == "bench":
            for rid, info in e.runs:
                benches.append((i, info))
            if not e.runs:
                notes.append(f"- line {i} (bench, {_line(suite, e)}): not run")
            continue
        # a failed run that has session logs ran: it belongs in the tables
        ran = e.runs or [(rid, info) for rid, info in e.failed
                         if (run_path(root, rid) / "logs" / "iterations.jsonl").exists()]
        if not ran:
            state = "failed" if e.failed else ("attempted" if e.attempts else "not run")
            notes.append(f"- line {i} ({e.problem}, {e.how}, {_line(suite, e)}): {state}"
                         + (f" ({', '.join(rid for rid, _ in (e.failed or e.attempts))})"
                            if (e.failed or e.attempts) else ""))
            continue
        for rid, info in ran:
            rdir = run_path(root, rid)
            m = run_report.metrics(rdir) if (rdir / "logs" / "iterations.jsonl").exists() else (
                info.get("metrics") or {})
            mem = _memory(rdir)
            harness = info.get("harness", "?")
            versions.add(f"bonsai {info.get('bonsai')}, {harness} {info.get(harness) or '?'}, "
                         f"problems v{info.get('problems', '1.0')}")
            if info.get("machine"):
                machines.add(info["machine"])
            link = os.path.relpath(rdir / "report.md", folder)
            early = summary.score_text({**info, **info["early"]}, totals) if info.get("early") else \
                scoring.reached_within(info["checks"], scoring.EARLY_SECS) \
                if any(c.get("first") for c in info.get("checks") or []) else ""
            early = early if scoring.allowed_longer(info) else ""
            results.append([i, e.problem, e.how, names.setup(info), summary.score_text(info, totals),
                            early, _missing(info), hours(info.get("seconds") or m.get("seconds") or 0),
                            m.get("sessions", 0), summary.ended(info) or "finished", f"[{rid[:15]}]({link})"])
            dec, pre = m.get("decode_seconds") or 0, m.get("prefill_seconds") or 0
            steps = m.get("steps") or 0
            costs.append([i, e.problem, hours(dec) if dec else "–", hours(pre) if pre else "–",
                          f"{write_speed(m):.1f}" if write_speed(m) else "–", ui.tokens(m.get("output_tokens")),
                          m.get("context_full", 0), m.get("compactions") or "",
                          f"{m.get('budget_hits', 0)} of {steps}" if steps else "–",
                          _gb(mem["wired_p50"]), _gb(mem["wired_max"]), _gb(mem["avail_min"])])
            if disturbed_text(m):
                disturbed.append(f"line {i}, {e.problem}: {disturbed_text(m)}")
            by = {lo: (tok, s) for lo, tok, s, _ in m.get("decode_by_context") or []}
            speeds.append([i, e.problem] + [f"{by[lo][0] / by[lo][1]:.1f}" if lo in by and by[lo][1] >= 30 else ""
                                            for lo in BANDS])
    if machines:
        lines.append(f"- machine: {', '.join(sorted(machines))}")
    if versions:
        lines.append(f"- versions: {'; '.join(sorted(versions))}")
    lines += ["- written by bonsai after every run; interpretation goes in `analysis.md` next to this file", ""]
    if results:
        head = ["#", "problem", "mode", "model · profile", "score", "after 3 h", "missing", "time", "sessions", "ended", "report"]
        lines += ["## Results", "", *_table(head, results, "llllrrlrrll"), "",
                  "*Score*: milestones, levels or requirements reached, or hidden tests passed."
                  + (" The percentage: how many hidden tests passed, or how much of the way to the last level is done."
                     if any("%" in r[4] for r in results) else "")
                  + (" *Missing*: for levels, what was measured." if any(r[6] for r in results) else "")
                  + (" *After 3 h*: how far the run was by then." if any(r[5] != "" for r in results) else "")
                  + " One run is one sample.", ""]
        head = ["#", "problem", "writing", "reading prompts", "tokens/s", "tokens written", "full contexts", "compactions",
                "cut off by the budget", "wired GB, median", "wired GB, peak", "available GB, least"]
        lines += ["## Speed and memory", "", *_table(head, costs, "ll" + "r" * 10), "",
                  "*Writing*, *reading prompts* and *tokens/s* are the model server's own times. *Full contexts*: sessions "
                  "that ended because the context was nearly full. *Cut off by the budget*: steps whose reasoning was "
                  "stopped by the reasoning budget.", ""]
        if disturbed:
            lines += ["The speeds leave out what says nothing about the model:", "",
                      *(f"- {text}" for text in disturbed), ""]
        if any(any(r[2:]) for r in speeds):
            lines += ["Tokens per second by context:", "",
                      *_table(["#", "problem"] + [band_label(lo) for lo in BANDS], speeds, "ll" + "r" * len(BANDS)), ""]
    if benches:
        head = ["#", "model · profile", "KV", "batch", "prompt", "reading t/s", "writing t/s", "wired GB", "server GB",
                "pressure", "note"]
        lines += ["## Benchmarks", "", *_table(head, [
            [i, names.setup(info), info.get("kv"), info.get("ubatch") or 512,
             f"{(s.get('prompt_tokens') or s.get('target_tokens') or 0) / 1000:.0f}K",
             s.get("prefill_tps") or "–", s.get("decode_tps") or "–",
             _gb(s.get("peak_wired_gb")), _gb(s.get("peak_server_footprint_gb")),
             s.get("pressure") or "", (s.get("error") or "")[:60]]
            for i, info in benches for s in info.get("results") or []], "lllrrrrrrll"), ""]
    if notes:
        lines += ["## Not run", ""] + notes + [""]
    return "\n".join(lines)


def write(root: Path, name: str, pass_id: str) -> Path:
    """Write the pass's report.md: when one of its runs has ended, and when the pass has.
    With bonsai's default settings, so the page doesn't change with the model you chose last."""
    out = suites.results_dir(root, "passes", name) / pass_id / "report.md"
    write_page(out, build(root, suites.parse(root, name, Settings(), suites.find_pass(root, name, pass_id))))
    return out


def write_all(root: Path) -> None:
    """Rewrite every page from saved data: the report of each run and each pass that has one, and the
    overviews. After a change to bonsai's pages, all of them look the same again. Nothing is run or
    measured, and a page that stays the same isn't touched."""
    for rdir, info in read_runs(root):
        if info.get("status") != "running" and (rdir / "report.md").exists():
            _try(rdir.name, run_report.recount_disturbed, rdir, info)
            _try(rdir.name, run_report.write_page, rdir, info)
    for page in sorted([*(root / "passes").glob("*/*/report.md"), *(root / "passes" / LEGACY_DIR).glob("*/*/report.md")]):
        _try(f"{page.parents[1].name}, {page.parent.name}", write, root, page.parents[1].name, page.parent.name)
    _try("runs/README.md", summary.write, root)


def _try(what: str, page, *args) -> None:
    """Pages can be written again at any time, so a problem with one costs neither a result nor the others."""
    try:
        page(*args)
    except (OSError, ValueError, KeyError, TypeError, EvalError, ConfigError) as exc:
        ui.warn(f"the page of {what} is not up to date: {exc}")


def update(root: Path, info: dict) -> None:
    """A run or benchmark has ended: write its pass's report, and bring every other page up to date."""
    if info.get("suite") and info.get("suite_run"):
        _try(info["suite"], write, root, info["suite"], info["suite_run"])
    write_all(root)
