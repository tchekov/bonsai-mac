#!/usr/bin/env python3
"""Draw the write-up's figures as Vega-Lite specs, and a page that shows them all.

    python3 tools/figures/figures.py          # extract, then build/figures/site/
    python3 tools/figures/figures.py --no-extract
    python3 tools/figures/figures.py --images # also SVG and PNG files (Node's npx)

Writes build/figures/site/index.html (every figure, with tooltips; open it in a browser
or publish the folder on GitHub Pages) and specs/NN-name.vl.json, each spec with its data
inline, so one file is one figure. A spec renders anywhere Vega-Lite 6 does: the page,
the Vega editor, or `vl2svg` for a static image.

Each figure is one function below, `figNN_name(data) -> spec`; FIGURES lists them in
order. They read the tables extract.py writes. Standard library only.
"""
from __future__ import annotations

import argparse
import csv
import html
import json
import math
import subprocess
import sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DATA = ROOT / "build" / "figures" / "data"
SITE = ROOT / "build" / "figures" / "site"
SCHEMA = "https://vega.github.io/schema/vega-lite/v6.json"

# -- look ---------------------------------------------------------------------------
# Dark, in Catppuccin Mocha (https://catppuccin.com/palette): the post's own colours.
# Bonsai is blue and Qwen4 peach in every figure; Bonsai's older Q2_0 file a dimmer
# blue. Other categories take PARTS in this order (green, mauve, yellow, maroon, then
# grey for "other"): each neighbouring pair stays apart under colour-blindness, checked
# with the dataviz validator on the base colour. Catppuccin's pastels sit lighter and
# softer than that validator's band, so every figure also labels or tooltips its marks.
FONT = 'Inter, system-ui, -apple-system, "Segoe UI", sans-serif'
BASE, MANTLE, CRUST = "#1e1e2e", "#181825", "#11111b"
SURFACE0, SURFACE1, SURFACE2 = "#313244", "#45475a", "#585b70"
OVERLAY0, OVERLAY1 = "#6c7086", "#7f849c"
SUBTEXT0, SUBTEXT1, TEXT = "#a6adc8", "#bac2de", "#cdd6f4"
BLUE, PEACH, GREEN, MAUVE = "#89b4fa", "#fab387", "#a6e3a1", "#cba6f7"
YELLOW, MAROON, RED, LAVENDER = "#f9e2af", "#eba0ac", "#f38ba8", "#b4befe"
INK, INK2, GRID, AXIS = TEXT, SUBTEXT0, SURFACE0, SURFACE1
BONSAI, QWEN4, BONSAI_OLD, QWEN4_DIM = BLUE, PEACH, "#5f7ab3", "#b07d62"
PARTS = [GREEN, MAUVE, YELLOW, MAROON]
GREEN_DIM, RED_DIM = "#404f4b", "#53394c"     # green and red a quarter strength on the base: cell fills
OTHER = OVERLAY1
TZ = timezone(timedelta(hours=1))      # Vienna in December: run times are local, commits not

CONFIG = {
    "font": FONT,
    "background": BASE,
    "padding": 16,
    "view": {"stroke": None, "continuousWidth": 560, "continuousHeight": 300},
    "title": {"anchor": "start", "color": TEXT, "fontSize": 17, "fontWeight": 600,
              "subtitleColor": SUBTEXT0, "subtitleFontSize": 12, "subtitlePadding": 8, "offset": 18},
    "axis": {"gridColor": GRID, "gridOpacity": 0.8, "domainColor": AXIS, "tickColor": AXIS,
             "labelColor": SUBTEXT0, "titleColor": SUBTEXT0, "labelFontSize": 11, "titleFontSize": 11,
             "titleFontWeight": "normal", "labelFlush": False, "labelPadding": 6, "titlePadding": 10},
    "axisX": {"grid": False},
    "axisBand": {"domain": False, "ticks": False},
    "legend": {"labelColor": SUBTEXT1, "titleColor": SUBTEXT0, "labelFontSize": 11, "titleFontSize": 11,
               "titleFontWeight": "normal", "orient": "top", "direction": "horizontal",
               "symbolStrokeWidth": 2, "labelLimit": 0, "columnPadding": 16},
    "header": {"labelColor": TEXT, "labelFontSize": 12, "labelFontWeight": 600, "titleColor": SUBTEXT0,
               "labelAngle": 0, "labelOrient": "top", "labelAnchor": "start", "labelAlign": "left"},
    "line": {"strokeWidth": 2, "strokeCap": "round", "strokeJoin": "round"},
    "point": {"size": 70, "filled": True, "stroke": BASE, "strokeWidth": 2, "opacity": 1},
    "circle": {"stroke": BASE, "strokeWidth": 2, "opacity": 1},
    "bar": {"cornerRadiusEnd": 4, "maxBandSize": 24},
    "rect": {"stroke": BASE},
    "area": {"line": {"strokeWidth": 1.5}},
    "rule": {"color": OVERLAY0},
    "text": {"color": SUBTEXT0, "fontSize": 11},
    "range": {"category": [BLUE, PEACH] + PARTS},
    "concat": {"spacing": 32},
    "facet": {"spacing": 20},
    "tooltip": {"content": "data"},
}

MODEL_SCALE = {"domain": ["Bonsai", "Qwen4"], "range": [BONSAI, QWEN4]}
ENGINE_SCALE = {"domain": ["Bonsai Q2_0 (Homebrew llama.cpp)", "Bonsai PTQ1_0/PQ2_0 (PrismML build)", "Qwen4"],
                "range": [BONSAI_OLD, BONSAI, QWEN4]}
SHOWDOWN_SUITES = ("16g-defaults", "16g-vague-prompt", "16g-single-session", "16g-variety", "16g-hard",
                   "16g-repeats")
NEW_QUANTS = ("PTQ1_0", "UD-IQ2_XXS")
MODEL_NAMES = {"bonsai": "Bonsai", "qwen4": "Qwen4"}
SHORT_PROBLEM = {
    "parson-array-find": "array-find (C)", "parson-json-pointer": "json-pointer (C)",
    "parson-json-patch": "json-patch (C)", "orderdesk-refactor": "orderdesk (Python)",
    "sqlite-reports": "sqlite-reports (SQL)", "signup-a11y": "signup-a11y (HTML/JS)",
    "semver-tests": "semver-tests (tests)", "sales-report": "sales-report (data)",
    "ledger-import-vague": "ledger, vague prompt",
}


# -- data ---------------------------------------------------------------------------
def load(name: str) -> list[dict]:
    with (DATA / f"{name}.csv").open(newline="") as f:
        return list(csv.DictReader(f))


def num(v, default=None):
    if v in (None, "", "None"):
        return default
    try:
        x = float(v)
    except ValueError:
        return default
    return int(x) if x.is_integer() else x


class Data:
    def __init__(self):
        self.runs = load("runs")
        self.by_id = {r["run"]: r for r in self.runs}
        self.decode = load("decode")
        self.sessions = load("sessions")
        self.steps = load("steps")
        self.memory = load("memory")
        self.benches = load("benches")
        self.checks = load("checks")
        self.tasks = load("tasks")

    def showdown(self) -> list[dict]:
        """The head-to-head: each problem, mode and profile on each model, the latest run
        that wasn't cut off (an interrupted one only if nothing else exists)."""
        cells: dict[tuple, list[dict]] = defaultdict(list)
        for r in self.runs:
            if (r["dev"] == "0" and r["suite"] in SHOWDOWN_SUITES and r["model"] in MODEL_NAMES
                    and r["quant"] in NEW_QUANTS and r["status"] != "running"):
                cells[(r["problem"], r["mode"], r["profile"], r["model"])].append(r)
        out = []
        for runs in cells.values():
            runs.sort(key=lambda r: (r["status"] != "interrupted", r["started"]))
            out.append(runs[-1])
        return out

    def samples(self) -> list[dict]:
        """Every showdown run that got somewhere: all samples of each cell, repeats included."""
        return [r for r in self.runs
                if r["dev"] == "0" and r["suite"] in SHOWDOWN_SUITES and r["model"] in MODEL_NAMES
                and r["quant"] in NEW_QUANTS and r["status"] in ("complete", "stopped", "failed")
                and num(r["output_tokens"], 0) > 0]

    def watts(self) -> dict[str, float]:
        """Average draw of the whole Mac per model, over the runs that measured it (W)."""
        acc = defaultdict(lambda: [0.0, 0.0])
        for r in self.runs:
            if num(r["energy_wh"]) and num(r["hours"]) and r["model"] in MODEL_NAMES:
                acc[r["model"]][0] += num(r["energy_wh"])
                acc[r["model"]][1] += num(r["hours"])
        return {m: wh / h for m, (wh, h) in acc.items() if h}

    def sessions_of(self, run_id: str) -> list[dict]:
        return [s for s in self.sessions if s["run"] == run_id]


def engine(r: dict) -> str:
    if r["model"] == "qwen4":
        return "Qwen4"
    return ENGINE_SCALE["domain"][0] if r["quant"] == "Q2_0" else ENGINE_SCALE["domain"][1]


def cell_label(r: dict) -> str:
    mode = "one session" if r["mode"] == "single" else "task loop"
    extra = f", {r['profile']}" if r["profile"] not in ("fast", "") else ""
    return f"{SHORT_PROBLEM.get(r['problem'], r['problem'])} · {mode}{extra}"


def tip(*fields) -> list[dict]:
    return [{"field": f, "type": t} if isinstance(f, str) else f for f, t in fields]


def base(title: str, subtitle: str | list[str], **kw) -> dict:
    spec = {"$schema": SCHEMA, "title": {"text": title, "subtitle": subtitle}, "config": CONFIG}
    spec.update(kw)
    return spec


# -- 1 story ------------------------------------------------------------------------
def fig01_reference_job(d: Data) -> dict:
    rows = []
    for r in d.runs:
        if r["problem"] != "parson-json-pointer" or r["mode"] != "multi" or r["status"] not in (
                "complete", "stopped", "failed"):
            continue
        rows.append({"started": r["started"], "hours": num(r["hours"]), "engine": engine(r),
                     "passed": "all 44 passed" if num(r["score_passed"]) == 44 else "some failed",
                     "score": f"{r['score_passed']}/{r['score_total']}", "setup": r["setup"],
                     "harness": r["harness"], "bonsai": r["bonsai"], "run": r["run"]})
    marks = [
        {"date": "2026-12-06T00:00", "label": "Pi harness", "row": 0},
        {"date": "2026-12-08T00:00", "label": "fast (48K, f16) as default", "row": 0},
        {"date": "2026-12-14T12:00", "label": "Qwen4", "row": 1},
        {"date": "2026-12-15T09:00", "label": "PrismML build, PTQ1_0", "row": 0},
    ]
    return base(
        "From 14 hours to under one",
        ["Wall time of the reference job (parson-json-pointer, 44 hidden tests, task loop) for every finished run",
         "on one M1 Pro 16 GB. Filled: all 44 passed; hollow: one to four failed"],
        width=620, height=320,
        layer=[
            {"data": {"values": marks}, "mark": {"type": "rule", "strokeDash": [6, 4], "strokeWidth": 1.5},
             "encoding": {"x": {"field": "date", "type": "temporal"}}},
            *({"data": {"values": [m for m in marks if m["row"] == row]},
               "mark": {"type": "text", "align": "left", "dx": 4, "baseline": "top", "color": INK2},
               "encoding": {"x": {"field": "date", "type": "temporal"}, "y": {"value": 4 + 16 * row},
                            "text": {"field": "label"}}} for row in (0, 1)),
            {"data": {"values": rows},
             "mark": {"type": "point", "size": 90, "filled": False, "strokeWidth": 2},
             "encoding": {
                 "x": {"field": "started", "type": "temporal", "title": None,
                       "axis": {"format": "%-d %b", "tickCount": "day", "labelAngle": 0}},
                 "y": {"field": "hours", "type": "quantitative", "scale": {"type": "log", "domain": [0.5, 16]},
                       "title": "hours (log scale)", "axis": {"values": [0.5, 1, 2, 4, 8, 16]}},
                 "color": {"field": "engine", "type": "nominal", "scale": ENGINE_SCALE, "title": None},
                 "tooltip": tip(("run", "nominal"), ("setup", "nominal"), ("harness", "nominal"),
                                ("hours", "quantitative"), ("score", "nominal"), ("bonsai", "nominal")),
             }},
            {"data": {"values": rows}, "transform": [{"filter": "datum.passed == 'all 44 passed'"}],
             "mark": {"type": "point", "size": 90, "filled": True, "strokeWidth": 2},
             "encoding": {
                 "x": {"field": "started", "type": "temporal"},
                 "y": {"field": "hours", "type": "quantitative", "scale": {"type": "log", "domain": [0.5, 16]}},
                 "color": {"field": "engine", "type": "nominal", "scale": ENGINE_SCALE, "title": None},
                 "tooltip": tip(("run", "nominal"), ("setup", "nominal"), ("harness", "nominal"),
                                ("hours", "quantitative"), ("score", "nominal"), ("bonsai", "nominal")),
             }},
        ])


def fig02_decode_over_time(d: Data) -> dict:
    rows = [{"started": r["started"], "tok_s": num(r["avg_tok_per_s"]), "engine": engine(r), "kv": r["kv"],
             "setup": r["setup"], "run": r["run"], "problem": r["problem"]}
            for r in d.runs if num(r["avg_tok_per_s"]) and r["model"] in MODEL_NAMES]
    return base(
        "Generation speed, step by step",
        "Average tokens per second of each run's generation: f16 cache, then PrismML's kernels and the 1.6-bit file, then Qwen4",
        width=620, height=280, data={"values": rows},
        mark={"type": "point", "size": 60},
        encoding={
            "x": {"field": "started", "type": "temporal", "title": None,
                  "axis": {"format": "%-d %b", "tickCount": "day"}},
            "y": {"field": "tok_s", "type": "quantitative", "title": "tokens per second", "scale": {"zero": True}},
            "color": {"field": "engine", "type": "nominal", "scale": ENGINE_SCALE, "title": None},
            "shape": {"field": "kv", "type": "nominal", "title": "KV cache",
                      "scale": {"domain": ["f16", "q4_0"], "range": ["circle", "triangle-up"]}},
            "tooltip": tip(("run", "nominal"), ("setup", "nominal"), ("tok_s", "quantitative"), ("kv", "nominal")),
        })


def fig03_night_shift(d: Data) -> dict:
    bars = []
    for r in d.runs:
        secs = num(r["hours"], 0) * 3600
        if not r["started"] or secs < 120:
            continue
        start = datetime.fromisoformat(r["started"])
        end = start + timedelta(seconds=secs)
        cur = start
        while cur < end:
            day_end = datetime(cur.year, cur.month, cur.day) + timedelta(days=1)
            stop = min(end, day_end)
            bars.append({"day": cur.strftime("%Y-%m-%d"), "from": cur.hour + cur.minute / 60,
                         "to": (stop - datetime(cur.year, cur.month, cur.day)).total_seconds() / 3600,
                         "engine": engine(r) if r["model"] in MODEL_NAMES else "Qwen4",
                         "run": r["run"], "status": r["status"]})
            cur = stop
    commits = []
    try:
        out = subprocess.run(["git", "-C", str(ROOT), "log", "--format=%aI"], capture_output=True, text=True,
                             check=True).stdout
        for line in out.split():
            t = datetime.fromisoformat(line).astimezone(TZ)
            commits.append({"day": t.strftime("%Y-%m-%d"), "hour": t.hour + t.minute / 60})
    except (OSError, subprocess.CalledProcessError, ValueError):
        pass
    days = sorted({b["day"] for b in bars} | {c["day"] for c in commits})
    hours = sum(b["to"] - b["from"] for b in bars)
    y = {"field": "day", "type": "ordinal", "title": None, "sort": days,
         "axis": {"labelExpr": "timeFormat(toDate(datum.value + 'T12:00'), '%a %-d %b')"}}
    return base(
        "The Mac's night shift",
        f"Every eval run ({round(hours)} machine-hours) and every commit ({len(commits)}), by day and hour",
        width=620, height={"step": 22},
        layer=[
            {"data": {"values": bars}, "mark": {"type": "bar", "cornerRadius": 2, "height": 12},
             "encoding": {"y": y, "x": {"field": "from", "type": "quantitative", "title": "hour of day",
                                        "scale": {"domain": [0, 24]}, "axis": {"values": list(range(0, 25, 3))}},
                          "x2": {"field": "to"},
                          "color": {"field": "engine", "type": "nominal", "scale": ENGINE_SCALE, "title": None},
                          "tooltip": tip(("run", "nominal"), ("status", "nominal"))}},
            {"data": {"values": commits}, "mark": {"type": "tick", "color": INK, "thickness": 1, "size": 18,
                                                   "opacity": 0.7},
             "encoding": {"y": y, "x": {"field": "hour", "type": "quantitative"}}},
        ])


# -- 2 speed and memory --------------------------------------------------------------
def _bench_series(d: Data, picks: list[tuple[str, str, str]]) -> list[dict]:
    """picks: (bench file prefix, profile, series name)."""
    rows = []
    for prefix, profile, name in picks:
        for b in d.benches:
            if b["bench"].startswith(prefix) and b["profile"] == profile and num(b["decode_tps"]):
                rows.append({"series": name, "tokens": num(b["prompt_tokens"]), "tok_s": num(b["decode_tps"]),
                             "wired": num(b["peak_wired_gb"]), "bench": b["bench"]})
    return rows


def fig04_speed_by_context(d: Data) -> dict:
    panels = [
        ("Cache type (Bonsai Q2_0, Dec 3)", [
            ("2026-12-03-1329", "fast", "f16"), ("2026-12-03-1813", "long", "q4_0"),
            ("2026-12-03-1358", "q8-64k", "q8_0")]),
        ("Weights and build (48K, f16, Dec 15)", [
            ("2026-12-15-1833", "fast", "Q2_0, Homebrew"), ("2026-12-15-0900", "fast-prism", "Q2_0, PrismML"),
            ("2026-12-15-0956", "fast-pq2", "PQ2_0, PrismML"), ("2026-12-15-0914", "fast-ptq1", "PTQ1_0, PrismML")]),
        ("Model (Bonsai PTQ1_0 against Qwen4)", [
            ("2026-12-16-0006", "fast64-ptq1", "Bonsai, 64K f16"), ("2026-12-16-0113", "max-ptq1", "Bonsai, 192K q4_0"),
            ("2026-12-14-2320", "qwen4", "Qwen4, 48K f16"), ("2026-12-16-0830", "max192-qwen4", "Qwen4, 192K q4_0")]),
    ]
    charts = []
    for title, picks in panels:
        rows = _bench_series(d, picks)
        names = [p[2] for p in picks]
        colors = PARTS[:len(names)]
        if title.startswith("Model"):
            colors = [BONSAI, BONSAI_OLD, QWEN4, QWEN4_DIM]
        charts.append({
            "title": {"text": title, "fontSize": 12, "fontWeight": 600, "subtitle": ""},
            "data": {"values": rows}, "width": 300, "height": 220,
            "mark": {"type": "line", "point": {"size": 50}},
            "encoding": {
                "x": {"field": "tokens", "type": "quantitative", "title": "prompt tokens",
                      "axis": {"format": "~s"}},
                "y": {"field": "tok_s", "type": "quantitative", "title": "decode tokens per second",
                      "scale": {"domain": [0, 25]}},
                "color": {"field": "series", "type": "nominal", "title": None,
                          "scale": {"domain": names, "range": colors},
                          "legend": {"orient": "bottom", "direction": "vertical"}},
                "tooltip": tip(("series", "nominal"), ("tokens", "quantitative"), ("tok_s", "quantitative"),
                               ("wired", "quantitative"), ("bench", "nominal")),
            }})
    return base("Speed falls with context, unless the cache is f16",
                "Decode speed after one cold prompt of each size (bonsai bench, 128 tokens decoded)",
                hconcat=charts, resolve={"scale": {"color": "independent"}})


def fig05_memory_budget(d: Data) -> dict:
    gib = 2 ** 30
    weights = {"bonsai": 5993834848 / gib, "qwen4": 11876524128 / gib}
    kv_kib = {"bonsai": 64, "qwen4": 20}
    profiles = [   # (label, model, bench prefix, profile, context, kv, layers of experts on the CPU)
        ("Bonsai lite (48K q4_0)", "bonsai", "2026-12-16-2046", "lite", 49152, "q4_0", 0),
        ("Bonsai fast (48K f16)", "bonsai", "2026-12-16-2058", "fast", 49152, "f16", 0),
        ("Bonsai long (128K q4_0)", "bonsai", "2026-12-16-0047", "long-ptq1", 131072, "q4_0", 0),
        ("Bonsai max (192K q4_0)", "bonsai", "2026-12-16-0113", "max-ptq1", 196608, "q4_0", 0),
        ("Qwen4 lite (48K f16)", "qwen4", "2026-12-16-2319", "lite", 49152, "f16", 18),
        ("Qwen4 fast (48K f16)", "qwen4", "2026-12-16-2322", "fast", 49152, "f16", 10),
        ("Qwen4 long (96K q4_0)", "qwen4", "2026-12-16-1913", "long", 98304, "q4_0", 14),
        ("Qwen4 max (192K q4_0)", "qwen4", "2026-12-16-0830", "max192-qwen4", 196608, "q4_0", 18),
    ]
    parts = ["macOS (idle)", "weights on the GPU", "KV cache", "compute buffers, other", "not wired"]
    rows = []
    for label, model, prefix, profile, ctx, kv, cpu in profiles:
        bench = [b for b in d.benches if b["bench"].startswith(prefix) and b["profile"] == profile]
        if not bench:
            continue
        wired = max(num(b["peak_wired_gb"], 0) for b in bench)
        idle = num(bench[0]["idle_wired_gb"], 2.0) or 2.0
        if idle > 3:      # measured with another model still loaded: take a typical idle Mac
            idle = 2.0
        w = weights[model] - cpu * 0.23
        cache = ctx * kv_kib[model] / (4 if kv == "q4_0" else 1) / 2 ** 20
        other = max(wired - idle - w - cache, 0)
        values = [idle, w, cache, other, 16 - wired]
        for i, (part, v) in enumerate(zip(parts, values)):
            rows.append({"profile": label, "part": part, "order": i, "gb": round(v, 2), "wired": wired})
    return base(
        "Fitting into 16 GB",
        ["Peak wired memory per profile, split by estimate: weights from the file size (less the experts Qwen4",
         "keeps on the CPU), KV cache from its size per token; the rest is what the benchmark measured beyond"],
        width=560, height={"step": 30},
        layer=[
            {"data": {"values": rows}, "mark": {"type": "bar", "cornerRadius": 0, "stroke": BASE,
                                                "strokeWidth": 2},
             "encoding": {
                 "y": {"field": "profile", "type": "nominal", "title": None, "sort": None},
                 "x": {"field": "gb", "type": "quantitative", "stack": "zero", "title": "GB",
                       "scale": {"domain": [0, 16]}, "axis": {"values": [0, 2, 4, 6, 8, 10, 12, 14, 16]}},
                 "color": {"field": "part", "type": "nominal", "title": None,
                           "scale": {"domain": parts, "range": [OTHER, LAVENDER, GREEN, MAUVE, SURFACE1]}},
                 "order": {"field": "order"},
                 "tooltip": tip(("profile", "nominal"), ("part", "nominal"), ("gb", "quantitative"),
                                ("wired", "quantitative")),
             }},
            {"data": {"values": [{"x": 13.3}]}, "mark": {"type": "rule", "strokeDash": [6, 4], "strokeWidth": 1.5},
             "encoding": {"x": {"field": "x", "type": "quantitative"}}},
            {"data": {"values": [{"x": 13.3, "t": "slows sharply past ~13.3 GB wired"}]},
             "mark": {"type": "text", "align": "left", "dx": 4, "baseline": "bottom"},
             "encoding": {"x": {"field": "x", "type": "quantitative"}, "y": {"value": -4}, "text": {"field": "t"}}},
        ])


def _timeline(d: Data, run_id: str):
    """(start of each session in hours since the run began, by session number)."""
    sess = d.sessions_of(run_id)
    if not sess:
        return {}
    t0 = datetime.fromisoformat(sess[0]["started"])
    return {int(s["n"]): (datetime.fromisoformat(s["started"]) - t0).total_seconds() / 3600 for s in sess}


def fig06_memory_night(d: Data) -> dict:
    picks = [("2026-12-11-1919-m1pro-16g-parson-json-patch-multi-pi-fast", "Bonsai Q2_0 · fast, 7.2 h (11 Dec)"),
             ("2026-12-15-0059-m1pro-16g-parson-json-patch-multi-pi-qwen4", "Qwen4 · fast, 1.8 h (15 Dec)")]
    rows = []
    for run_id, label in picks:
        starts = _timeline(d, run_id)
        for m in d.memory:
            if m["run"] != run_id or int(m["session"]) not in starts:
                continue
            h = starts[int(m["session"])] + num(m["s"], 0) / 3600
            for key, name in (("wired_gb", "wired"), ("available_gb", "available"), ("swap_gb", "swap")):
                if num(m[key]) is not None:
                    rows.append({"run": label, "hours": round(h, 3), "measure": name, "gb": num(m[key]),
                                 "session": int(m["session"])})
    measures = ["wired", "available", "swap"]
    return base(
        "A night of memory",
        "The same hard problem (parson-json-patch, task loop): memory sampled every minute, sessions back to back",
        data={"values": rows},
        facet={"row": {"field": "run", "type": "nominal", "title": None, "sort": [p[1] for p in picks]}},
        resolve={"scale": {"x": "independent"}},
        spec={"width": 600, "height": 150, "layer": [
            {"mark": {"type": "line", "strokeWidth": 1.5},
             "encoding": {"x": {"field": "hours", "type": "quantitative", "title": "hours since the run started"},
                          "y": {"field": "gb", "type": "quantitative", "title": "GB", "scale": {"domain": [0, 16]}},
                          "color": {"field": "measure", "type": "nominal", "title": None,
                                    "scale": {"domain": measures, "range": [MAUVE, GREEN, MAROON]}},
                          "detail": {"field": "session"},
                          "tooltip": tip(("measure", "nominal"), ("gb", "quantitative"), ("hours", "quantitative"),
                                         ("session", "quantitative"))}},
            {"mark": {"type": "rule", "strokeDash": [6, 4], "strokeWidth": 1.5},
             "encoding": {"y": {"datum": 13.3}}},
        ]})


def fig07_where_time_goes(d: Data) -> dict:
    tot = defaultdict(lambda: defaultdict(float))
    for r in d.samples():
        secs = num(r["hours"], 0) * 3600
        dec, pre = num(r["decode_seconds"], 0), num(r["prefill_seconds"], 0)
        share = num(r["reasoning_share"], 0)
        m = MODEL_NAMES[r["model"]]
        tot[m]["thinking (reasoning tokens)"] += dec * share
        tot[m]["writing (answer and tool calls)"] += dec * (1 - share)
        tot[m]["reading prompts"] += pre
        tot[m]["tools, start-up, other"] += max(secs - dec - pre, 0)
    parts = list(next(iter(tot.values())).keys()) if tot else []
    rows = []
    for m, parts_ in tot.items():
        whole = sum(parts_.values())
        for i, (p, v) in enumerate(parts_.items()):
            rows.append({"model": m, "part": p, "order": i, "share": v / whole, "hours": round(v / 3600, 1)})
    return base(
        "Where an hour goes",
        "Share of wall time over all showdown runs: generating (split into thinking and writing), reading prompts, the rest",
        width=560, height={"step": 34}, data={"values": rows},
        mark={"type": "bar", "cornerRadius": 0, "stroke": BASE, "strokeWidth": 2},
        encoding={"y": {"field": "model", "type": "nominal", "title": None},
                  "x": {"field": "share", "type": "quantitative", "stack": "normalize", "title": None,
                        "axis": {"format": "%"}},
                  "color": {"field": "part", "type": "nominal", "title": None,
                            "scale": {"domain": parts, "range": [MAUVE, GREEN, MAROON, OTHER]}},
                  "order": {"field": "order"},
                  "tooltip": tip(("model", "nominal"), ("part", "nominal"),
                                 ({"field": "share", "type": "quantitative", "format": ".0%"}, None),
                                 ("hours", "quantitative"))})


def fig08_tricks(d: Data) -> dict:
    drafts = _bench_series(d, [
        ("2026-12-15-0914", "fast-ptq1", "Bonsai, no drafts"), ("2026-12-15-1852", "fast-mtp", "Bonsai, MTP drafts"),
        ("2026-12-15-0931", "fast-ngram", "Bonsai, n-gram drafts"),
        ("2026-12-16-1834", "fast", "Qwen4, no drafts"), ("2026-12-16-1839", "mtp-qwen4", "Qwen4, MTP 2 tokens"),
        ("2026-12-16-1844", "mtp1-qwen4", "Qwen4, MTP 1 token")])
    for r in drafts:
        r["model"] = r["series"].split(",")[0]
        v = r["series"].split(", ")[1]
        r["variant"] = "no drafts" if v == "no drafts" else ("n-gram drafts" if "n-gram" in v else "MTP drafts")
    cpu = []
    for prefix, profile, layers in (("2026-12-14-2334", "qwen4-cpu6", 6), ("2026-12-16-0407", "fast-qwen4", 8),
                                    ("2026-12-14-2320", "qwen4", 10), ("2026-12-14-2327", "lite", 18)):
        for b in d.benches:
            if b["bench"].startswith(prefix) and b["profile"] == profile and num(b["decode_tps"]):
                cpu.append({"layers": layers, "tokens": num(b["prompt_tokens"]), "tok_s": num(b["decode_tps"]),
                            "wired": num(b["peak_wired_gb"]), "paged_in": num(b["paged_in_gb"])})
    left = {
        "title": {"text": "Speculative drafts", "fontSize": 12, "subtitle": "decode tokens per second by prompt size"},
        "data": {"values": drafts}, "width": 300, "height": 220,
        "mark": {"type": "line", "point": {"size": 50}},
        "encoding": {"x": {"field": "tokens", "type": "quantitative", "title": "prompt tokens", "axis": {"format": "~s"}},
                     "y": {"field": "tok_s", "type": "quantitative", "title": "tokens per second",
                           "scale": {"domain": [0, 25]}},
                     "color": {"field": "model", "type": "nominal", "scale": MODEL_SCALE, "title": None,
                               "legend": {"orient": "bottom", "direction": "vertical"}},
                     "strokeDash": {"field": "variant", "type": "nominal", "title": None,
                                    "scale": {"domain": ["no drafts", "MTP drafts", "n-gram drafts"],
                                              "range": [[1, 0], [6, 3], [2, 2]]},
                                    "legend": {"orient": "bottom", "direction": "vertical", "symbolType": "stroke",
                                               "symbolStrokeWidth": 2, "symbolSize": 400}},
                     "detail": {"field": "series"},
                     "tooltip": tip(("series", "nominal"), ("tokens", "quantitative"), ("tok_s", "quantitative"),
                                    ("wired", "quantitative"))}}
    right = {
        "title": {"text": "Qwen4: experts kept on the CPU", "fontSize": 12,
                  "subtitle": "decode at a 4K prompt; label: GB read back from the SSD"},
        "data": {"values": cpu}, "width": 260, "height": 220,
        "transform": [{"filter": "datum.tokens < 5000"}],
        "layer": [{"mark": {"type": "bar", "color": QWEN4}}, {
            "mark": {"type": "text", "dy": -8},
            "encoding": {"text": {"field": "paged_in", "type": "quantitative", "format": ".1f"}}}],
        "encoding": {"x": {"field": "layers", "type": "ordinal", "title": "layers of experts on the CPU",
                           "axis": {"labelAngle": 0}},
                     "y": {"field": "tok_s", "type": "quantitative", "title": "tokens per second",
                           "scale": {"domain": [0, 30]}},
                     "tooltip": tip(("layers", "ordinal"), ("tokens", "quantitative"), ("tok_s", "quantitative"),
                                    ("wired", "quantitative"), ("paged_in", "quantitative"))}}
    return base("Tricks that didn't pay",
                "Drafting tokens made both models slower on the M1 Pro; for Qwen4, more experts on the GPU help only while memory lasts",
                hconcat=[left, right], resolve={"scale": {"color": "independent"}})


# -- 3 showdown --------------------------------------------------------------------
def _cells(d: Data) -> dict[str, dict[str, list[dict]]]:
    """Every sample of each problem cell, by model: {cell label: {"bonsai": [runs], "qwen4": [runs]}}."""
    cells: dict[str, dict[str, list[dict]]] = defaultdict(lambda: defaultdict(list))
    for r in sorted(d.samples(), key=lambda r: r["started"]):
        cells[cell_label(r)][r["model"]].append(r)
    return cells


def gmean(values: list[float]) -> float:
    return math.exp(sum(math.log(v) for v in values) / len(values))


def _pairs(d: Data) -> dict[str, dict[str, dict]]:
    """Cells both models completed (a run that stopped at a full context didn't do the job):
    per model the geometric mean of hours, tokens and speed
    over its samples, and how many there were."""
    out = {}
    for label, by_model in _cells(d).items():
        by_model = {m: [r for r in runs if r["status"] == "complete"] for m, runs in by_model.items()}
        if not all(by_model.get(m) for m in ("bonsai", "qwen4")):
            continue
        out[label] = {m: {"hours": gmean([num(r["hours"]) for r in runs]),
                          "tokens": gmean([num(r["output_tokens"]) for r in runs]),
                          "speed": gmean([num(r["avg_tok_per_s"]) for r in runs if num(r["avg_tok_per_s"])] or [1]),
                          "n": len(runs)} for m, runs in by_model.items()}
    return out


def fig09_time_and_tokens(d: Data) -> dict:
    samples, means, order = [], [], []
    cells = _cells(d)
    for label in sorted(cells, key=lambda c: (" · task loop" in c, c)):
        by_model = cells[label]
        order.append(label)
        for m, runs in by_model.items():
            for r in runs:
                samples.append({"cell": label, "model": MODEL_NAMES[m], "hours": num(r["hours"]),
                                "tokens": num(r["output_tokens"]), "run": r["run"],
                                "checks": f"{r['score_passed']}/{r['score_total']}",
                                "started": r["started"][:10]})
            means.append({"cell": label, "model": MODEL_NAMES[m], "n": len(runs),
                          "hours": round(gmean([num(r["hours"]) for r in runs]), 2),
                          "tokens": round(gmean([num(r["output_tokens"]) for r in runs]))})
    y = {"field": "cell", "type": "nominal", "title": None, "sort": order}

    def panel(field: str, title: str, axis_title: str, domain: list, values: list, fmt: str) -> dict:
        x = {"field": field, "type": "quantitative", "title": axis_title,
             "scale": {"type": "log", "domain": domain}, "axis": {"values": values, "format": fmt, "grid": True}}
        return {
            "title": {"text": title, "fontSize": 13, "subtitle": ""}, "width": 300, "height": {"step": 30},
            "layer": [
                {"data": {"values": means}, "mark": {"type": "line", "color": SURFACE2, "strokeWidth": 3},
                 "encoding": {"y": y, "x": x, "detail": {"field": "cell"}}},
                {"data": {"values": samples}, "mark": {"type": "point", "size": 40, "filled": False,
                                                       "strokeWidth": 1.5, "opacity": 0.75},
                 "encoding": {"y": y, "x": x,
                              "color": {"field": "model", "type": "nominal", "scale": MODEL_SCALE, "title": None},
                              "tooltip": tip(("cell", "nominal"), ("model", "nominal"), ("started", "nominal"),
                                             ("hours", "quantitative"), ("tokens", "quantitative"),
                                             ("checks", "nominal"), ("run", "nominal"))}},
                {"data": {"values": means}, "mark": {"type": "point", "size": 110},
                 "encoding": {"y": y, "x": x,
                              "color": {"field": "model", "type": "nominal", "scale": MODEL_SCALE, "title": None},
                              "tooltip": tip(("cell", "nominal"), ("model", "nominal"), ("n", "quantitative"),
                                             ("hours", "quantitative"), ("tokens", "quantitative"))}},
            ]}
    left = panel("hours", "Wall time", "hours (log scale)", [0.08, 8], [0.1, 0.25, 0.5, 1, 2, 4, 8], "~g")
    right = panel("tokens", "Tokens generated", "output tokens, reasoning included (log scale)",
                  [2000, 250000], [3000, 10000, 30000, 100000, 200000], "~s")
    right["layer"] = [dict(layer, encoding=dict(layer["encoding"], y=dict(y, axis=None))) for layer in right["layer"]]
    return base(
        "Same job, both models",
        ["Every showdown problem: each run a ring, the geometric mean of a model's runs a dot. Qwen4 is ahead on",
         "time almost everywhere; on tokens, the gap is smaller and depends on the problem"],
        hconcat=[left, right], spacing=16)


def fig10_speed_or_tokens(d: Data) -> dict:
    parts, times, order = [], [], []
    for label, pair in sorted(_pairs(d).items(), key=lambda kv: -kv[1]["bonsai"]["hours"] / kv[1]["qwen4"]["hours"]):
        b, q = pair["bonsai"], pair["qwen4"]
        speed, tokens, time = q["speed"] / b["speed"], b["tokens"] / q["tokens"], b["hours"] / q["hours"]
        order.append(label)
        runs = f"Bonsai {b['n']}, Qwen4 {q['n']}"
        for i, (part, v) in enumerate((("generates faster", speed), ("needs fewer tokens", tokens))):
            parts.append({"cell": label, "part": part, "order": i, "log2": math.log2(v), "times": round(v, 2),
                          "runs": runs})
        times.append({"cell": label, "log2": math.log2(time), "times": round(time, 2), "runs": runs,
                      "label": f"{time:.1f}×"})
    ticks = [-2, -1, 0, 1, 2, 3]
    x = {"field": "log2", "type": "quantitative", "title": "Qwen4 against Bonsai (log scale)",
         "scale": {"domain": [-2, 3.6]},
         "axis": {"values": ticks, "grid": True,
                  "labelExpr": "datum.value >= 0 ? pow(2, datum.value) + '×' : '1/' + pow(2, -datum.value)"}}
    y = {"field": "cell", "type": "nominal", "title": None, "sort": order}
    return base(
        "Why Qwen4 finishes sooner",
        ["For each problem both models finished (geometric means over the runs): Qwen4 generates about a third",
         "faster everywhere; the rest is how many tokens each needs, which swings both ways. Diamond: the result"],
        width=500, height={"step": 28},
        layer=[
            {"data": {"values": parts}, "mark": {"type": "bar", "cornerRadius": 0, "stroke": BASE, "strokeWidth": 1},
             "encoding": {"y": y, "x": dict(x), "color": {"field": "part", "type": "nominal", "title": None,
                                                          "scale": {"domain": ["generates faster", "needs fewer tokens"],
                                                                    "range": [MAUVE, GREEN]}},
                          "order": {"field": "order"},
                          "tooltip": tip(("cell", "nominal"), ("part", "nominal"), ("times", "quantitative"),
                                         ("runs", "nominal"))}},
            {"data": {"values": [{"x": 0}]}, "mark": {"type": "rule", "color": OVERLAY1},
             "encoding": {"x": {"field": "x", "type": "quantitative"}}},
            {"data": {"values": times}, "mark": {"type": "point", "size": 110, "color": TEXT, "shape": "diamond",
                                                  "strokeWidth": 1.5},
             "encoding": {"y": y, "x": {"field": "log2", "type": "quantitative"},
                          "tooltip": tip(("cell", "nominal"), ({"field": "times", "type": "quantitative",
                                                                "title": "times sooner"}, None), ("runs", "nominal"))}},
            {"data": {"values": times}, "mark": {"type": "text", "align": "right", "color": TEXT, "fontWeight": 600},
             "encoding": {"y": y, "x": {"value": 500}, "text": {"field": "label"}}},
            {"data": {"values": [{"t": "sooner"}]}, "mark": {"type": "text", "align": "right", "baseline": "bottom",
                                                             "color": SUBTEXT0},
             "encoding": {"x": {"value": 500}, "y": {"value": -6}, "text": {"field": "t"}}},
        ])


def fig11_single_or_loop(d: Data) -> dict:
    rows = []
    for r in d.showdown():
        if r["profile"] != "fast" or r["problem"] in ("parson-json-pointer", "parson-json-patch", "orderdesk-refactor",
                                                      "ledger-import-vague"):
            continue
        rows.append({"problem": SHORT_PROBLEM.get(r["problem"], r["problem"]), "model": MODEL_NAMES[r["model"]],
                     "mode": "one session" if r["mode"] == "single" else "task loop",
                     "hours": num(r["hours"]), "score": num(r["score"]),
                     "text": f"{r['score_passed']}/{r['score_total']}", "status": r["status"], "run": r["run"]})
    return base(
        "One session or the task loop",
        "The same problems in one session and in the task loop (fast profile). Hollow: some hidden checks failed",
        data={"values": rows},
        facet={"column": {"field": "model", "type": "nominal", "title": None}},
        spec={"width": 300, "height": {"step": 40}, "layer": [
            {"mark": {"type": "line", "color": AXIS, "strokeWidth": 2},
             "encoding": {"y": {"field": "problem", "type": "nominal", "title": None},
                          "x": {"field": "hours", "type": "quantitative", "title": "hours"},
                          "detail": {"field": "problem"}}},
            {"mark": {"type": "point", "size": 90},
             "encoding": {"y": {"field": "problem", "type": "nominal"},
                          "x": {"field": "hours", "type": "quantitative"},
                          "color": {"field": "model", "type": "nominal", "scale": MODEL_SCALE, "legend": None},
                          "shape": {"field": "mode", "type": "nominal", "title": None,
                                    "scale": {"domain": ["one session", "task loop"], "range": ["circle", "square"]}},
                          "fillOpacity": {"condition": {"test": "datum.score == 1", "value": 1}, "value": 0},
                          "stroke": {"field": "model", "type": "nominal", "scale": MODEL_SCALE, "legend": None},
                          "tooltip": tip(("problem", "nominal"), ("mode", "nominal"), ("hours", "quantitative"),
                                         ("text", "nominal"), ("status", "nominal"), ("run", "nominal"))}},
            *({"transform": [{"filter": f"datum.mode == '{mode}'"}],
               "mark": {"type": "text", "fontSize": 10, "baseline": "middle", "dy": dy, "color": INK2},
               "encoding": {"y": {"field": "problem", "type": "nominal"},
                            "x": {"field": "hours", "type": "quantitative"}, "text": {"field": "text"}}}
              for mode, dy in (("one session", -13), ("task loop", 13))),
        ]})


def fig16_vague(d: Data) -> dict:
    runs = [r for r in d.runs if r["problem"] == "ledger-import-vague" and r["status"] == "complete"]
    runs.sort(key=lambda r: r["started"])
    names = {}
    for r in runs:
        names[r["run"]] = f"{MODEL_NAMES.get(r['model'], r['model'])} ({datetime.fromisoformat(r['started']):%-d %b})" \
                          f" {r['score_passed']}/{r['score_total']}"
    rows, order = [], []
    for c in d.checks:
        if c["run"] in names and c["group"]:
            key = f"{c['group']}: {c['check']}"
            if key not in order:
                order.append(key)
            rows.append({"run": names[c["run"]], "check": key, "group": c["group"],
                         "result": "passed" if c["result"] == "ok" else "failed"})
    return base(
        "What a vague request gets",
        ["ledger-import-vague asks only to make two bank exports import. 4 checks test that; 16 test what a careful",
         "developer would also do: formats it implies, bad input, and tests and docs"],
        data={"values": rows}, width={"step": 110}, height={"step": 18},
        encoding={"y": {"field": "check", "type": "nominal", "title": None, "sort": order,
                        "axis": {"labelLimit": 420}},
                  "x": {"field": "run", "type": "nominal", "title": None, "sort": list(names.values()),
                        "axis": {"orient": "top", "labelAngle": 0, "labelLimit": 160}}},
        layer=[
            {"mark": {"type": "rect", "cornerRadius": 3, "stroke": BASE, "strokeWidth": 2},
             "encoding": {"color": {"field": "result", "type": "nominal", "title": None,
                                    "scale": {"domain": ["passed", "failed"], "range": [GREEN_DIM, RED_DIM]}},
                          "tooltip": tip(("run", "nominal"), ("check", "nominal"), ("result", "nominal"))}},
            {"mark": {"type": "text", "fontSize": 12},
             "encoding": {"text": {"condition": {"test": "datum.result == 'passed'", "value": "✓"}, "value": "✗"},
                          "color": {"condition": {"test": "datum.result == 'passed'", "value": GREEN},
                                    "value": RED}}},
        ])


# -- 4 agent behaviour ---------------------------------------------------------------
def fig12_anatomy(d: Data) -> dict:
    picks = [r for r in d.showdown() if r["problem"] == "parson-json-pointer" and r["mode"] == "multi"]
    picks.sort(key=lambda r: r["model"])
    rows, labels = [], []
    for r in picks:
        name = f"{MODEL_NAMES[r['model']]}: {r['score_passed']}/{r['score_total']} in {float(r['hours']):.1f} h"
        starts = _timeline(d, r["run"])
        for s in d.sessions_of(r["run"]):
            n = int(s["n"])
            labels.append({"run": name, "h": starts[n], "task": s["task"],
                           "full": s["context_full"] == "True", "nudged": s["nudged"] == "True",
                           "title": s["title"], "minutes": round(num(s["seconds"], 0) / 60)})
        for st in d.steps:
            if st["run"] == r["run"] and num(st["context"]) and int(st["session"]) in starts:
                rows.append({"run": name, "h": round(starts[int(st["session"])] + num(st["t"], 0) / 3600, 4),
                             "context": num(st["context"]), "session": int(st["session"]), "model": MODEL_NAMES[r["model"]]})
    order = sorted({x["run"] for x in rows})
    return base(
        "Anatomy of a task run",
        "The medium problem on both models: each session's context as it grows, a fresh session per task (labels: the task)",
        facet={"row": {"field": "run", "type": "nominal", "title": None, "sort": order}},
        data={"values": rows + [dict(lb, kind="label") for lb in labels]},
        resolve={"scale": {"x": "shared"}},
        spec={"width": 620, "height": 150, "layer": [
            {"transform": [{"filter": "datum.kind != 'label'"}],
             "mark": {"type": "area", "opacity": 0.12, "line": {"strokeWidth": 1.5}},
             "encoding": {"x": {"field": "h", "type": "quantitative", "title": "hours since the run started"},
                          "y": {"field": "context", "type": "quantitative", "title": "context tokens",
                                "scale": {"domain": [0, 49152]}, "axis": {"format": "~s", "values": [0, 16384, 32768, 49152]}},
                          "color": {"field": "model", "type": "nominal", "scale": MODEL_SCALE, "legend": None},
                          "detail": {"field": "session"}}},
            {"mark": {"type": "rule", "strokeDash": [6, 4], "strokeWidth": 1.5},
             "encoding": {"y": {"datum": 0.8 * 49152}}},
            {"transform": [{"filter": "datum.kind == 'label' && datum.task == 'T0'"}],
             "mark": {"type": "text", "align": "right", "baseline": "bottom", "dy": -2, "fontSize": 10},
             "encoding": {"x": {"value": 620}, "y": {"datum": 0.8 * 49152},
                          "text": {"value": "80%: bonsai nudges the agent to wrap up"}}},
            {"transform": [{"filter": "datum.kind == 'label'"}],
             "mark": {"type": "text", "align": "left", "dx": 2, "baseline": "top", "fontSize": 10},
             "encoding": {"x": {"field": "h", "type": "quantitative"}, "y": {"datum": 49152},
                          "text": {"field": "task"},
                          "tooltip": tip(("task", "nominal"), ("title", "nominal"), ("minutes", "quantitative"),
                                         ("nudged", "nominal"), ("full", "nominal"))}},
        ]})


def fig13_plans(d: Data) -> dict:
    picked = {r["run"]: r for r in d.samples() if r["mode"] == "multi"}
    counts = Counter(t["run"] for t in d.tasks if t["run"] in picked and t["task"] != "T0")
    rows = [{"problem": SHORT_PROBLEM.get(picked[k]["problem"], picked[k]["problem"]),
             "model": MODEL_NAMES[picked[k]["model"]], "tasks": n, "run": k} for k, n in counts.items()]
    return base(
        "How each model plans",
        "Tasks the planning session (T0) wrote for each problem in the task loop, one dot per run",
        data={"values": rows}, width=420, height=240,
        mark={"type": "point", "size": 90},
        encoding={"y": {"field": "problem", "type": "nominal", "title": None},
                  "x": {"field": "tasks", "type": "quantitative", "title": "tasks planned", "scale": {"zero": True}},
                  "yOffset": {"field": "model", "type": "nominal", "scale": {"paddingInner": 0.4}},
                  "color": {"field": "model", "type": "nominal", "scale": MODEL_SCALE, "title": None},
                  "tooltip": tip(("run", "nominal"), ("tasks", "quantitative"))})


def fig14_tools(d: Data) -> dict:
    picked = {r["run"]: MODEL_NAMES[r["model"]] for r in d.samples()}
    counts = Counter()
    errors = Counter()
    for st in d.steps:
        m = picked.get(st["run"])
        if m is None or not st["tools"]:
            continue
        for tool in st["tools"].split(";"):
            tool = tool if tool in ("bash", "read", "edit", "write") else "other"
            counts[(m, tool)] += 1
        errors[m] += int(st["tool_errors"] or 0)
    tools = ["read", "bash", "edit", "write", "other"]
    totals = Counter()
    for (m, _), n in counts.items():
        totals[m] += n
    rows = [{"model": f"{m} ({totals[m]} calls, {errors[m] / totals[m]:.0%} errors)", "tool": t, "calls": n,
             "order": tools.index(t)} for (m, t), n in counts.items()]
    return base(
        "What the agent does with its tools",
        "Tool calls in all showdown runs, by kind",
        data={"values": rows}, width=560, height={"step": 34},
        mark={"type": "bar", "cornerRadius": 0, "stroke": BASE, "strokeWidth": 2},
        encoding={"y": {"field": "model", "type": "nominal", "title": None, "axis": {"labelLimit": 300}},
                  "x": {"field": "calls", "type": "quantitative", "stack": "normalize", "title": None,
                        "axis": {"format": "%"}},
                  "color": {"field": "tool", "type": "nominal", "title": None,
                            "scale": {"domain": tools, "range": [GREEN, MAUVE, YELLOW, MAROON, OTHER]}},
                  "order": {"field": "order"},
                  "tooltip": tip(("model", "nominal"), ("tool", "nominal"), ("calls", "quantitative"))})


def fig15_thinking(d: Data) -> dict:
    picked = {r["run"]: MODEL_NAMES[r["model"]] for r in d.samples()}
    agg = defaultdict(lambda: [0, 0, 0])
    for st in d.steps:
        m = picked.get(st["run"])
        ctx = num(st["context"])
        if m is None or not ctx:
            continue
        b = min(int(ctx // 8192) * 8, 40)
        a = agg[(m, b)]
        a[0] += num(st["reasoning_chars"], 0)
        a[1] += num(st["text_chars"], 0)
        a[2] += 1
    rows = [{"model": m, "depth": f"{b}-{b + 8}K", "from": b,
             "share": round(r / (r + t), 3) if r + t else None, "steps": n}
            for (m, b), (r, t, n) in agg.items() if n >= 20]
    return base(
        "Thinking at depth",
        "Share of each step's generated text that is reasoning, by how full the context was (showdown runs; buckets with 20+ steps)",
        data={"values": rows}, width=520, height=260,
        mark={"type": "line", "point": {"size": 60}},
        encoding={"x": {"field": "from", "type": "quantitative", "title": "context when the step started (K tokens)"},
                  "y": {"field": "share", "type": "quantitative", "title": "reasoning share of generated text",
                        "axis": {"format": "%"}, "scale": {"domain": [0, 1]}},
                  "color": {"field": "model", "type": "nominal", "scale": MODEL_SCALE, "title": None},
                  "tooltip": tip(("model", "nominal"), ("depth", "nominal"), ("share", "quantitative"),
                                 ("steps", "quantitative"))})


# -- 5 energy ----------------------------------------------------------------------
def fig17_energy_per_job(d: Data) -> dict:
    rows = [{"model": MODEL_NAMES[r["model"]], "hours": num(r["hours"]), "wh": num(r["energy_wh"]),
             "watts": num(r["avg_power_w"]), "peak": num(r["peak_power_w"]),
             "cell": cell_label(r), "run": r["run"]}
            for r in d.runs if num(r["energy_wh"]) and num(r["hours"]) and r["model"] in MODEL_NAMES
            and r["status"] in ("complete", "stopped", "failed") and num(r["hours"]) > 0.1]
    top = max([r["hours"] for r in rows] or [1]) * 1.08
    iso = [{"w": w, "hours": h, "wh": w * h} for w in (25, 40) for h in (0, top)]
    watts = d.watts()
    return base(
        "Qwen4 finishes sooner and draws less",
        ["Energy the whole Mac used per finished eval run, against its wall time (runs since power logging began",
         f"on 17 Dec). Bonsai's dense 27B keeps the GPU busier: {watts.get('bonsai', 0):.0f} W on average, "
         f"Qwen4 {watts.get('qwen4', 0):.0f} W"],
        width=520, height=320,
        layer=[
            {"data": {"values": iso}, "mark": {"type": "line", "color": SURFACE2, "strokeWidth": 1, "strokeDash": [4, 4]},
             "encoding": {"x": {"field": "hours", "type": "quantitative"}, "y": {"field": "wh", "type": "quantitative"},
                          "detail": {"field": "w"}}},
            {"data": {"values": [i for i in iso if i["hours"]]},
             "mark": {"type": "text", "align": "left", "dx": 4, "color": OVERLAY1},
             "encoding": {"x": {"field": "hours", "type": "quantitative"}, "y": {"field": "wh", "type": "quantitative"},
                          "text": {"field": "label"}},
             "transform": [{"calculate": "datum.w + ' W'", "as": "label"}]},
            {"data": {"values": rows}, "mark": {"type": "point", "size": 90},
             "encoding": {"x": {"field": "hours", "type": "quantitative", "title": "hours",
                                "scale": {"domain": [0, top], "nice": False}},
                          "y": {"field": "wh", "type": "quantitative", "title": "Wh, whole Mac"},
                          "color": {"field": "model", "type": "nominal", "scale": MODEL_SCALE, "title": None},
                          "tooltip": tip(("cell", "nominal"), ("model", "nominal"), ("hours", "quantitative"),
                                         ("wh", "quantitative"), ("watts", "quantitative"), ("peak", "quantitative"),
                                         ("run", "nominal"))}},
        ])


def fig18_project_energy(d: Data) -> dict:
    watts = d.watts()
    fallback = sum(watts.values()) / len(watts) if watts else 25.0
    days: dict[tuple[str, str], list[float]] = defaultdict(lambda: [0.0, 0.0])   # (day, engine) -> [measured, estimated]
    for r in d.runs:
        h = num(r["hours"], 0)
        if r["model"] not in MODEL_NAMES or not h or not r["started"]:
            continue
        key = (r["started"][:10], engine(r))
        if num(r["energy_wh"]):
            days[key][0] += num(r["energy_wh"])
        else:
            days[key][1] += h * watts.get(r["model"], fallback)
    for b in d.benches:
        secs = num(b["wall_s"], 0) + num(b["load_s"], 0)
        if b["model"] in MODEL_NAMES and secs and b["started"]:
            days[(b["started"][:10], engine(b))][1] += secs / 3600 * watts.get(b["model"], fallback)
    rows = []
    for (day, eng), (meas, est) in days.items():
        for kind, wh in (("measured", meas), ("estimated", est)):
            if wh:
                rows.append({"day": day, "engine": eng, "kind": kind, "kwh": round(wh / 1000, 3)})
    total = sum(r["kwh"] for r in rows)
    measured = sum(r["kwh"] for r in rows if r["kind"] == "measured")
    w = ", ".join(f"{MODEL_NAMES[m]} {v:.0f} W" for m, v in sorted(watts.items()))
    return base(
        f"The whole project: about {total:.0f} kWh",
        [f"Energy of every local eval run and benchmark, per day: {measured:.1f} kWh measured since 17 Dec, the rest",
         f"estimated from each run's hours at the average draw measured for its model ({w}; Bonsai's older Q2_0",
         "runs at the same). Not counted: the Mac idling, and cloud-model runs. Outlined: estimated"],
        data={"values": rows}, width=620, height=260,
        mark={"type": "bar", "cornerRadiusEnd": 3, "strokeWidth": 1.5},
        encoding={"x": {"field": "day", "type": "ordinal", "title": None,
                        "axis": {"labelExpr": "timeFormat(toDate(datum.value + 'T12:00'), '%-d %b')", "labelAngle": 0}},
                  "y": {"field": "kwh", "type": "quantitative", "stack": "zero", "title": "kWh per day"},
                  "color": {"field": "engine", "type": "nominal", "scale": ENGINE_SCALE, "title": None},
                  "stroke": {"field": "engine", "type": "nominal", "scale": ENGINE_SCALE, "title": None},
                  "fillOpacity": {"field": "kind", "type": "nominal", "title": None,
                                  "scale": {"domain": ["measured", "estimated"], "range": [1, 0.22]},
                                  "legend": {"symbolStrokeColor": SUBTEXT0, "symbolFillColor": SUBTEXT0}},
                  "order": {"field": "kind", "sort": "descending"},
                  "tooltip": tip(("day", "nominal"), ("engine", "nominal"), ("kind", "nominal"),
                                 ("kwh", "quantitative"))})


FIGURES = [fig01_reference_job, fig02_decode_over_time, fig03_night_shift, fig04_speed_by_context,
           fig05_memory_budget, fig06_memory_night, fig07_where_time_goes, fig08_tricks, fig09_time_and_tokens,
           fig10_speed_or_tokens, fig11_single_or_loop, fig12_anatomy, fig13_plans, fig14_tools, fig15_thinking,
           fig16_vague, fig17_energy_per_job, fig18_project_energy]

PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>bonsai-mac: figures</title>
<script src="https://cdn.jsdelivr.net/npm/vega@6"></script>
<script src="https://cdn.jsdelivr.net/npm/vega-lite@6"></script>
<script src="https://cdn.jsdelivr.net/npm/vega-embed@7"></script>
<style>
 :root {{ color-scheme: dark; }}
 body {{ font-family: {font}; color: {text}; background: {crust}; margin: 0; padding: 40px 32px; }}
 main {{ max-width: 1100px; margin: 0 auto; }}
 h1 {{ font-size: 24px; font-weight: 600; margin: 0 0 6px; }}
 p.lead {{ color: {subtext}; margin: 0 0 32px; }}
 figure {{ background: {base}; border: 1px solid {surface0}; border-radius: 12px; margin: 0 0 28px;
          padding: 20px; overflow-x: auto; }}
 figcaption {{ color: {overlay}; font-size: 12px; margin-top: 10px; }}
 figcaption a {{ color: {overlay}; }}
 .vega-embed summary {{ opacity: .5; }}
 noscript, .error {{ color: {red}; }}
</style></head><body><main>
<h1>Ternary Bonsai 2.5 and Qwen4 on a 16 GB Mac</h1>
<p class="lead">{count} figures from {runs} runs and {benches} benchmark rows, built {built}. Hover for details;
the ⋯ menu of each figure saves it as SVG or PNG.</p>
<noscript>The figures need JavaScript.</noscript>
{figures}
<script>
// The specs are in the page, so it works from a file:// URL as well as on a server
for (const el of document.querySelectorAll("figure[data-n]")) {{
  const spec = JSON.parse(document.getElementById("spec-" + el.dataset.n).textContent);
  vegaEmbed(el.querySelector("div"), spec, {{actions: {{export: true, source: true, compiled: false, editor: true}},
    renderer: "svg", theme: undefined}}).catch(err => {{
      el.querySelector("div").innerHTML = '<p class="error">' + err + '</p>'; }});
}}
</script></main></body></html>
"""

# vega-cli renders the same specs to files; canvas is what vl2png draws with
NPX = ["npx", "--yes", "-p", "vega@6", "-p", "vega-lite@6", "-p", "vega-cli@6", "-p", "canvas@3"]


def write_images(specs: list[Path], out: Path) -> int:
    """SVG and PNG (2x) of each spec, with vega-cli through npx (Node needed, not Python)."""
    out.mkdir(parents=True, exist_ok=True)
    failed = 0
    for spec in specs:
        stem = spec.name[:-len(".vl.json")]
        for tool, ext, extra in (("vl2svg", "svg", []), ("vl2png", "png", ["-s", "2"])):
            try:
                res = subprocess.run(NPX + [tool, *extra, str(spec)], capture_output=True, timeout=300)
            except FileNotFoundError:
                print("--images needs Node's npx (brew install node); the page works without it", file=sys.stderr)
                return 1
            except subprocess.TimeoutExpired:
                res = None
            if res is None or res.returncode or not res.stdout:
                failed += 1
                why = res.stderr.decode(errors="replace").strip().splitlines()[-1:] if res else ["timed out"]
                print(f"  {stem}.{ext}: failed ({' '.join(why)})", file=sys.stderr)
                continue
            (out / f"{stem}.{ext}").write_bytes(res.stdout)
    return failed


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--no-extract", action="store_true", help="use build/figures/data as it is")
    ap.add_argument("--images", action="store_true",
                    help="also write site/img/NN-name.svg and .png (needs Node's npx; slow the first time)")
    ap.add_argument("only", nargs="*", help="figure numbers to build (default: all)")
    a = ap.parse_args(argv)
    if not a.no_extract:
        subprocess.run([sys.executable, str(HERE / "extract.py")], check=True)
    d = Data()
    specs_dir = SITE / "specs"
    specs_dir.mkdir(parents=True, exist_ok=True)
    if not a.only:   # figures renumbered or removed leave no stale files behind
        for old in [*specs_dir.glob("*.vl.json"), *(SITE / "img").glob("*.*")]:
            old.unlink()
    blocks, written = [], []
    for i, fn in enumerate(FIGURES, 1):
        if a.only and str(i) not in a.only and f"{i:02d}" not in a.only:
            continue
        spec = fn(d)
        name = f"{i:02d}-{fn.__name__.split('_', 1)[1].replace('_', '-')}.vl.json"
        text = json.dumps(spec, indent=1, ensure_ascii=False)
        (specs_dir / name).write_text(text + "\n")
        written.append(specs_dir / name)
        inline = json.dumps(spec, ensure_ascii=False).replace("</", "<\\/")   # safe inside <script>
        blocks.append(f'<figure data-n="{i}"><div></div>'
                      f'<script type="application/json" id="spec-{i}">{inline}</script>'
                      f'<figcaption>{i}. <a href="specs/{name}">{html.escape(name)}</a></figcaption></figure>')
    page = PAGE.format(font=html.escape(FONT, quote=False), text=TEXT, subtext=SUBTEXT0, overlay=OVERLAY1,
                       base=BASE, crust=CRUST, surface0=SURFACE0, red=RED, count=len(blocks),
                       runs=len(d.runs), benches=len(d.benches), built=datetime.now().strftime("%-d %b %Y %H:%M"),
                       figures="\n".join(blocks))
    (SITE / "index.html").write_text(page)
    try:
        shown = SITE.relative_to(ROOT)
    except ValueError:
        shown = SITE
    print(f"wrote {shown}/index.html and {len(blocks)} specs")
    if a.images:
        failed = write_images(written, SITE / "img")
        print(f"wrote {shown}/img/" + (f" ({failed} failed)" if failed else ""))
        return 1 if failed else 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
