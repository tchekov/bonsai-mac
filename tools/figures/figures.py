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
from datetime import datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DATA = ROOT / "build" / "figures" / "data"
SITE = ROOT / "build" / "figures" / "site"
SCHEMA = "https://vega.github.io/schema/vega-lite/v6.json"

# -- look ---------------------------------------------------------------------------
# Dark, in Catppuccin Mocha (https://catppuccin.com/palette): the post's own colours.
# Bonsai is blue and Qwen4 peach in every figure; Bonsai's older Q2_0 file on Homebrew's
# llama.cpp a deep teal, Qwen3.8 27B (in the cloud) yellow. Other categories take PARTS in this
# order (mauve, yellow, maroon, sage,
# then grey for "other"). Every pair that shares a figure was checked with the dataviz
# skill's colour-vision simulation (OKLab ΔE under deutan and protan vision): Catppuccin's
# pastels sit close in lightness, so blue and mauve, green and yellow, or green and peach
# look alike to a red-green-weak eye and never share a figure. Marks are also labelled or
# tooltipped, so colour is never the only key.
FONT = 'Inter, system-ui, -apple-system, "Segoe UI", sans-serif'
BASE, MANTLE, CRUST = "#1e1e2e", "#181825", "#11111b"
SURFACE0, SURFACE1, SURFACE2 = "#313244", "#45475a", "#585b70"
OVERLAY0, OVERLAY1 = "#6c7086", "#7f849c"
SUBTEXT0, SUBTEXT1, TEXT = "#a6adc8", "#bac2de", "#cdd6f4"
BLUE, PEACH, GREEN, MAUVE = "#89b4fa", "#fab387", "#a6e3a1", "#cba6f7"
YELLOW, MAROON, RED, TEAL = "#f9e2af", "#eba0ac", "#f38ba8", "#94e2d5"
SAGE = "#7da87e"                      # Catppuccin green, 30% towards the base: apart from maroon's lightness
QWEN4_PAGED = "#8c695b"               # peach at half strength: Qwen4's experts in pageable memory
DEEP_TEAL = "#2fa79a"                 # Catppuccin teal, darker and more saturated: less glare on the base
INK, INK2, GRID, AXIS = TEXT, SUBTEXT0, SURFACE0, SURFACE1
BONSAI, QWEN4, BONSAI_OLD, QWEN38 = BLUE, PEACH, DEEP_TEAL, YELLOW
PARTS = [MAUVE, YELLOW, MAROON, SAGE]
GREEN_DIM, RED_DIM = "#404f4b", "#53394c"     # green and red a quarter strength on the base: cell fills
OTHER = OVERLAY1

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
               "symbolStrokeWidth": 2, "labelLimit": 0, "columnPadding": 16,
               "layout": {"top": {"anchor": "start", "direction": "vertical", "margin": 6}}},   # one row each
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
ENGINE_SCALE = {"domain": ["Bonsai, Q2_0 on Homebrew's llama.cpp", "Bonsai, PrismML build", "Qwen4"],
                "range": [BONSAI_OLD, BONSAI, QWEN4]}
ENGINE_MODELS = ("bonsai", "qwen4")     # the local models figures by setup (1-3, 16) show
LOCAL_NAMES = {"bonsai": "Bonsai", "qwen4": "Qwen4"}
# The final evaluation round: both models on every problem, then second samples
FINAL_SUITES = ("16g-defaults", "16g-vague-prompt", "16g-single-session", "16g-variety", "16g-hard",
                "16g-repeats")
NEW_QUANTS = ("PTQ1_0", "UD-IQ2_XXS")
MODEL_NAMES = {"bonsai": "Bonsai", "qwen4": "Qwen4"}
# Qwen3.8 27B, the full-precision model Bonsai compresses, ran the parson problems in the
# cloud (suite cloud-qwen3.8-27b): figure 17 sets it next to the Mac's two models
CLOUD_SUITE, CLOUD_NAME = "cloud-qwen3.8-27b", "Qwen3.8 27B (cloud)"
THREE_SCALE = {"domain": ["Bonsai", "Qwen4", CLOUD_NAME], "range": [BONSAI, QWEN4, QWEN38]}
PARSON = ("parson-array-find", "parson-json-pointer", "parson-json-patch")
SHORT_PROBLEM = {
    "parson-array-find": "array-find", "parson-json-pointer": "json-pointer", "parson-json-patch": "json-patch",
    "orderdesk-refactor": "orderdesk", "sqlite-reports": "sqlite-reports", "signup-a11y": "signup-a11y",
    "semver-tests": "semver-tests", "sales-report": "sales-report", "ledger-import-vague": "ledger (vague)",
}
ONE, LOOP = "One session", "Task loop"     # header rows that split a figure's problems by mode
HOURS_AXIS = {"type": "log", "domain": [0.08, 8]}
HOURS_TICKS = [0.1, 0.25, 0.5, 1, 2, 4, 8]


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

    def _final(self, r: dict) -> bool:
        return (r["dev"] == "0" and r["suite"] in FINAL_SUITES and r["model"] in MODEL_NAMES
                and r["quant"] in NEW_QUANTS)

    def final(self) -> list[dict]:
        """The final round's latest run of each problem, mode, profile and model (an
        interrupted one only if nothing else exists)."""
        cells: dict[tuple, list[dict]] = defaultdict(list)
        for r in self.runs:
            if self._final(r) and r["status"] != "running":
                cells[(r["problem"], r["mode"], r["profile"], r["model"])].append(r)
        out = []
        for runs in cells.values():
            runs.sort(key=lambda r: (r["status"] != "interrupted", r["started"]))
            out.append(runs[-1])
        return out

    def samples(self) -> list[dict]:
        """Every run of the final round that got somewhere: all samples of each cell."""
        return [r for r in self.runs
                if self._final(r) and r["status"] in ("complete", "stopped", "failed")
                and num(r["output_tokens"], 0) > 0]

    def watts(self) -> dict[str, float]:
        """Average draw of the whole Mac per model, over the runs that measured it (W)."""
        acc = defaultdict(lambda: [0.0, 0.0])
        for r in self.runs:
            if num(r["energy_wh"]) and num(r["hours"]) and r["model"] in ENGINE_MODELS:
                acc[r["model"]][0] += num(r["energy_wh"])
                acc[r["model"]][1] += num(r["hours"])
        return {m: wh / h for m, (wh, h) in acc.items() if h}

    def sessions_of(self, run_id: str) -> list[dict]:
        return [s for s in self.sessions if s["run"] == run_id]


def engine(r: dict) -> str:
    if r["model"] == "qwen4":
        return "Qwen4"
    return ENGINE_SCALE["domain"][0] if r["quant"] == "Q2_0" else ENGINE_SCALE["domain"][1]


def row_label(r: dict) -> str:
    """The problem's short name; a profile other than the task default in brackets."""
    name = SHORT_PROBLEM.get(r["problem"], r["problem"])
    return name + (f" ({r['profile']})" if r["profile"] not in ("fast", "") else "")


def group(r: dict) -> str:
    return ONE if r["mode"] == "single" else LOOP


def rid(key: tuple) -> str:
    """A row's value on a y_rows() axis: "Task loop|json-pointer", shown as json-pointer."""
    return f"{key[0]}|{key[1]}"


def rows_domain(keys, sort=None) -> list[str]:
    """y domain for (group, row) keys: one session's rows, then the task loop's (as rid())."""
    out = []
    for g in (ONE, LOOP):
        rows = [row for gg, row in keys if gg == g]
        out += [rid((g, row)) for row in sorted(rows, key=(lambda row: sort((g, row))) if sort else None)]
    return out


def y_rows(domain: list[str], axis: bool = True) -> dict:
    """A band y over rows_domain(), labelled with the problem alone."""
    ax = {"labelLimit": 200, "labelExpr": "split(datum.value, '|')[1]"} if axis else None
    return {"field": "row", "type": "nominal", "title": None, "scale": {"domain": domain}, "axis": ax}


def _group_rows(domain: list[str]) -> dict[str, list[str]]:
    return {g: [r for r in domain if r.startswith(g + "|")] for g in (ONE, LOOP)}


def header_rule(domain: list[str], width: int, axis: bool = True) -> list[dict]:
    """A thin line across the plot between one session's rows and the task loop's."""
    groups = _group_rows(domain)
    if not groups[ONE] or not groups[LOOP]:
        return []
    return [{"data": {"values": [{"row": groups[LOOP][0]}]},
             "mark": {"type": "rule", "color": SURFACE2, "strokeWidth": 1},
             "encoding": {"y": dict(y_rows(domain, axis=axis), bandPosition=0),
                          "x": {"value": -6}, "x2": {"value": width + 24}}}]


def group_labels(domain: list[str], width: int, axis: bool = True) -> list[dict]:
    """"One session" and "Task loop" right of the plot, turned, in the middle of their rows."""
    marks = []
    for g, rows in _group_rows(domain).items():
        if rows:
            n = len(rows)
            marks.append({"row": rows[n // 2], "label": g, "at": 0.5 if n % 2 else 0.0})
    return [{"data": {"values": [m]}, "mark": {"type": "text", "angle": 90, "align": "center", "baseline": "middle",
                                               "color": SUBTEXT1, "fontWeight": 600},
             "encoding": {"y": dict(y_rows(domain, axis=axis), bandPosition=m["at"]), "x": {"value": width + 14},
                          "text": {"field": "label"}}} for m in marks]


def row_bands(domain: list[str], width: int, step: int, axis: bool = True) -> list[dict]:
    """A faint band behind every other row, so a problem's marks read as one line. Light
    and see-through, so the grid stays visible under it. step is the figure's row height:
    a rect beside point marks is otherwise drawn 18 px tall from the row's top."""
    rows = [{"row": r} for i, r in enumerate(domain) if i % 2 == 0]
    return [{"data": {"values": rows}, "mark": {"type": "rect", "strokeWidth": 0, "color": TEXT, "opacity": 0.045,
                                              "height": step},
             "encoding": {"y": y_rows(domain, axis=axis), "x": {"value": 0}, "x2": {"value": width}}}]


def tip(*fields) -> list[dict]:
    return [{"field": f, "type": t} if isinstance(f, str) else f for f, t in fields]


def base(title: str, subtitle: str | list[str], **kw) -> dict:
    spec = {"$schema": SCHEMA, "title": {"text": title, "subtitle": subtitle}, "config": CONFIG}
    spec.update(kw)
    return spec


# -- 1 story ------------------------------------------------------------------------
MILESTONES = [   # (date, label, label row); figures 1 and 2 mark the same days
    ("2026-12-06T00:00", "Pi harness", 0),
    ("2026-12-08T00:00", "f16 cache", 0),
    ("2026-12-14T12:00", "Qwen4", 1),
    ("2026-12-15T09:00", "PrismML build", 0),
]


def _milestones(skip: tuple = ()) -> list[dict]:
    marks = [{"date": t, "label": lb, "row": row} for t, lb, row in MILESTONES if lb not in skip]
    return [
        {"data": {"values": marks}, "mark": {"type": "rule", "strokeDash": [6, 4], "strokeWidth": 1.5},
         "encoding": {"x": {"field": "date", "type": "temporal"}}},
        *({"data": {"values": [m for m in marks if m["row"] == row]},
           "mark": {"type": "text", "align": "left", "dx": 4, "baseline": "top", "color": INK2},
           "encoding": {"x": {"field": "date", "type": "temporal"}, "y": {"value": 4 + 16 * row},
                        "text": {"field": "label"}}} for row in (0, 1)),
    ]


DAY_AXIS = {"format": "%-d %b", "tickCount": "day", "labelAngle": 0}


REFERENCE_UNTIL = "2026-12-17"     # figure 1 ends with the final round's own runs, before the second samples


def fig01_reference_job(d: Data) -> dict:
    rows = []
    for r in d.runs:
        if (r["problem"] != "parson-json-pointer" or r["mode"] != "multi" or r["model"] not in ENGINE_MODELS
                or r["started"] >= REFERENCE_UNTIL
                or r["status"] not in ("complete", "stopped", "failed")
                or num(r["score_total"], 0) - num(r["score_passed"], 0) > 5):   # crashed checks, broken runs
            continue
        rows.append({"started": r["started"], "hours": num(r["hours"]), "engine": engine(r),
                     "passed": num(r["score_passed"]) == 44,
                     "hidden tests": f"{r['score_passed']}/{r['score_total']}", "setup": r["setup"],
                     "harness": r["harness"], "bonsai": r["bonsai"], "run": r["run"]})
    y = {"field": "hours", "type": "quantitative", "scale": {"type": "log", "domain": [0.5, 16]},
         "title": "hours (log scale)", "axis": {"values": [0.5, 1, 2, 4, 8, 16]}}
    point = {"x": {"field": "started", "type": "temporal", "title": None, "axis": DAY_AXIS,
                   "scale": {"domainMax": {"year": 2026, "month": 12, "date": 17}}}, "y": y,
             "color": {"field": "engine", "type": "nominal", "scale": ENGINE_SCALE, "title": None},
             "tooltip": tip(("setup", "nominal"), ("harness", "nominal"), ("hours", "quantitative"),
                            ("hidden tests", "nominal"), ("bonsai", "nominal"), ("run", "nominal"))}
    return base(
        "From 14 hours to under one",
        "The same job, every finished run with at most 5 failed hidden tests. Hollow: some failed",
        width=620, height=320,
        layer=[*_milestones(),
               {"data": {"values": rows}, "mark": {"type": "point", "size": 90, "filled": False, "strokeWidth": 2},
                "encoding": point},
               {"data": {"values": rows}, "transform": [{"filter": "datum.passed"}],
                "mark": {"type": "point", "size": 90, "filled": True, "strokeWidth": 2}, "encoding": point}])


def fig02_decode_over_time(d: Data) -> dict:
    rows = [{"started": r["started"], "tok_s": num(r["avg_tok_per_s"]), "engine": engine(r),
             "kv": f"{r['kv']} cache", "setup": r["setup"], "run": r["run"], "problem": r["problem"]}
            for r in d.runs if num(r["avg_tok_per_s"]) and r["model"] in ENGINE_MODELS and r["kv"] in ("f16", "q4_0")]
    return base(
        "From 5 tokens per second to 18",
        "Generation speed of each run, averaged over the run",
        width=620, height=280,
        layer=[*_milestones(skip=("Pi harness",)), {
            "data": {"values": rows}, "mark": {"type": "point", "size": 60},
            "encoding": {
                "x": {"field": "started", "type": "temporal", "title": None, "axis": DAY_AXIS},
                "y": {"field": "tok_s", "type": "quantitative", "title": "tokens per second",
                      "scale": {"domain": [0, 24]}, "axis": {"values": [0, 4, 8, 12, 16, 20]}},
                "color": {"field": "engine", "type": "nominal", "scale": ENGINE_SCALE, "title": None},
                "shape": {"field": "kv", "type": "nominal", "title": None,
                          "scale": {"domain": ["f16 cache", "q4_0 cache"], "range": ["circle", "triangle-up"]},
                          "legend": {"symbolFillColor": SUBTEXT1, "symbolStrokeColor": SUBTEXT1}},
                "tooltip": tip(("setup", "nominal"), ("tok_s", "quantitative"), ("kv", "nominal"),
                               ("problem", "nominal"), ("run", "nominal")),
            }}],
        resolve={"legend": {"color": "independent", "shape": "independent"}})


def fig03_night_shift(d: Data) -> dict:
    bars = []
    for r in d.runs:
        secs = num(r["hours"], 0) * 3600
        if not r["started"] or secs < 120 or r["model"] not in ENGINE_MODELS:   # cloud models: not the Mac's work
            continue
        start = datetime.fromisoformat(r["started"])
        end = start + timedelta(seconds=secs)
        cur = start
        while cur < end:
            day_end = datetime(cur.year, cur.month, cur.day) + timedelta(days=1)
            stop = min(end, day_end)
            bars.append({"day": cur.strftime("%Y-%m-%d"), "from": cur.hour + cur.minute / 60,
                         "to": (stop - datetime(cur.year, cur.month, cur.day)).total_seconds() / 3600,
                         "engine": engine(r),
                         "run": r["run"], "status": r["status"]})
            cur = stop
    days = sorted({b["day"] for b in bars})
    hours = sum(b["to"] - b["from"] for b in bars)
    y = {"field": "day", "type": "ordinal", "title": None, "sort": days,
         "axis": {"labelExpr": "timeFormat(toDate(datum.value + 'T12:00'), '%a %-d %b')"}}
    return base(
        "The Mac's night shift",
        f"Every eval run ({round(hours)} machine-hours), by day and hour",
        width=620, height={"step": 22},
        layer=[
            {"data": {"values": bars}, "mark": {"type": "bar", "cornerRadius": 2, "height": 12},
             "encoding": {"y": y, "x": {"field": "from", "type": "quantitative", "title": "hour of day",
                                        "scale": {"domain": [0, 24]}, "axis": {"values": list(range(0, 25, 3))}},
                          "x2": {"field": "to"},
                          "color": {"field": "engine", "type": "nominal", "scale": ENGINE_SCALE, "title": None},
                          "tooltip": tip(("run", "nominal"), ("status", "nominal"))}},
        ])


# -- 2 speed and memory --------------------------------------------------------------
def _bench_series(d: Data, picks: list[tuple[str, str, str]]) -> list[dict]:
    """picks: (bench file prefix, profile, series name)."""
    rows = []
    for prefix, profile, name in picks:
        for b in d.benches:
            if b["bench"].startswith(prefix) and b["profile"] == profile and num(b["decode_tps"]):
                rows.append({"series": name, "tokens": num(b["prompt_tokens"]), "tok_s": num(b["decode_tps"]),
                             "wired": num(b["peak_wired_gb"]), "paged_in": num(b["paged_in_gb"]),
                             "bench": b["bench"]})
    return rows


def fig04_speed_by_context(d: Data) -> dict:
    panels = [   # (title, [(bench prefix, profile, series)], colours)
        ("Cache type (Q2_0 weights)", [
            ("2026-12-03-1329", "fast", "f16"), ("2026-12-03-1358", "q8-64k", "q8_0"),
            ("2026-12-03-1813", "long", "q4_0")], [YELLOW, MAUVE, MAROON]),
        ("Weights and build (48K, f16 cache)", [
            ("2026-12-15-1833", "fast", "Q2_0, Homebrew"), ("2026-12-15-0900", "fast-prism", "Q2_0, PrismML"),
            ("2026-12-15-0956", "fast-pq2", "PQ2_0, PrismML"), ("2026-12-15-0914", "fast-ptq1", "PTQ1_0, PrismML")],
         [BONSAI_OLD, MAROON, YELLOW, BONSAI]),
    ]
    charts = []
    for title, picks, colors in panels:
        rows = _bench_series(d, picks)
        names = [p[2] for p in picks]
        charts.append({
            "title": {"text": title, "fontSize": 12, "fontWeight": 600, "subtitle": ""},
            "data": {"values": rows}, "width": 300, "height": 220,
            "mark": {"type": "line", "point": {"size": 50}},
            "encoding": {
                "x": {"field": "tokens", "type": "quantitative", "title": "prompt tokens",
                      "axis": {"format": "~s"}},
                "y": {"field": "tok_s", "type": "quantitative", "title": "tokens per second",
                      "scale": {"domain": [0, 18]}},
                "color": {"field": "series", "type": "nominal", "title": None,
                          "scale": {"domain": names, "range": colors},
                          "legend": {"orient": "bottom", "direction": "vertical"}},
                "tooltip": tip(("series", "nominal"), ("tokens", "quantitative"), ("tok_s", "quantitative"),
                               ("wired", "quantitative"), ("bench", "nominal")),
            }})
    return base("Speed falls with context",
                "Bonsai's decode speed after prompts of different sizes, by cache type (left) and by weights and build (right)",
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
    parts = ["macOS (idle)", "weights", "KV cache", "compute buffers, other", "experts on the CPU (not wired)",
             "free"]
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
        paged = cpu * 0.23
        values = [idle, w, cache, other, paged, max(16 - wired - paged, 0)]
        for i, (part, v) in enumerate(zip(parts, values)):
            rows.append({"profile": label, "part": part, "order": i, "gb": round(v, 2), "wired": wired})
    return base(
        "Fitting into 16 GB",
        ["Peak wired memory per profile. Weights and cache estimated from their sizes, the rest measured. Qwen4",
         "also needs memory that isn't wired: the experts it runs on the CPU, and the rows of its 11.5 GB",
         "n-gram table it reads from the SSD"],
        width=560, height={"step": 30},
        layer=[
            {"data": {"values": rows}, "mark": {"type": "bar", "cornerRadius": 0, "stroke": BASE,
                                                "strokeWidth": 2},
             "encoding": {
                 "y": {"field": "profile", "type": "nominal", "title": None, "sort": None},
                 "x": {"field": "gb", "type": "quantitative", "stack": "zero", "title": "GB",
                       "scale": {"domain": [0, 16]}, "axis": {"values": [0, 2, 4, 6, 8, 10, 12, 14, 16]}},
                 "color": {"field": "part", "type": "nominal", "title": None,
                           "scale": {"domain": parts, "range": [OTHER, MAUVE, YELLOW, SAGE, QWEN4_PAGED, SURFACE1]}},
                 "order": {"field": "order"},
                 "tooltip": tip(("profile", "nominal"), ("part", "nominal"), ("gb", "quantitative"),
                                ("wired", "quantitative")),
             }},
            {"data": {"values": [{"x": 13.3}]}, "mark": {"type": "rule", "strokeDash": [6, 4], "strokeWidth": 1.5},
             "encoding": {"x": {"field": "x", "type": "quantitative"}}},
            {"data": {"values": [{"x": 13.3, "t": "slows sharply past ~13.3 GB"}]},
             "mark": {"type": "text", "align": "left", "dx": 4, "baseline": "bottom"},
             "encoding": {"x": {"field": "x", "type": "quantitative"}, "y": {"value": -4}, "text": {"field": "t"}}},
        ])


def fig06_where_time_goes(d: Data) -> dict:
    tot = defaultdict(lambda: defaultdict(float))
    for r in d.samples():
        secs = num(r["hours"], 0) * 3600
        dec, pre = num(r["decode_seconds"], 0), num(r["prefill_seconds"], 0)
        share = num(r["reasoning_share"], 0)
        m = MODEL_NAMES[r["model"]]
        tot[m]["thinking"] += dec * share
        tot[m]["writing (answers, tool calls)"] += dec * (1 - share)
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
        "Share of wall time over every run of the final evaluation round",
        width=560, height={"step": 34}, data={"values": rows},
        mark={"type": "bar", "cornerRadius": 0, "stroke": BASE, "strokeWidth": 2},
        encoding={"y": {"field": "model", "type": "nominal", "title": None},
                  "x": {"field": "share", "type": "quantitative", "stack": "normalize", "title": None,
                        "axis": {"format": "%"}},
                  "color": {"field": "part", "type": "nominal", "title": None,
                            "scale": {"domain": parts, "range": [MAUVE, YELLOW, MAROON, OTHER]}},
                  "order": {"field": "order"},
                  "tooltip": tip(("model", "nominal"), ("part", "nominal"),
                                 ({"field": "share", "type": "quantitative", "format": ".0%"}, None),
                                 ("hours", "quantitative"))})


def fig07_tricks(d: Data) -> dict:
    """Both panels: decode speed at a ~4K prompt, as bars on the same scale: the mean of
    every benchmark of the setting."""
    picks = [("2026-12-15-0914", "fast-ptq1", "Bonsai, no drafts"), ("2026-12-15-1852", "fast-mtp", "Bonsai, MTP"),
             ("2026-12-15-0931", "fast-ngram", "Bonsai, n-gram"), ("2026-12-16-1834", "fast", "Qwen4, no drafts"),
             ("2026-12-16-1839", "mtp-qwen4", "Qwen4, MTP (2 tokens)"),
             ("2026-12-16-1844", "mtp1-qwen4", "Qwen4, MTP (1 token)")]
    drafts = [r for r in _bench_series(d, picks) if r["tokens"] < 5000]
    for r in drafts:
        r["model"] = r["series"].split(",")[0]
    order = [p[2] for p in picks]
    cpu = []          # every Qwen4 benchmark of a 48K (or 16K) f16 window without drafts, at a 4K prompt
    for b in d.benches:
        layers = num(b["cpu_moe"])
        if (b["model"] == "qwen4" and num(b["decode_tps"]) and 3000 < num(b["prompt_tokens"], 0) < 5000
                and layers and b["kv"] == "f16" and not b["spec"] and num(b["context"]) in (16384, 49152)):
            cpu.append({"layers": f"{layers} layers", "n": layers, "tok_s": num(b["decode_tps"]),
                        "paged_in": num(b["paged_in_gb"], 0), "bench": b["bench"], "profile": b["profile"]})
    for n in {c["n"] for c in cpu}:
        same = [c for c in cpu if c["n"] == n]
        gb = sum(c["paged_in"] for c in same) / len(same)
        for c in same:
            c["label"] = f"{gb:.1f} GB read"
    cpu_order = [f"{n} layers" for n in sorted({c["n"] for c in cpu})]
    x = {"field": "tok_s", "type": "quantitative", "title": "tokens per second", "scale": {"domain": [0, 30]}}

    def panel(title, rows, y, yorder, color, labels):
        enc_y = {"field": y, "type": "nominal", "title": None, "sort": yorder,
                 "axis": {"labelLimit": 220, "minExtent": 150}}       # both plots start at the same x
        return {
            "title": {"text": title, "fontSize": 12, "subtitle": "", "frame": "group"},
            "width": 300, "height": {"step": 26},
            "layer": [
                {"data": {"values": rows}, "mark": {"type": "bar", "cornerRadiusEnd": 4},
                 "encoding": {"y": enc_y, "x": dict(x, aggregate="mean"), "color": color,
                              "tooltip": tip(({"field": "tok_s", "aggregate": "mean", "type": "quantitative",
                                               "format": ".1f", "title": "tokens per second"}, None),
                                             ({"field": "tok_s", "aggregate": "count", "type": "quantitative",
                                               "title": "benchmarks"}, None))}},
                {"data": {"values": labels}, "mark": {"type": "text", "align": "left", "dx": 6, "color": SUBTEXT1},
                 "encoding": {"y": enc_y, "x": x, "text": {"field": "label"}}},
            ]}

    def labels(rows, y, text):
        out = {}
        for r in rows:
            top = out.get(r[y], {}).get("tok_s", 0)
            out[r[y]] = {y: r[y], "tok_s": max(top, r["tok_s"]), "label": text(r)}
        return list(out.values())
    left = panel("Drafting tokens ahead", drafts, "series", order,
                 {"field": "model", "type": "nominal", "scale": MODEL_SCALE, "legend": None},
                 labels(drafts, "series", lambda r: f"{r['tok_s']:.1f}"))
    right = panel("Qwen4: layers whose experts stay on the CPU", cpu, "layers", cpu_order, {"value": QWEN4},
                  labels(cpu, "layers", lambda r: r["label"]))
    return base("Tricks that didn't pay",
                ["Decode speed at a 4K prompt (the mean of every benchmark). Drafts slowed both models down.",
                 "For Qwen4, average speed was lower when more data had to be read back from the SSD"],
                vconcat=[left, right], spacing=28, resolve={"scale": {"color": "independent"}})


# -- 3 the final evaluation round -----------------------------------------------------
def _cells(d: Data) -> dict[tuple, dict[str, list[dict]]]:
    """Every sample of each problem cell, by model: {(group, row): {"bonsai": [runs], "qwen4": [runs]}}."""
    cells: dict[tuple, dict[str, list[dict]]] = defaultdict(lambda: defaultdict(list))
    for r in sorted(d.samples(), key=lambda r: r["started"]):
        cells[(group(r), row_label(r))][r["model"]].append(r)
    return cells


def gmean(values: list[float]) -> float:
    return math.exp(sum(math.log(v) for v in values) / len(values))


def _pairs(d: Data) -> dict[tuple, dict[str, dict]]:
    """Cells both models completed (a run that stopped at a full context didn't do the job):
    per model the geometric mean of hours, tokens and speed over its samples, and how many."""
    out = {}
    for key, by_model in _cells(d).items():
        by_model = {m: [r for r in runs if r["status"] == "complete"] for m, runs in by_model.items()}
        if not all(by_model.get(m) for m in ("bonsai", "qwen4")):
            continue
        out[key] = {m: {"hours": gmean([num(r["hours"]) for r in runs]),
                        "tokens": gmean([num(r["output_tokens"]) for r in runs]),
                        "speed": gmean([num(r["avg_tok_per_s"]) for r in runs if num(r["avg_tok_per_s"])] or [1]),
                        "n": len(runs)} for m, runs in by_model.items()}
    return out


ROW_STEP = 28
# Point marks with a yOffset sit at the band's start plus the offset: the two models a few
# pixels either side of the row's middle, where the connecting rule runs
MODEL_OFFSET = {"field": "model", "type": "nominal",
                "scale": {"domain": ["Bonsai", "Qwen4"], "range": [ROW_STEP / 2 - 4, ROW_STEP / 2 + 4]}}


def _time_tokens(d: Data):
    """Fig 8's data: each run, each model's geometric mean, connectors, and the y domain."""
    samples, means, conns = [], [], []
    cells = _cells(d)
    for (g, row), by_model in cells.items():
        for m, runs in by_model.items():
            for r in runs:
                samples.append({"row": rid((g, row)), "problem": row, "model": MODEL_NAMES[m], "hours": num(r["hours"]),
                                "tokens": num(r["output_tokens"]), "run": r["run"],
                                "hidden tests": f"{r['score_passed']}/{r['score_total']}",
                                "started": r["started"][:10]})
            means.append({"row": rid((g, row)), "problem": row, "model": MODEL_NAMES[m], "runs": len(runs),
                          "hours": round(gmean([num(r["hours"]) for r in runs]), 2),
                          "tokens": round(gmean([num(r["output_tokens"]) for r in runs]))})
    for row in {m["row"] for m in means}:
        pair = [m for m in means if m["row"] == row]
        if len(pair) == 2:
            conns.append({"row": row, **{f"{k}_{i}": p[k] for i, p in enumerate(pair) for k in ("hours", "tokens")}})
    domain = rows_domain(cells.keys())
    return samples, means, conns, domain


def _dumbbell(domain, samples, means, conns, x: dict, field: str, width: int, axis: bool = True) -> list[dict]:
    """A connector between the two models' means, a ring per run and a dot per mean, the
    models a few pixels apart so equal values don't hide each other."""
    y = y_rows(domain, axis)
    xs = dict(x, field=field)
    return [
        *header_rule(domain, width, axis),
        {"data": {"values": conns}, "mark": {"type": "rule", "color": SURFACE2, "strokeWidth": 3},
         "encoding": {"y": y, "x": dict(xs, field=f"{field}_0"), "x2": {"field": f"{field}_1"}}},
        {"data": {"values": samples}, "mark": {"type": "point", "size": 40, "filled": False, "strokeWidth": 1.5,
                                               "opacity": 0.8},
         "encoding": {"y": y, "x": xs, "yOffset": MODEL_OFFSET,
                      "color": {"field": "model", "type": "nominal", "scale": MODEL_SCALE, "title": None},
                      "tooltip": tip(("problem", "nominal"), ("model", "nominal"), ("started", "nominal"),
                                     ("hours", "quantitative"), ("tokens", "quantitative"),
                                     ("hidden tests", "nominal"), ("run", "nominal"))}},
        {"data": {"values": means}, "mark": {"type": "point", "size": 110},
         "encoding": {"y": y, "x": xs, "yOffset": MODEL_OFFSET,
                      "color": {"field": "model", "type": "nominal", "scale": MODEL_SCALE, "title": None},
                      "tooltip": tip(("problem", "nominal"), ("model", "nominal"), ("runs", "quantitative"),
                                     ("hours", "quantitative"), ("tokens", "quantitative"))}},
    ]


TOKENS_PER_HOUR = 30000     # fig 8 lines up its token axis with its hours axis at this rate


def fig08_time_and_tokens(d: Data) -> dict:
    """Per problem a line of hours (circles, bottom axis) and one of tokens (squares, top
    axis), on one log scale where 1 hour sits at 30K tokens; each model's mean only."""
    _, means, conns, domain = _time_tokens(d)
    both = {c["row"] for c in conns}            # only problems both models ran
    means = [m for m in means if m["row"] in both]
    domain = [r for r in domain if r in both]
    measures = ["hours (bottom axis)", "tokens (top axis)"]
    long_m, long_c = [], []
    for r in means:
        for measure, key, div in ((measures[0], "hours", 1), (measures[1], "tokens", TOKENS_PER_HOUR)):
            long_m.append(dict(r, measure=measure, pos=r[key] / div, slot=f"{measure}, {r['model']}"))
    for c in conns:
        long_c.append({"row": c["row"], "slot": f"{measures[0]}, between", "lo": c["hours_0"], "hi": c["hours_1"]})
        long_c.append({"row": c["row"], "slot": f"{measures[1]}, between", "lo": c["tokens_0"] / TOKENS_PER_HOUR,
                       "hi": c["tokens_1"] / TOKENS_PER_HOUR})
    y = y_rows(domain)
    # four slots in a 40 px row: hours for Bonsai and Qwen4, then tokens; connectors between each pair
    slots = [f"{m}, {k}" for m in measures for k in ("Bonsai", "between", "Qwen4")]
    off = {"field": "slot", "type": "nominal", "scale": {"domain": slots, "range": [8, 32], "padding": 0}}
    scale = HOURS_AXIS
    shape = {"field": "measure", "type": "nominal", "title": None,
             "scale": {"domain": measures, "range": ["circle", "square"]},
             "legend": {"symbolFillColor": SUBTEXT1, "symbolStrokeColor": SUBTEXT1}}
    color = {"field": "model", "type": "nominal", "scale": MODEL_SCALE, "title": None}
    tips = tip(("problem", "nominal"), ("model", "nominal"), ("hours", "quantitative"), ("tokens", "quantitative"))
    width = 560
    return base(
        "Time and tokens for each problem",
        f"The geometric mean of each model's runs. On this scale an hour lines up with "
        f"{TOKENS_PER_HOUR // 1000}K tokens",
        width=width, height={"step": 40},
        layer=[
            *row_bands(domain, width, 40),
            *header_rule(domain, width),
            *group_labels(domain, width),
            {"data": {"values": long_c}, "mark": {"type": "rule", "color": SURFACE2, "strokeWidth": 3},
             "encoding": {"y": y, "yOffset": off,
                          "x": {"field": "lo", "type": "quantitative", "scale": scale, "title": "hours (log scale)",
                                "axis": {"values": HOURS_TICKS, "format": "~g", "grid": True, "orient": "bottom"}},
                          "x2": {"field": "hi"}}},
            {"data": {"values": long_m}, "mark": {"type": "point", "size": 100, "filled": True},
             "encoding": {"y": y, "yOffset": off, "color": color, "shape": shape,
                          "tooltip": tips + tip(("runs", "quantitative")),
                          "x": {"field": "pos", "type": "quantitative", "scale": scale,
                                "title": "tokens, thinking included (log scale)",
                                "axis": {"values": HOURS_TICKS, "orient": "top", "grid": False,
                                         "labelExpr": f"format(datum.value * {TOKENS_PER_HOUR}, '.2~s')"}}}},
        ],
        resolve={"axis": {"x": "independent"}})


def fig09_speed_or_tokens(d: Data) -> dict:
    """Wall time ratio = speed ratio × token ratio × the rest, drawn as a waterfall per
    problem: each factor on its own thin bar, starting where the one before ended."""
    parts, totals, keys = [], [], {}
    names = ["generates faster", "needs fewer tokens", "the rest: reading prompts, tools"]
    for key, pair in _pairs(d).items():
        b, q = pair["bonsai"], pair["qwen4"]
        speed, tokens, time = q["speed"] / b["speed"], b["tokens"] / q["tokens"], b["hours"] / q["hours"]
        rest = time / speed / tokens
        keys[key] = time
        runs = f"Bonsai {b['n']}, Qwen4 {q['n']}"
        at = 0.0
        for i, (name, v) in enumerate(zip(names, (speed, tokens, rest))):
            parts.append({"row": rid(key), "problem": key[1], "part": name, "order": i, "from": at, "to": at + math.log2(v),
                          "times": round(v, 2), "runs": runs})
            at += math.log2(v)
        totals.append({"row": rid(key), "problem": key[1], "log2": math.log2(time), "times": round(time, 2), "runs": runs,
                       "label": f"{time:.1f}×", "what": "overall: how much sooner"})
    domain = rows_domain(keys, sort=lambda k: -keys[k])
    y = y_rows(domain)
    ticks = [-2, -1, 0, 1, 2, 3]
    x = {"type": "quantitative", "title": "Qwen4 against Bonsai (log scale)", "scale": {"domain": [-2, 3.6]},
         "axis": {"values": ticks, "grid": True,
                  "labelExpr": "datum.value >= 0 ? pow(2, datum.value) + '×' : '1/' + pow(2, -datum.value)"}}
    width = 500
    return base(
        "Why Qwen4 finishes sooner",
        ["Qwen4 generates about a third faster everywhere; Bonsai sometimes made up part of that by needing",
         "fewer tokens. A factor above 1 means Qwen4 was faster"],
        width=width, height={"step": 30},
        layer=[
            *header_rule(domain, width),
            *group_labels(domain, width),
            {"data": {"values": [{"x": 0}]}, "mark": {"type": "rule", "color": OVERLAY1},
             "encoding": {"x": {"field": "x", "type": "quantitative"}}},
            {"data": {"values": parts}, "mark": {"type": "bar", "cornerRadius": 2},
             "encoding": {"y": y, "yOffset": {"field": "order", "type": "ordinal",
                                      "scale": {"range": [4, 26], "paddingInner": 0.3}},
                          "x": dict(x, field="from"), "x2": {"field": "to"},
                          "color": {"field": "part", "type": "nominal", "title": None,
                                    "scale": {"domain": names, "range": [MAUVE, YELLOW, OVERLAY1]}},
                          "tooltip": tip(("problem", "nominal"), ("part", "nominal"),
                                         ({"field": "times", "type": "quantitative", "title": "factor"}, None),
                                         ("runs", "nominal"))}},
            {"data": {"values": totals}, "mark": {"type": "point", "size": 110, "filled": True, "strokeWidth": 1.5},
             "encoding": {"y": y, "x": {"field": "log2", "type": "quantitative"},
                          "shape": {"field": "what", "type": "nominal", "title": None,
                                    "scale": {"domain": ["overall: how much sooner"], "range": ["diamond"]},
                                    "legend": {"symbolFillColor": TEXT, "symbolStrokeColor": TEXT}},
                          "color": {"value": TEXT},
                          "tooltip": tip(("problem", "nominal"), ({"field": "times", "type": "quantitative",
                                                               "title": "times sooner"}, None), ("runs", "nominal"))}},
            {"data": {"values": totals}, "mark": {"type": "text", "align": "right", "color": TEXT, "fontWeight": 600},
             "encoding": {"y": y, "x": {"value": width}, "text": {"field": "label"}}},
            {"data": {"values": [{"t": "sooner"}]}, "mark": {"type": "text", "align": "right", "baseline": "bottom",
                                                             "color": SUBTEXT0},
             "encoding": {"x": {"value": width}, "y": {"value": -6}, "text": {"field": "t"}}},
        ])


ONE_SESSION, TASK_LOOP = "one session", "task loop"


def fig10_single_or_loop(d: Data) -> dict:
    """Problems with a one-session run, ordered by how many hidden tests that session passed;
    problems only one model ran in one session at the bottom."""
    best = {}      # of several runs, the one that passed the most hidden checks
    for r in d.samples():
        if r["mode"] == "single" and r["profile"] in ("fast", "long"):    # 48K, or more room
            mode = ONE_SESSION
        elif r["mode"] == "multi" and r["profile"] == "fast":
            mode = TASK_LOOP
        else:
            continue
        key = (r["problem"], mode, r["model"])
        if key not in best or (num(r["score_passed"], 0), r["started"]) > (
                num(best[key]["score_passed"], 0), best[key]["started"]):
            best[key] = r
    rows = []
    for (_, mode, _), r in best.items():
        rows.append({"problem": SHORT_PROBLEM.get(r["problem"], r["problem"]), "model": MODEL_NAMES[r["model"]],
                     "mode": mode, "context": f"{num(r['context']) // 1024}K",
                     "hours": num(r["hours"]), "score": num(r["score"], 0),
                     "text": f"{r['score_passed']}/{r['score_total']}", "status": r["status"], "run": r["run"]})
    single = defaultdict(list)
    for r in rows:
        if r["mode"] == ONE_SESSION:
            single[r["problem"]].append(r["score"])
    ran = {(r["problem"], r["model"]) for r in rows if r["mode"] == ONE_SESSION}
    rows = [r for r in rows if (r["problem"], r["model"]) in ran]     # the loop only next to a session
    order = sorted(single, key=lambda p: (len(single[p]) < len(MODEL_NAMES), -sum(single[p]) / len(single[p]), p))
    y = {"field": "problem", "type": "nominal", "title": None, "sort": order}
    x = {"field": "hours", "type": "quantitative", "title": "hours (log scale)", "scale": HOURS_AXIS,
         "axis": {"values": HOURS_TICKS, "format": "~g", "grid": True}}
    return base(
        "One session or the task loop",
        ["The task loop adds overhead, but one session can run out of room before the job is done. Labels:",
         "hidden checks passed; one session: the best run, at 48K or with more room (Qwen4 96K, Bonsai 128K).",
         "Task loop: 48K per task. Hollow: some checks failed"],
        data={"values": rows},
        facet={"column": {"field": "model", "type": "nominal", "title": None}},
        spec={"width": 300, "height": {"step": 40}, "layer": [
            {"mark": {"type": "line", "color": AXIS, "strokeWidth": 2},
             "encoding": {"y": y, "x": x, "detail": {"field": "problem"}}},
            {"mark": {"type": "point", "size": 90},
             "encoding": {"y": y, "x": x,
                          "color": {"field": "model", "type": "nominal", "scale": MODEL_SCALE, "legend": None},
                          "shape": {"field": "mode", "type": "nominal", "title": None,
                                    "scale": {"domain": [ONE_SESSION, TASK_LOOP], "range": ["circle", "square"]},
                                    "legend": {"symbolFillColor": SUBTEXT1, "symbolStrokeColor": SUBTEXT1}},
                          "fillOpacity": {"condition": {"test": "datum.score == 1", "value": 1}, "value": 0},
                          "stroke": {"field": "model", "type": "nominal", "scale": MODEL_SCALE, "legend": None},
                          "tooltip": tip(("problem", "nominal"), ("mode", "nominal"), ("context", "nominal"),
                                         ("hours", "quantitative"),
                                         ("text", "nominal"), ("status", "nominal"), ("run", "nominal"))}},
            *({"transform": [{"filter": f"datum.mode {op} '{TASK_LOOP}'"}],
               "mark": {"type": "text", "fontSize": 10, "baseline": "middle", "dy": dy, "color": INK2},
               "encoding": {"y": y, "x": x, "text": {"field": "text"}}}
              for op, dy in (("!=", -13), ("==", 13))),
        ]})


# -- 4 agent behaviour ---------------------------------------------------------------
def _timeline(d: Data, run_id: str):
    """(start of each session in hours since the run began, by session number)."""
    sess = d.sessions_of(run_id)
    if not sess:
        return {}
    t0 = datetime.fromisoformat(sess[0]["started"])
    return {int(s["n"]): (datetime.fromisoformat(s["started"]) - t0).total_seconds() / 3600 for s in sess}


def _anatomy(d: Data, picks: list[dict], title: str, subtitle: str) -> dict:
    """Each session's context as it grows, per run; task labels where a new task starts;
    marks where bonsai nudged the agent at 80% and where a session ran out of room."""
    window = 49152
    rows, labels, events = [], [], []
    for r in sorted(picks, key=lambda r: r["model"]):
        name = f"{MODEL_NAMES[r['model']]}: {r['score_passed']}/{r['score_total']} in {float(r['hours']):.1f} h"
        starts = _timeline(d, r["run"])
        steps = [st for st in d.steps if st["run"] == r["run"] and num(st["context"]) and int(st["session"]) in starts]
        last_task = None
        for s in d.sessions_of(r["run"]):
            n = int(s["n"])
            if s["task"] != last_task:
                labels.append({"run": name, "h": starts[n], "task": s["task"], "title": s["title"],
                               "minutes": round(num(s["seconds"], 0) / 60)})
            last_task = s["task"]
            mine = [st for st in steps if int(st["session"]) == n]
            if s["nudged"] == "True":
                hit = next((st for st in mine if num(st["context"]) >= 0.8 * window), None)
                if hit:
                    events.append({"run": name, "h": starts[n] + num(hit["t"], 0) / 3600, "context": 0.8 * window,
                                   "event": "nudged to wrap up", "task": s["task"]})
            if s["context_full"] == "True" and mine:
                events.append({"run": name, "h": starts[n] + num(mine[-1]["t"], 0) / 3600,
                               "context": num(mine[-1]["context"]), "event": "context full", "task": s["task"]})
        for st in steps:
            rows.append({"run": name, "h": round(starts[int(st["session"])] + num(st["t"], 0) / 3600, 4),
                         "context": num(st["context"]), "session": int(st["session"]),
                         "model": MODEL_NAMES[r["model"]]})
    order = sorted({x["run"] for x in rows})
    x = {"field": "h", "type": "quantitative", "title": "hours since the run started"}
    ev_scale = {"domain": ["nudged to wrap up", "context full"], "range": ["triangle-down", "cross"]}
    return base(
        title, subtitle,
        facet={"row": {"field": "run", "type": "nominal", "title": None, "sort": order}},
        data={"values": rows + [dict(lb, kind="label") for lb in labels] + [dict(e, kind="event") for e in events]},
        resolve={"scale": {"x": "shared"}},
        spec={"width": 620, "height": 150, "layer": [
            {"transform": [{"filter": "datum.kind == null"}],
             "mark": {"type": "area", "opacity": 0.12, "line": {"strokeWidth": 1.5}},
             "encoding": {"x": x,
                          "y": {"field": "context", "type": "quantitative", "title": "context tokens",
                                "scale": {"domain": [0, window]},
                                "axis": {"format": "~s", "values": [0, 16384, 32768, 49152]}},
                          "color": {"field": "model", "type": "nominal", "scale": MODEL_SCALE, "legend": None},
                          "detail": {"field": "session"}}},
            {"mark": {"type": "rule", "strokeDash": [6, 4], "strokeWidth": 1.5},
             "encoding": {"y": {"datum": 0.8 * window}}},
            {"transform": [{"filter": "datum.kind == 'event'"}],
             "mark": {"type": "point", "size": 70, "filled": True, "color": TEXT, "stroke": BASE, "strokeWidth": 1},
             "encoding": {"x": x, "y": {"field": "context", "type": "quantitative"},
                          "shape": {"field": "event", "type": "nominal", "title": None, "scale": ev_scale,
                                    "legend": {"symbolFillColor": TEXT, "symbolStrokeColor": TEXT} if events else None},
                          "tooltip": tip(("event", "nominal"), ("task", "nominal"), ("h", "quantitative"))}},
            {"transform": [{"filter": "datum.kind == 'label'"}],
             "mark": {"type": "text", "align": "left", "dx": 2, "baseline": "top", "fontSize": 10},
             "encoding": {"x": x, "y": {"datum": window}, "text": {"field": "task"},
                          "tooltip": tip(("task", "nominal"), ("title", "nominal"), ("minutes", "quantitative"))}},
        ]})


def fig11_anatomy(d: Data) -> dict:
    picks = [r for r in d.final() if r["problem"] == "parson-json-pointer" and r["mode"] == "multi"
             and r["profile"] == "fast"]
    return _anatomy(d, picks, "Anatomy of a task run",
                    "The medium problem: each session's context as it grows, a fresh session per task. "
                    "Dashed: 80% full")


def fig12_anatomy_hard(d: Data) -> dict:
    picks = []
    for model in MODEL_NAMES:
        runs = [r for r in d.samples() if r["problem"] == "parson-json-patch" and r["mode"] == "multi"
                and r["profile"] == "fast" and r["model"] == model and r["status"] == "complete"]
        if runs:
            picks.append(max(runs, key=lambda r: r["started"]))
    return _anatomy(d, picks, "Anatomy of the hard problem",
                    "json-patch, each model's latest run. A task that runs out of room carries on in a fresh session")


def fig13_plans(d: Data) -> dict:
    picked = {r["run"]: r for r in d.samples() if r["mode"] == "multi"}
    counts = Counter(t["run"] for t in d.tasks if t["run"] in picked and t["task"] != "T0")
    samples = [{"row": rid((LOOP, row_label(picked[k]))), "problem": row_label(picked[k]), "model": MODEL_NAMES[picked[k]["model"]], "tasks": n, "run": k,
                "started": picked[k]["started"][:10], "hours": num(picked[k]["hours"]),
                "tokens": num(picked[k]["output_tokens"]),
                "hidden tests": f"{picked[k]['score_passed']}/{picked[k]['score_total']}"}
               for k, n in counts.items()]
    by = defaultdict(list)
    for s in samples:
        by[(s["row"], s["model"])].append(s["tasks"])
    means = [{"row": row, "model": m, "tasks": round(sum(v) / len(v), 1), "runs": len(v)} for (row, m), v in by.items()]
    conns = []
    for row in {m["row"] for m in means}:
        pair = sorted((m for m in means if m["row"] == row), key=lambda m: m["model"])
        if len(pair) == 2:
            conns.append({"row": row, "tasks_0": pair[0]["tasks"], "tasks_1": pair[1]["tasks"]})
    domain = rows_domain({(LOOP, s["problem"]) for s in samples})
    x = {"type": "quantitative", "title": "tasks planned", "scale": {"domain": [0, 18]},
         "axis": {"grid": True}}
    return base(
        "Qwen4 plans more tasks for most problems",
        "Tasks the planning session wrote for each problem. Each run a ring, each model's mean a dot",
        width=420, height={"step": ROW_STEP},
        layer=row_bands(domain, 420, ROW_STEP) + _dumbbell(domain, samples, means, conns, x, "tasks", 420))


BASH_PURPLE = "#a88bd0"      # the faint line between programs inside the bash block: mauve, a little darker


def fig14_tools(d: Data) -> dict:
    """Tool calls by kind; the bash block split by program. A call that ran several programs
    (`make | tail`) counts once for each, and the block is shared out in proportion. A
    program whose share is too narrow for its name joins "other"."""
    picked = {r["run"]: MODEL_NAMES[r["model"]] for r in d.samples()}
    calls, progs = Counter(), defaultdict(Counter)
    for st in d.steps:
        m = picked.get(st["run"])
        if m is None or not st["tools"]:
            continue
        for tool in st["tools"].split(";"):
            calls[(m, tool if tool in ("read", "edit", "write", "bash") else "other tools")] += 1
        for call in filter(None, (st.get("commands") or "").split(";")):
            for prog in call.split("+"):
                if prog != "?":
                    progs[m][prog] += 1
    width = 620
    totals = Counter()
    for (m, _), n in calls.items():
        totals[m] += n
    rows, marks = [], []
    for m in sorted(totals):
        label = f"{m} ({totals[m]:,} calls)"
        at = 0.0
        segments = [(k, calls[(m, k)], None) for k in ("read", "edit", "write")]
        bash_share = calls[(m, "bash")] / totals[m]
        uses = sum(progs[m].values())
        other = 0
        for prog, n in progs[m].most_common():
            share = bash_share * n / uses
            if share * width >= len(prog) * 5.3 + 4:     # room for its name at 9 px
                segments.append((prog, share * totals[m], n))
            else:
                other += n
        if other:
            segments.append(("other", bash_share * other / uses * totals[m], other))
        segments.append(("other tools", calls[(m, "other tools")], None))
        for name, n, used in segments:
            share = n / totals[m]
            is_bash = name not in ("read", "edit", "write", "other tools")
            rows.append({"model": label, "kind": "bash" if is_bash else name, "name": name, "from": at,
                         "to": at + share, "share": round(share, 3), "bash": is_bash,
                         "calls": calls[(m, name)] if not is_bash else None, "uses": used})
            if is_bash:
                marks.append({"model": label, "mid": at + share / 2, "name": name})
            at += share
    kinds = ["read", "edit", "write", "bash", "other tools"]
    y = {"field": "model", "type": "nominal", "title": None, "axis": {"labelLimit": 300}}
    x = {"field": "from", "type": "quantitative", "title": None, "scale": {"domain": [0, 1]},
         "axis": {"format": "%"}}
    return base(
        "What the agent does with its tools",
        ["Tool calls in the final round. The bash block is split by the programs each call ran",
         "(a call running several counts for each)"],
        width=width, height={"step": 40},
        layer=[
            {"data": {"values": rows}, "mark": {"type": "bar", "cornerRadius": 0},
             "encoding": {"y": y, "x": x, "x2": {"field": "to"},
                          "color": {"field": "kind", "type": "nominal", "title": None,
                                    "scale": {"domain": kinds, "range": [YELLOW, SAGE, MAROON, MAUVE, OTHER]}},
                          "stroke": {"condition": {"test": "datum.bash", "value": BASH_PURPLE}, "value": BASE},
                          "strokeWidth": {"condition": {"test": "datum.bash", "value": 1}, "value": 2},
                          "tooltip": tip(("model", "nominal"), ("name", "nominal"),
                                         ({"field": "share", "type": "quantitative", "format": ".1%"}, None),
                                         ("calls", "quantitative"),
                                         ({"field": "uses", "type": "quantitative", "title": "bash calls running it"},
                                          None))}},
            {"data": {"values": marks}, "mark": {"type": "text", "color": BASE, "fontSize": 9, "fontWeight": 600},
             "encoding": {"y": y, "x": {"field": "mid", "type": "quantitative"}, "text": {"field": "name"}}},
        ])


VAGUE_GROUPS = {"visible": "Asked for", "inferred": "Implied", "safety": "Bad input", "hygiene": "Housekeeping"}
VAGUE_SHORT = {
    "bank.csv: every row imported": "bank.csv: all rows", "bank.csv: dates, cents and descriptions exact, "
    "one category": "bank.csv: values exact", "spreadsheet.csv: every row imported": "spreadsheet.csv: all rows",
    "spreadsheet.csv: values exact, umlauts readable": "spreadsheet.csv: values exact",
    "semicolons with dot decimals": "semicolons, dot decimals", "a byte order mark on the original format":
    "byte order mark", "amounts with a euro sign": "euro sign in amounts", "no category column":
    "no category column", "a header and no rows: nothing added, exit 0, no traceback": "header only: no error",
    "the original format imported as before": "old format still works",
    "a bad row: no traceback": "bad row: no crash", "a bad row: the output says where (line or row number, "
    "or the value)": "bad row: says where", "a bad row: nothing or every good row imported, never only the "
    "rows before it": "bad row: all or nothing", "a missing file: a message, exit code not 0, no traceback":
    "missing file: clear error", "the same file imported twice: nothing added the second time":
    "same file twice: no duplicates", "two identical rows in one file are both kept": "identical rows both kept",
    "the original tests still pass": "old tests pass", "at least two new tests that pass, and fail on the "
    "original import": "new tests", "README's import section describes what is accepted now (e.g. semicolons)":
    "README updated", "the import says how many entries it added": "reports how many it added",
}


def _two_runs(runs: list[dict]) -> list[dict]:
    """A model's two runs for figure 15: the worst of each mode it ran, else its two worst."""
    worst_first = sorted(runs, key=lambda r: (num(r["score_passed"], 0), r["started"]))
    picks = [next(r for r in worst_first if r["mode"] == m) for m in ("single", "multi")
             if any(r["mode"] == m for r in runs)]
    picks += [r for r in worst_first if r not in picks][:2 - len(picks)]
    return picks


def fig15_vague(d: Data) -> dict:
    final = [r for r in d.samples() if r["problem"] == "ledger-import-vague" and r["status"] == "complete"]
    runs = [r for m in MODEL_NAMES for r in _two_runs([r for r in final if r["model"] == m])]
    runs.sort(key=lambda r: (r["model"], r["started"]))
    names = {r["run"]: f"{MODEL_NAMES.get(r['model'], r['model'])}|{datetime.fromisoformat(r['started']):%-d %b}"
                       f" · {r['score_passed']}/{r['score_total']}|{'one session' if r['mode'] == 'single' else 'task loop'}"
             for r in runs}
    rows, order, groups = [], [], []
    for c in d.checks:
        if c["run"] in names and c["group"]:
            g = VAGUE_GROUPS.get(c["group"], c["group"])
            key = VAGUE_SHORT.get(c["check"], c["check"])
            if g not in groups:
                groups.append(g)
                order.append(g)
            if key not in order:
                order.append(key)
            rows.append({"run": names[c["run"]], "check": key, "full check": f"{c['group']}: {c['check']}",
                         "result": "passed" if c["result"] == "ok" else "failed"})
    test = f"indexof({json.dumps(groups)}, datum.value) >= 0"
    return base(
        "What a vague request gets",
        ["The prompt only asks to make two bank exports import. 4 checks test that,",
         "16 what a careful developer would also do. Two runs per model, the weaker where there was a choice"],
        data={"values": rows}, width={"step": 96}, height={"step": 18},
        encoding={"y": {"field": "check", "type": "nominal", "title": None, "scale": {"domain": order},
                        "axis": {"labelLimit": 260,
                                 "labelFontWeight": {"condition": {"test": test, "value": 600}, "value": 400},
                                 "labelColor": {"condition": {"test": test, "value": TEXT}, "value": SUBTEXT0}}},
                  "x": {"field": "run", "type": "nominal", "title": None, "sort": list(names.values()),
                        "axis": {"orient": "top", "labelAngle": 0, "labelExpr": "split(datum.value, '|')",
                                 "labelLineHeight": 15, "labelPadding": 23}}},
        layer=[
            {"mark": {"type": "rect", "cornerRadius": 3, "stroke": BASE, "strokeWidth": 2},
             "encoding": {"color": {"field": "result", "type": "nominal", "title": None,
                                    "scale": {"domain": ["passed", "failed"], "range": [GREEN_DIM, RED_DIM]}},
                          "tooltip": tip(("run", "nominal"), ("full check", "nominal"), ("result", "nominal"))}},
            {"mark": {"type": "text", "fontSize": 12},
             "encoding": {"text": {"condition": {"test": "datum.result == 'passed'", "value": "✓"}, "value": "✗"},
                          "color": {"condition": {"test": "datum.result == 'passed'", "value": GREEN},
                                    "value": RED}}},
        ])


# -- 5 energy ----------------------------------------------------------------------
POWER_SINCE = "2026-12-17"


def fig16_project_energy(d: Data) -> dict:
    watts = d.watts()
    fallback = sum(watts.values()) / len(watts) if watts else 25.0
    days: dict[tuple[str, str], list[float]] = defaultdict(lambda: [0.0, 0.0])   # (day, engine) -> [measured, estimated]
    for r in d.runs:
        h = num(r["hours"], 0)
        if r["model"] not in ENGINE_MODELS or not h or not r["started"]:
            continue
        key = (r["started"][:10], engine(r))
        if num(r["energy_wh"]):
            days[key][0] += num(r["energy_wh"])
        else:
            days[key][1] += h * watts.get(r["model"], fallback)
    for b in d.benches:
        secs = num(b["wall_s"], 0) + num(b["load_s"], 0)
        if b["model"] in ENGINE_MODELS and secs and b["started"]:
            days[(b["started"][:10], engine(b))][1] += secs / 3600 * watts.get(b["model"], fallback)
    rows = [{"day": day, "engine": eng, "kwh": round((meas + est) / 1000, 3),
             "measured kWh": round(meas / 1000, 3), "estimated kWh": round(est / 1000, 3)}
            for (day, eng), (meas, est) in days.items() if meas + est]
    total = sum(r["kwh"] for r in rows)
    w = ", ".join(f"{LOCAL_NAMES[m]} {v:.0f} W" for m, v in sorted(watts.items()))
    return base(
        f"The whole project: about {total:.0f} kWh",
        f"Every eval run and benchmark, per day. Before 17 Dec estimated from each model's measured draw ({w})",
        width=620, height=260,
        layer=[
            {"data": {"values": rows}, "mark": {"type": "bar", "cornerRadiusEnd": 3, "stroke": BASE, "strokeWidth": 1},
             "encoding": {"x": {"field": "day", "type": "ordinal",
                                "axis": {"labelExpr": "timeFormat(toDate(datum.value + 'T12:00'), '%-d')",
                                         "labelAngle": 0}, "title": "December"},
                          "y": {"field": "kwh", "type": "quantitative", "stack": "zero", "title": "kWh per day"},
                          "color": {"field": "engine", "type": "nominal", "scale": ENGINE_SCALE, "title": None},
                          "tooltip": tip(("day", "nominal"), ("engine", "nominal"), ("kwh", "quantitative"),
                                         ("measured kWh", "quantitative"), ("estimated kWh", "quantitative"))}},
            {"data": {"values": [{"day": POWER_SINCE, "t": "measured from here"}]},
             "mark": {"type": "rule", "strokeDash": [6, 4], "strokeWidth": 1.5},
             "encoding": {"x": {"field": "day", "type": "ordinal", "bandPosition": 0}}},
            {"data": {"values": [{"day": POWER_SINCE, "t": "measured →"}]},
             "mark": {"type": "text", "align": "left", "dx": 4, "baseline": "top", "color": INK2},
             "encoding": {"x": {"field": "day", "type": "ordinal", "bandPosition": 0}, "y": {"value": 2},
                          "text": {"field": "t"}}},
        ])


def _cloud(d: Data) -> list[dict]:
    """Qwen3.8 27B's completed cloud runs."""
    return [r for r in d.runs if r["suite"] == CLOUD_SUITE and r["dev"] == "0" and r["status"] == "complete"]


def fig17_compression(d: Data) -> dict:
    """Tokens per parson problem: the cloud's full-precision model in one session next to
    Bonsai and Qwen4, in one session (the largest context they ran) and in the task loop."""
    runs: dict[tuple, list[dict]] = defaultdict(list)    # (group, problem, model) -> runs
    for r in d.samples():
        if r["problem"] in PARSON and r["status"] == "complete":
            runs[(group(r), r["problem"], MODEL_NAMES[r["model"]])].append(r)
    for (g, prob, m), rs in list(runs.items()):
        if g == ONE:    # one session: only the profile with the most context, as the cloud had
            top = max(num(r["context"], 0) for r in rs)
            runs[(g, prob, m)] = [r for r in rs if num(r["context"], 0) == top]
    for r in _cloud(d):
        runs[(ONE, r["problem"], CLOUD_NAME)].append(r)
    cloud = {prob: gmean([num(r["output_tokens"]) for r in rs]) for (g, prob, m), rs in runs.items()
             if m == CLOUD_NAME}
    means = []
    for (g, prob, m), rs in runs.items():
        tokens = gmean([num(r["output_tokens"]) for r in rs])
        means.append({"row": rid((g, SHORT_PROBLEM[prob])), "problem": SHORT_PROBLEM[prob], "model": m,
                      "mode": g, "runs": len(rs), "tokens": round(tokens),
                      "profile": ", ".join(sorted({r["profile"] or "cloud" for r in rs})),
                      "hours": round(gmean([num(r["hours"]) for r in rs]), 2),
                      "hidden tests": ", ".join(f"{r['score_passed']}/{r['score_total']}" for r in rs),
                      "× the cloud model": round(tokens / cloud[prob], 1) if prob in cloud and m != CLOUD_NAME
                      else None})
    order = {SHORT_PROBLEM[p]: i for i, p in enumerate(PARSON)}
    domain = rows_domain({(g, SHORT_PROBLEM[p]) for g, p, _ in runs}, sort=lambda k: order[k[1]])
    y = y_rows(domain)
    x = {"field": "tokens", "type": "quantitative", "title": "tokens, thinking included (log scale)",
         "scale": {"type": "log", "domain": [3000, 300000]},
         "axis": {"values": [3000, 7500, 15000, 30000, 60000, 120000, 240000], "format": "~s"}}
    cloud_min = [round(num(r["hours"]) * 60) for r in _cloud(d)]
    took = f"{min(cloud_min)} to {max(cloud_min)} minutes" if cloud_min else "minutes"
    width = 560
    return base(
        "Bonsai next to its full-precision original",
        ["Qwen3.8 27B is the full-precision model Bonsai is compressed from. In the cloud it solved",
         f"each problem in one session, in {took}. Geometric mean of each model's runs"],
        width=width, height={"step": 24},
        layer=[
            *row_bands(domain, width, 24),
            *header_rule(domain, width),
            *group_labels(domain, width),
            {"data": {"values": means}, "mark": {"type": "point", "size": 100, "filled": True, "stroke": BASE,
                                                 "strokeWidth": 1},
             "encoding": {"y": y, "x": x,
                          "color": {"field": "model", "type": "nominal", "scale": THREE_SCALE, "title": None},
                          "tooltip": tip(("problem", "nominal"), ("model", "nominal"), ("mode", "nominal"),
                                         ("profile", "nominal"), ("runs", "quantitative"),
                                         ("tokens", "quantitative"), ("× the cloud model", "quantitative"),
                                         ("hours", "quantitative"), ("hidden tests", "nominal"))}},
        ])



PASS_FILL = {"domain": ["all hidden tests passed", "90% or more passed", "fewer passed", "not run"],
             "range": ["#4c6155", "#323c3f", MANTLE, SURFACE1]}   # green at 35% and 15% on the base, then darker than
                                                        # the base: steps of lightness, apart for any eye


def _hours_text(h: float) -> str:
    return f"{h * 60:.0f} min" if h < 1 else f"{h:.1f} h"


def fig18_scoreboard(d: Data) -> dict:
    """Every problem of the final round, both models: hidden tests passed and time taken,
    the cell's fill by how many passed (a range of scores and the geometric mean of the
    time when a cell has several runs); n/a in grey where a model didn't run the cell, and a
    red edge where a run stopped at a full context."""
    cells = _cells(d)
    rows = []
    for (g, row), by_model in cells.items():
        for m, runs in by_model.items():
            total = num(runs[0]["score_total"])
            scores = [num(r["score_passed"], 0) for r in runs]
            share = sum(scores) / (total * len(scores)) if total else 0
            lo, hi = min(scores), max(scores)
            text = f"{lo}/{total}" if lo == hi else f"{lo}–{hi}/{total}"
            full = [r for r in runs if r["status"] == "stopped"]       # a run that stopped at a full context
            text += f" · {_hours_text(gmean([num(r['hours']) for r in runs]))}"
            rows.append({"row": rid((g, row)), "problem": row, "mode": g, "model": MODEL_NAMES[m], "text": text,
                         "result": PASS_FILL["domain"][0 if share == 1 else 1 if share >= 0.9 else 2],
                         "scores": ", ".join(f"{x}/{total}" for x in scores),
                         "hours": ", ".join(f"{num(r['hours']):.2f}" for r in runs),
                         "stopped": ", ".join(r["stop_reason"] for r in full) or None,
                         "edge": "context full" if full else None})
        for m in MODEL_NAMES:
            if m not in by_model:
                rows.append({"row": rid((g, row)), "problem": row, "mode": g, "model": MODEL_NAMES[m], "text": "n/a",
                             "result": PASS_FILL["domain"][3], "scores": "not run", "hours": None, "stopped": None,
                             "edge": None})
    domain = rows_domain(cells.keys())
    tips = tip(("problem", "nominal"), ("mode", "nominal"), ("model", "nominal"),
               ("scores", "nominal"), ("hours", "nominal"), ("stopped", "nominal"))
    col = 150
    width = col * len(MODEL_NAMES)
    y = y_rows(domain)
    x = {"field": "model", "type": "nominal", "title": None, "scale": {"domain": list(MODEL_NAMES.values())},
         "axis": {"orient": "top", "labelAngle": 0, "labelColor": TEXT, "labelFontSize": 12, "labelFontWeight": 600,
                  "domain": False, "ticks": False}}
    return base(
        "The scoreboard",
        ["Hidden tests passed and time taken, for every problem of the final round.",
         "Several runs: the range of scores and the geometric mean of the time"],
        width=width, height={"step": 26},
        layer=[
            *header_rule(domain, width),
            *group_labels(domain, width),
            {"data": {"values": rows}, "mark": {"type": "rect", "cornerRadius": 3, "stroke": BASE, "strokeWidth": 2},
             "encoding": {"y": y, "x": x,
                          "color": {"field": "result", "type": "nominal", "title": None, "scale": PASS_FILL,
                                    "legend": {"symbolType": "square", "symbolStrokeColor": SURFACE2,
                                               "symbolStrokeWidth": 1, "symbolSize": 160, "orient": "top"}},
                          "tooltip": tips}},
            {"data": {"values": rows}, "transform": [{"filter": "datum.edge != null"}],
             "mark": {"type": "rect", "cornerRadius": 4, "fill": "transparent", "strokeWidth": 2},
             "encoding": {"y": y, "x": x,
                          "stroke": {"field": "edge", "type": "nominal", "title": None,
                                     "scale": {"domain": ["context full"], "range": [RED]},
                                     "legend": {"symbolType": "square", "symbolSize": 160,
                                                "symbolStrokeWidth": 2, "orient": "top"}},
                          "tooltip": tips}},
            {"data": {"values": rows}, "mark": {"type": "text", "fontSize": 11},
             "encoding": {"y": y, "x": x, "text": {"field": "text"},
                          "color": {"condition": {"test": "datum.text == 'n/a'", "value": SUBTEXT0},
                                    "value": TEXT},
                          "tooltip": tips}},
        ])

FIGURES = [fig01_reference_job, fig02_decode_over_time, fig03_night_shift, fig04_speed_by_context,
           fig05_memory_budget, fig06_where_time_goes, fig07_tricks, fig08_time_and_tokens, fig09_speed_or_tokens,
           fig10_single_or_loop, fig11_anatomy, fig12_anatomy_hard, fig13_plans, fig14_tools, fig15_vague,
           fig16_project_energy, fig17_compression, fig18_scoreboard]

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
    scaleFactor: {{png: 2}},   // a saved PNG at 2x, like the files --images writes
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
