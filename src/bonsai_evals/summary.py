"""The page bonsai rewrites after every run: every run and benchmark in one page, evals/runs/README.md, and
the older results (runs/legacy/, benches/legacy/) in another, evals/runs/legacy/README.md.

    ## Results                           per machine (M1 Pro 16 GB first): the problems down, the
                                         models across, so a suite's results stand side by side
    ## Speed                             per machine: the benchmarks by profile and prompt size
    ## All runs                          one row per run, newest first, linked to its report

Mechanical, like a pass's report.md: counted from run.json and the benchmark files, no
model involved, and the same files always give the same page (no date of writing), so
it only changes when the results do. It lives in runs/ as README.md because GitHub shows
a folder's README under its file list: whoever opens the runs sees the summary first.
`bonsai eval share` doesn't send it (contributions would conflict over it): merged results
appear in it after the next run.
"""
from __future__ import annotations

import re
import statistics
from pathlib import Path

from bonsai.models import MODELS
from . import names, runpage, scoring, suites
from .collection import DONE, LEGACY_DIR, read_benches, read_runs, run_dirs, seconds, write_page
from .timing import hours

FILE = "README.md"
FIRST_MACHINE = "m1pro-16g"   # ours: the reference the others compare with


def path(root: Path, legacy: bool = False) -> Path:
    return root / "runs" / (LEGACY_DIR if legacy else "") / FILE


# --------------------------------------------------------------------------
# Reading

def _machine_order(tag: str) -> tuple:
    """M1 Pro 16 GB first, then by memory, then by name; unknown last."""
    m = re.search(r"-(\d+)g$", tag)
    return (tag != FIRST_MACHINE, tag == "unknown", int(m.group(1)) if m else 0, tag)


def _how(info: dict, versions: list[str]) -> str:
    """How a run worked, apart from its model: "multi · fast", "single · fast · no compaction"."""
    return " · ".join(filter(None, [info.get("mode") or "?", info.get("profile"), *_extras(info, versions)]))


def _extras(info: dict, versions: list[str]) -> list[str]:
    """What sets a run apart. The version of the problems only on a page that has several (`versions`)."""
    return [f"effort {info['variant']}" if info.get("variant") not in (None, "high") else "",
            "no compaction" if info.get("no_compact") else "",
            f"{info['sandbox']} sandbox" if info.get("sandbox") else "",
            info["harness"] if info.get("harness") not in (None, "pi") else "",
            f"problems v{_version(info)}" if len(versions) > 1 else ""]


def _version(info: dict) -> str:
    return info.get("problems") or "1.0"


def ended(info: dict) -> str:
    """How a run ended if the agent didn't finish: "time limit", "context full", "stopped"; else ""."""
    status = info.get("status") or "?"
    if status == "stopped":
        return "context full" if "context is nearly full" in (info.get("stop_reason") or "") else "stopped"
    return {"complete": "", "timeout": "time limit"}.get(status, status)


# --------------------------------------------------------------------------
# Writing

def _median(values: list) -> float | None:
    values = [v for v in values if isinstance(v, (int, float))]
    return statistics.median(values) if values else None


def _num(x, fmt: str = "{:.1f}") -> str:
    return fmt.format(x) if isinstance(x, (int, float)) else "–"


def _k(n: int) -> str:
    """Prompt sizes as people say them: 4000 → 4K."""
    return f"{round(n / 1000)}K" if n >= 1000 else str(n)


def _window(n: int) -> str:
    """Context windows in K of 1024 tokens: 49152 → 48K."""
    return f"{n // 1024}K" if n else "?"


def test_counts(root: Path) -> dict[str, int]:
    """Each problem's number of hidden tests, from any run that counted them."""
    return _totals([info for _, info in read_runs(root)])


def _totals(runs: list[dict]) -> dict[str, int]:
    out: dict[str, int] = {}
    for info in runs:
        found = scoring.points(info.get("checks") or [])
        if found:
            out[info.get("problem", "")] = max(out.get(info.get("problem", ""), 0), found[1])
    return out


def _points(info: dict, totals: dict[str, int]) -> tuple[int, int] | None:
    """What a run reached. Hidden tests that a finished run's code didn't even let start count as none passed."""
    checks, status = info.get("checks") or [], info.get("status")
    total = totals.get(info.get("problem", "")) if status in DONE and not scoring.full(checks) else None
    if not checks or status not in (*DONE, "failed"):
        return None
    return scoring.points(checks) or ((0, total) if total else None)


def score_text(info: dict, totals: dict[str, int]) -> str:
    """"2/6 · 53%", or "2/6" for a result without a share."""
    found, part = _points(info, totals), scoring.share(info.get("checks") or [])
    return f"{found[0]}/{found[1]}" + (f" · {part}%" if part is not None else "") if found else "–"


def _span(values: list, text=str) -> str:
    """"15", or "13–16" for values that differ; "39–52 min", "58 min–1.2 h"."""
    lo, hi = text(min(values)), text(max(values))
    if lo.split()[1:] == hi.split()[1:]:
        lo, hi = lo.split()[0], hi
    return hi if lo == hi.split()[0] else f"{lo}–{hi}"


def _cell(found: list[tuple[str, dict]], totals: dict[str, int]) -> str:
    """One model on one problem: `[2/6 · 53%](report) · 2.9 h`, or the range of several runs."""
    done = [(rid, info) for rid, info in found if info.get("status") in DONE]
    if not done:
        return ended(found[0][1]) if found else ""
    infos = [info for _, info in done]
    points = [p for p in (_points(info, totals) for info in infos) if p]
    score = f"{_span([p[0] for p in points])}/{points[0][1]}" if points else "not counted"
    shares = [s for s in (scoring.share(info.get("checks") or []) for info in infos) if s is not None]
    score += f" · {_span(shares)}%" if points and shares else ""
    times = [seconds(info) for info in infos if seconds(info)]
    bits = [score, _span(times, hours) if times else ""]
    if len(done) == 1:
        bits[0] = f"[{score}]({done[0][0]}/report.md)"
        bits.append(ended(infos[0]))
    else:
        bits.append(f"{len(done)} runs")
    return " · ".join(filter(None, bits))


def _problem_order(root: Path) -> list[str]:
    """The problems in the order of the suites: the small ones to start with, then the large ones."""
    found = []
    for name in suites.names(root):
        for line in suites.suite_file(root, name).read_text().splitlines():
            found += line.split()[:1]
    return found


def _compared(records: list[tuple[str, dict]], totals: dict[str, int], order: list[str],
              versions: list[str]) -> list[str]:
    """The problems down, the models across. A cloud model has no profile: it stands in the row
    of its problem and mode that most local runs are in."""
    rows: dict[tuple, list] = {}
    for rid, info in [r for r in records if r[1].get("local")]:
        rows.setdefault((info.get("problem") or "?", info.get("mode") or "?", _how(info, versions)), []).append((rid, info))
    for rid, info in [r for r in records if not r[1].get("local")]:
        where = (info.get("problem") or "?", info.get("mode") or "?")
        own = [key for key in rows if key[:2] == where and rows[key][0][1].get("local")]
        key = max(own, key=lambda k: len(rows[k])) if own and not any(_extras(info, versions)) else (*where, _how(info, versions))
        rows.setdefault(key, []).append((rid, info))
    models = sorted({names.model_quant(info): info for _, info in records}.items(),
                    key=lambda kv: (not kv[1].get("local"), [*MODELS, kv[1].get("model")].index(kv[1].get("model")), kv[0]))
    place = {name: n for n, name in reversed(list(enumerate(order)))}
    table = []
    for key in sorted(rows, key=lambda k: (place.get(k[0], len(place) + len(order)), k)):
        found = rows[key]
        units = [scoring.unit(info["checks"]) for _, info in found if info.get("checks")]
        table.append([key[0], key[2], units[0] if units else "–"]
                     + [_cell([r for r in found if names.model_quant(r[1]) == name], totals) for name, _ in models])
    return runpage.table(["problem", "how", "scored by", *[name for name, _ in models]], table)


def _bench_rows(benches: list[dict]) -> tuple[list[str], list[list]]:
    """One row per profile: median decode speed at each prompt size, prefill at the smallest,
    peak wired memory."""
    by_profile: dict[str, list[dict]] = {}
    for info in benches:
        by_profile.setdefault(names.setup(info), []).append(info)
    sizes = sorted({r.get("target_tokens") for i in benches for r in i.get("results") or []
                    if r.get("target_tokens") and not r.get("error")})
    headers = ["model · profile", "window", "KV", "benchmarks"] + [f"after {_k(s)}" for s in sizes] + \
              ["reading", "wired GB, peak"]
    rows = []
    for profile, infos in sorted(by_profile.items(), key=lambda kv: (kv[1][0].get("context") or 0, kv[0])):
        results = [r for i in infos for r in i.get("results") or [] if not r.get("error")]
        row = [profile, _window(infos[0].get("context") or 0), infos[0].get("kv") or "?", len(infos)]
        for s in sizes:
            row.append(_num(_median([r.get("decode_tps") for r in results if r.get("target_tokens") == s])))
        small = min((r.get("target_tokens") for r in results), default=None)
        row.append(_num(_median([r.get("prefill_tps") for r in results if r.get("target_tokens") == small]), "{:.0f}"))
        row.append(_num(max((r.get("peak_wired_gb") or 0 for r in results), default=0) or None))
        rows.append(row)
    return headers, rows


def render(root: Path, legacy: bool = False) -> str:
    records = read_runs(root, legacy)
    runs, benches = [info for _, info in records], [info for _, info in read_benches(root, legacy)]
    up = "../../" if legacy else "../"
    totals, versions = _totals(runs), sorted({_version(info) for info in runs})
    machines: dict[str, tuple[list, list]] = {}         # tag -> its runs, its benchmarks
    for n, infos in enumerate((runs, benches)):
        for info in infos:
            machines.setdefault(info.get("machine_tag") or "unknown", ([], []))[n].append(info)
    dates = sorted(rdir.name[:10] for rdir, _ in records)
    lines = [
        ("# Older eval runs" if legacy else "# Eval runs"),
        "",
        "<!-- bonsai writes this page after every run, from every run.json and benchmark file: don't edit it. -->",
        "",
        f"{len(runs)} runs and {len(benches)} benchmarks on {len(machines)} "
        f"machine{'s' if len(machines) != 1 else ''}"
        + (f", {dates[0]} to {dates[-1]}" if dates else "") + ". What a run is and how to make one: "
        f"[evals/README.md]({up}README.md). "
        f"What the passes through a suite found: `{up}passes/{LEGACY_DIR + '/' if legacy else ''}<suite>/<pass>/analysis.md`.",
        "",
    ]
    if legacy:
        lines += ["From before the current version of the problems (evals/problems/CHANGELOG.md). Up to 14 December 2026 "
                  "bonsai and the suites were still changing too, so a setup's runs may differ in more than the "
                  "setup. The runs since: [runs/README.md](../README.md).", ""]
    elif has_legacy(root):
        lines += ["Older results, on earlier versions of the problems: [runs/legacy/README.md](legacy/README.md).", ""]
    several = len(machines) > 1
    lines += ["## Results", "",
              "The score and the time of each model; a score links to its run. *Scored by* says what it "
              "counts, for example milestones. "
              + ("A percentage next to it is the share of the hidden tests that pass, every milestone with the same "
                 "weight, or of the way to the last level. " if any(scoring.share(i.get("checks") or []) is not None for i in runs) else "")
              + "Several runs show the lowest and highest. *How*: the mode "
              "(multi: the task loop, single: one session) and the profile. A run that ended before the agent was "
              "finished says why. Runs without a result only show up when there is no other."
              + (" A cloud model has no profile and may compact its context, whatever its row says."
                 if any(not info.get("local") for info in runs) else ""), "",
              (f"Version {versions[0]} of the problems. " if len(versions) == 1 else "")
              + "One run is one sample: identical runs have differed by two hours.", ""]
    order = _problem_order(root)
    ordered = sorted(machines, key=_machine_order)
    for tag in ordered:
        its_runs = [(rdir.name, info) for rdir, info in records if (info.get("machine_tag") or "unknown") == tag]
        if its_runs:
            lines += _machine_title(tag, machines[tag]) + _compared(its_runs, totals, order, versions) + [""]
    if benches:
        lines += ["## Speed", "", "The benchmarks: tokens per second while writing (median), by the length of the prompt "
                  "before it, and while reading the shortest prompt.", ""]
    for tag in ordered:
        if machines[tag][1]:
            headers, rows = _bench_rows(machines[tag][1])
            lines += (_machine_title(tag, machines[tag]) if several else []) \
                + runpage.table(headers, rows, "lllr" + "r" * (len(headers) - 4)) + [""]
    lines += ["## All runs", "", "Newest first; each links to its report.", ""]
    rows = []
    for rdir, info in records:
        when, m = rdir.name[:15], info.get("metrics") or {}
        found = _points(info, totals)
        rows.append([f"[{when}]({rdir.name}/report.md)" if (rdir / "report.md").exists() else when,
                     *([info.get("machine_tag") or "unknown"] if several else []),
                     info.get("problem") or "?", _how(info, versions), names.model_quant(info), info.get("suite") or "",
                     scoring.text(info["checks"]) if scoring.share(info.get("checks") or []) is not None else
                     f"{found[0]}/{found[1]} {scoring.unit(info['checks'])}" if found else "–",
                     ended(info) or "finished", hours(seconds(info)) if seconds(info) else "–", m.get("sessions") or "–",
                     _num(m.get("avg_tok_per_s")), _num(m.get("peak_wired_gb"))])
    lines += runpage.table(["run", *["machine"] * several, "problem", "how", "model", "suite", "score", "ended", "time",
                            "sessions", "tokens/s", "wired GB"], rows, "l" * (7 + several) + "rrrr")
    lines.append("")
    return "\n".join(lines)


def _machine_title(tag: str, both: tuple[list, list]) -> list[str]:
    infos = both[0] + both[1]
    facts = [f"{len(both[0])} runs, {len(both[1])} benchmarks"]
    for name, key in (("macOS", "macos"), ("bonsai", "bonsai")):
        versions = sorted({i[key] for i in infos if i.get(key)})
        facts += [f"{name} {', '.join(versions)}"] if versions else []
    return [f"### {infos[0].get('machine') or 'unknown machine'} (`{tag}`)", "", " · ".join(facts) + ".", ""]


def has_legacy(root: Path) -> bool:
    return bool(run_dirs(root, legacy=True) or read_benches(root, legacy=True))


def write(root: Path) -> None:
    """Write runs/README.md, and runs/legacy/README.md if there are older results."""
    for legacy in (False, True) if has_legacy(root) else (False,):
        write_page(path(root, legacy), render(root, legacy))
