#!/usr/bin/env python3
"""Draw the figures of the evals, for any set of models, and the page that shows them all.

    python3 tools/figures/figures.py                        # extract, then build/figures/site/
    python3 tools/figures/figures.py --models bonsai,qwen-35b  # only these models
    python3 tools/figures/figures.py --no-extract           # use build/figures/data as it is

Each figure is one function, `name(d) -> HTML`, listed in SECTIONS; it returns "" when the
chosen models have nothing to show in it. `d` holds the tables extract.py writes, the models
and the round of evals. What things look like is in draw.py. The write-up keeps copies of its
figures, drawn for its own models (tools/blog.py --figures). Standard library only.
"""
from __future__ import annotations

import argparse
import csv
import math
import shutil
import subprocess
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime, timedelta
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import draw  # noqa: E402
from draw import (  # noqa: E402
    BLUE, CREAM, DARK_BLUE, GREY, HALF, MINT, MOSTLY, PASSED, PEACH, PINK, POORLY, PURPLE, ROSE, SAGE, TEXT,
    OVERLAY0, OVERLAY1, SUBTEXT0, SURFACE0, SURFACE2, Plot, Scale, bar, below_px, dot, esc, fitting, from_px, key, lane, link, part_labels, rows,
    text_px, tip, words,
)

ROOT = HERE.parents[1]
DATA = ROOT / "build" / "figures" / "data"
SITE = ROOT / "build" / "figures" / "site"
FONTS = ROOT / "docs" / "fonts"

# -- models and rounds ----------------------------------------------------------------
@dataclass(frozen=True)
class Model:
    name: str                    # short, for the figures only: elsewhere bonsai has its own names
    full: str
    color: str
    quants: tuple[str, ...]      # the files the rounds below ran on


QWEN, GLIMMER = "qwen-35b", "glimmer"      # their ids in the runs' records

# A new model is one line here; every figure that compares models then has it
MODELS = {
    "bonsai": Model("Bonsai", "Ternary Bonsai 2.5 27B", BLUE, ("PTQ1_0",)),
    QWEN: Model("Qwen 35B", "Qwen4 35B-A3B", PEACH, ("UD-IQ2_XXS",)),
    GLIMMER: Model("Glimmer", "Muse Glimmer 1.5 30B", PINK, ("UD-IQ2_XXS",)),
}
OLD_SETUP = "bonsai-old"             # Bonsai's Q2_0 file on Homebrew's llama.cpp, until 15 December
OLD_NAME = "Bonsai, old setup"


@dataclass(frozen=True)
class Round:
    """A set of suites whose runs are compared with each other."""
    suites: tuple[str, ...]
    problems: dict[str, str]         # in the figures' order, with the names they use
    long_job: str = ""               # the job whose single runs are shown


ROUNDS = {
    "v1": Round(
        ("16g-defaults", "16g-vague-prompt", "16g-single-session", "16g-variety", "16g-hard", "16g-repeats"),
        {"parson-array-find": "array-find", "parson-json-pointer": "json-pointer", "parson-json-patch": "json-patch",
         "orderdesk-refactor": "orderdesk", "sqlite-reports": "sqlite-reports", "signup-a11y": "signup-a11y",
         "semver-tests": "semver-tests", "sales-report": "sales-report", "ledger-import-vague": "ledger (vague)"},
        long_job="parson-json-patch"),
    "v2": Round(
        ("16g-jobs", "16g-probes"),
        {"airtime": "airtime", "waterbook": "waterbook", "uplink": "uplink", "calendar-rules": "calendar-rules",
         "kennel": "kennel", "sightings": "sightings", "ledger-import-vague": "ledger (vague)",
         "sales-report": "sales-report"},
        long_job="airtime"),
}

ROUND = "v1"         # the one the pages show; the next is "v2", once the models have run it

LOOP, ONE = "multi", "single"
MODES = {LOOP: "Task loop", ONE: "One session"}


# Each figure's number, a faint id to talk about it. A new figure takes the next one; a retired
# figure's number is not used again (11, the single run that 12 shows better).
NUMBERS = {
    "reference-job": 1, "speed-over-time": 2, "calendar": 3, "speed-by-context": 4, "memory": 5, "where-time-goes": 6, "settings": 7,
    "time-and-tokens": 8, "speed-or-tokens": 9, "one-session-or-loop": 10, "context-use": 12, "plans": 13, "tools": 14, "vague-request": 15,
    "energy": 16, "compression": 17, "scoreboard": 18, "test-runs": 19, "speed-and-tokens": 20, "hidden-tests": 21, "hundred-tokens": 22,
    "sessions": 23, "thinking-out-loud": 24, "which-model": 25, "before-first-change": 26, "time-by-phase": 27,
}


def figure(name: str, *args, **kw) -> str:
    return draw.figure(name, *args, number=NUMBERS[name], **kw)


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


class Tables:
    """What extract.py wrote; read once for all sets of models."""

    def __init__(self):
        for name in ("runs", "sessions", "steps", "benches", "checks", "tasks", "calls", "tests", "words", "phases"):
            setattr(self, name, load(name))


class Data:
    """The tables, for some models and one round."""

    def __init__(self, tables: Tables, models: list[str], round_: str = ROUND):
        self.t, self.round = tables, ROUNDS[round_]
        self.models = {m: MODELS[m] for m in models}
        self.samples = sorted(
            (r for r in tables.runs
             if r["suite"] in self.round.suites and r["problem"] in self.round.problems and r["model"] in self.models
             and r["quant"] in self.models[r["model"]].quants and r["status"] in ("complete", "stopped", "failed")
             and num(r["output_tokens"], 0) > 0), key=lambda r: r["started"])
        self.ran = {m: model for m, model in self.models.items() if any(r["model"] == m for r in self.samples)}
        # everything these models ever ran on the Mac, for the figures about the project
        self.history = sorted((r for r in tables.runs if r["model"] in self.models and r["started"]),
                              key=lambda r: r["started"])
        self.steps_of, self.sessions_of = defaultdict(list), defaultdict(list)
        for s in tables.steps:
            self.steps_of[s["run"]].append(s)
        for s in tables.sessions:
            self.sessions_of[s["run"]].append(s)

    def cells(self) -> dict[tuple, list[dict]]:
        """The round's runs by (problem, mode, model), without the `lite` profile."""
        out = defaultdict(list)
        for r in self.samples:
            if r["profile"] != "lite":
                out[(r["problem"], r["mode"], r["model"])].append(r)
        return out

    def jobs(self, mode: str, least: int = 1) -> list[str]:
        """The problems that at least so many of the models ran in this mode."""
        ran = {k[:3] for k in self.cells()}
        return [p for p in self.round.problems if sum((p, mode, m) in ran for m in self.models) >= least]

    def shared(self, fits=lambda r: True) -> dict[tuple[str, str], dict[str, list[dict]]]:
        """The jobs that every model with runs in this round has fitting runs of, (problem, mode) ->
        model -> runs: what an average that compares the models is taken over."""
        cells = self.cells()
        out = {}
        for mode in MODES:
            for p in self.round.problems:
                runs = {m: [r for r in cells.get((p, mode, m), []) if fits(r)] for m in self.ran}
                if runs and all(runs.values()):
                    out[(p, mode)] = runs
        return out

    def latest(self, problem: str, model: str) -> dict | None:
        """The task loop's latest complete run on `fast`."""
        runs = [r for r in self.cells().get((problem, LOOP, model), [])
                if r["profile"] == "fast" and r["status"] == "complete"]
        return runs[-1] if runs else None


def gmean(values: list[float]) -> float:
    return math.exp(sum(math.log(v) for v in values) / len(values))


def hours_text(h: float) -> str:
    return f"{h * 60:.0f} min" if h < 1 else f"{h:.1f} h"


def join(names: list[str]) -> str:
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]


def when(started: str, clock: bool = True) -> str:
    t = datetime.fromisoformat(started)
    return f"{t.day} {t:%b}" + (f", {t:%H:%M}" if clock else "")


def score(r: dict) -> str:
    return f"{r['score_passed']}/{r['score_total']}"


def full_marks(r: dict) -> bool:
    return r["score_passed"] != "" and r["score_passed"] == r["score_total"]


UNITS = {"": "hidden tests", "milestone": "milestones", "levels": "level", "critical": "requirements"}


def facts(r: dict) -> dict:
    return {"time": hours_text(num(r["hours"])), UNITS[r["score_unit"]]: score(r), "context": f"{num(r['context'], 0) // 1024}K",
            "tokens written": f"{num(r['output_tokens'], 0):,}", "started": when(r["started"])}


def thousands(v: float) -> str:
    return f"{v / 1000:.0f}K" if v >= 9950 else f"{v / 1000:.1f}K"


def median(values: list[float]) -> float:
    vs = sorted(values)
    return (vs[(len(vs) - 1) // 2] + vs[len(vs) // 2]) / 2


def finished(r: dict) -> bool:
    return r["status"] == "complete" and r["profile"] == "fast"


def job_name(d: Data, p: str, mode: str) -> str:
    return d.round.problems[p] + (", one session" if mode == ONE else "")


def model_key(d: Data, old_setup: bool = False) -> str:
    old = [key(OLD_NAME, DARK_BLUE, model=OLD_SETUP)] if old_setup and "bonsai" in d.models else []
    return "".join(old + [key(m.name, m.color, model=k) for k, m in d.models.items()])


def setup(r: dict) -> tuple[str, str, str]:
    """(name, colour, key) of the model a run used; Bonsai's old setup counts as its own."""
    if r["model"] == "bonsai" and r["quant"] == "Q2_0":
        return OLD_NAME, DARK_BLUE, OLD_SETUP
    m = MODELS[r["model"]]
    return m.name, m.color, r["model"]


def setups(runs: list[dict]) -> dict[str, tuple[str, str]]:
    return {k: (name, color) for name, color, k in map(setup, runs)}


HOUR_TICKS = [(0.1, "6 min"), (0.25, "15 min"), (0.5, "30 min"), (1, "1 h"), (2, "2 h"), (4, "4 h"), (8, "8 h"), (16, "16 h")]
LINE_TICKS = [(10, "10"), (30, "30"), (100, "100"), (300, "300"), (1000, "1K"), (3000, "3K"), (10000, "10K")]
TOKEN_TICKS = [(3000, "3K"), (10000, "10K"), (30000, "30K"), (100000, "100K"), (300000, "300K"), (1000000, "1M"), (3000000, "3M")]


def log_axis(values: list[float], ticks: list[tuple[float, str]]) -> tuple[Scale, list]:
    """A log scale from the last tick below the values to the first one above, and its ticks.
    A value just outside a tick doesn't need another one."""
    lo = max([v for v, _ in ticks if v <= min(values) * 1.2], default=ticks[0][0])
    hi = min([v for v, _ in ticks if v >= max(values) / 1.05], default=ticks[-1][0])
    return Scale(min(lo, min(values) * 0.95), max(hi, max(values) * 1.02), log=True), [t for t in ticks if lo <= t[0] <= hi]


# -- results --------------------------------------------------------------------------
def which_model(d: Data) -> str:
    """Per pair of models a square for each job both did. A model is ahead only if each of its runs
    beats every run of the other. Time compares finished runs only: one that ran out of context
    was quick for the wrong reason."""
    cells, body, measures = d.cells(), "", (
        ("Tests passed", "better", lambda r: r["profile"] == "fast", lambda r: num(r["score"], 0), score),
        ("Time", "faster", finished, lambda r: -num(r["hours"]), lambda r: hours_text(num(r["hours"]))))

    def ahead(xs: list[float], ys: list[float]) -> int:
        return 0 if min(xs) > max(ys) else 2 if min(ys) > max(xs) else 1

    def side(i: int, name: str, how: str) -> str:
        return name if i == 1 else f'{name}<span class="how"> {how}</span>'

    for a, b in combinations(d.models, 2):
        sides = [(MODELS[a].name, MODELS[a].color), ("even", OVERLAY0), (MODELS[b].name, MODELS[b].color)]
        pair = ""
        for _, how, fits, value, show in measures:
            jobs = []
            for mode in MODES:
                for p in d.round.problems:
                    xs, ys = ([r for r in cells.get((p, mode, m), []) if fits(r)] for m in (a, b))
                    if xs and ys:
                        jobs.append((ahead([value(r) for r in xs], [value(r) for r in ys]),
                                     tip(job_name(d, p, mode), {MODELS[a].name: ", ".join(map(show, xs)), MODELS[b].name: ", ".join(map(show, ys))})))
            count = Counter(ahead_ for ahead_, _ in jobs)
            heads = "".join(f'<span><b style="color:{color if count[i] else SURFACE2}">{count[i]}</b>{side(i, name, how)}</span>'
                            for i, (name, color) in enumerate(sides))
            squares = "".join(f'<i style="--c:{sides[ahead_][1]}"{about}></i>' for ahead_, about in sorted(jobs, key=lambda j: j[0]))
            pair += f'<div class="pair"><p>{heads}</p><div>{squares}</div></div>' if jobs else '<div class="none">–</div>'
        if "<i" in pair:
            body += pair
    if not body:
        return ""
    return figure(
        "which-model", "Which model did better?",
        "One square is one job that both models did, in the task loop or in one session. A model is ahead only if each of its "
        "runs beats every run of the other; most jobs ran once. Time counts finished runs only.",
        f'<div class="pairs">{"".join(f"<h4>{title}</h4>" for title, *_ in measures)}{body}</div>')


def scoreboard(d: Data) -> str:
    """Hidden tests and time of every job. A session with more than 48K says so; next to one
    with 48K the two share the cell. The red tag marks a run that stopped at a full context."""
    cells = d.cells()

    def em(text: str, small: str = "") -> str:        # a cell's text is as large as fits
        return f"{text_px(text, 1, bold=bool(small)) + text_px(small, 0.82) + 0.4:.1f}"

    def cell(p: str, mode: str, m: str) -> str:
        runs = cells.get((p, mode, m))
        if not runs:
            return '<td class="none">–</td>'
        sizes = sorted({num(r["context"]) // 1024 for r in runs})
        parts = []
        for size in sizes:
            mine = [r for r in runs if num(r["context"]) // 1024 == size]
            total = num(mine[0]["score_total"], 0)
            got = [num(r["score_passed"], 0) for r in mine]
            share = sum(got) / (total * len(got)) if total else 0
            full = any(r["status"] == "stopped" for r in mine)
            about = {"context": f"{size}K", UNITS[mine[0]["score_unit"]]: ", ".join(f"{g}/{total}" for g in got),
                     "time": ", ".join(hours_text(num(r["hours"])) for r in mine), "ended": "context full" if full else ""}
            color = PASSED if share == 1 else MOSTLY if share >= 0.9 else HALF if share >= 0.5 else POORLY
            time = hours_text(gmean([num(r["hours"]) for r in mine]))
            more = f" · {size}K" if size > 48 and len(sizes) == 1 else ""
            got_text = f"{min(got)}" if min(got) == max(got) else f"{min(got)}–{max(got)}"
            parts.append(
                f'<div class="c{" edge" if color == POORLY else ""}" style="--c:{color}"'
                f'{tip(f"{d.models[m].name} · {d.round.problems[p]}", about)}>'
                f'<b style="--n:{em(got_text, f"/{total}")}">{got_text}<small>/{total}</small></b>'
                f'<span style="--n:{em(time + more)}">{time}{more}</span>{"<em>full</em>" if full else ""}</div>')
        return f'<td><div class="cs">{"".join(parts)}</div></td>'

    modes = [mode for mode in MODES if d.jobs(mode)]
    if not modes:
        return ""
    jobs = [p for p in d.round.problems if any(p in d.jobs(mode) for mode in modes)]
    beside = len(modes) > 1 and any(p in d.jobs(ONE) for p in d.jobs(LOOP))      # else a table below the other
    tables = []
    for i, mode in enumerate(modes):
        heads = "".join(f'<th><i style="--c:{m.color}"></i>{m.name}</th>' for m in d.models.values())
        body = "".join(f'<tr><th class="r">{esc(d.round.problems[p])}</th>{"".join(cell(p, mode, m) for m in d.models)}</tr>'
                       for p in (jobs if beside else d.jobs(mode)))
        tables.append(f'<table class="{"second" if i and beside else ""}"><tr><th class="r0"></th><th class="g" colspan="{len(d.models)}">'
                      f'{MODES[mode]}</th></tr><tr><th class="r0"></th>{heads}</tr>{body}</table>')
    count = {8: "eight", 9: "nine"}.get(len(jobs), len(jobs))
    units = [UNITS[u] for u in UNITS if any(r["score_unit"] == u for rs in cells.values() for r in rs)]
    what = join([u.replace("level", "levels") for u in units]).capitalize()
    return figure(
        "scoreboard", f"Results for all {count} jobs",
        f"{what} passed, and the time it took. With several runs: the range of scores and the average time.",
        f'<div class="boards{f" m{len(d.models)}" if beside else ""}">{"".join(tables)}</div>',
        key("all passed", PASSED, "sq") + key("90% or more", MOSTLY, "sq") + key("half or more", HALF, "sq edge")
        + key("less", POORLY, "sq edge")
        + '<span class="k"><em>full</em>ran out of context</span>')


def time_and_tokens(d: Data) -> str:
    cells = d.cells()
    shown = [(mode, title, d.jobs(mode, least=min(2, len(d.models)))) for mode, title in MODES.items()]
    runs = [r for (p, mode, _), rs in cells.items() for r in rs if any(mode == m and p in ps for m, _, ps in shown)]
    if not runs:
        return ""
    hours, time_ticks = log_axis([num(r["hours"]) for r in runs], HOUR_TICKS)
    tokens, token_ticks = log_axis([num(r["output_tokens"]) for r in runs], TOKEN_TICKS)
    done = d.shared(finished)
    averages = [draw.numbers(what, [(show(gmean([gmean([num(r[field]) for r in rs[m]]) for rs in done.values()])), model.name, model.color, m)
                                    for m, model in d.ran.items()]) if done else what
                for what, field, show in (("time", "hours", hours_text), ("tokens written, thinking included", "output_tokens", thousands))]
    groups = []
    for mode, title, jobs in shown:
        items = []
        # the longest job last, by all its runs: the dots then make a shape
        for p in sorted(jobs, key=lambda p: gmean([num(r["hours"]) for m in d.models for r in cells.get((p, mode, m), [])])):
            both = []
            for scale, field in ((hours, "hours"), (tokens, "output_tokens")):
                both.append("".join(lane("".join(
                    dot(scale(num(r[field])), m.color, tip(f"{m.name} · {d.round.problems[p]}", facts(r)),
                        shape="" if full_marks(r) else "hollow") for r in cells.get((p, mode, k), [])), k)
                    for k, m in d.models.items()))
            items.append((d.round.problems[p], both))
        if items:
            groups.append((title, items))
    return figure(
        "time-and-tokens", "Time and tokens for each job",
        ("The big numbers are averages over the jobs that every model finished. " if done and len(d.ran) > 1 else "")
        + "Every run is a dot, and hollow dots didn't get the full score. Both scales are logarithmic.",
        rows(groups, [(averages[0], hours, time_ticks, "time"), (averages[1], tokens, token_ticks, "tokens written")]),
        "" if done else model_key(d))


def speed_or_tokens(d: Data) -> str:
    """Each model against the first: time ratio = speed ratio × token ratio × the rest, as a
    waterfall per job. Finished runs on `fast` only, geometric means."""
    first, *others = d.models
    done = defaultdict(list)
    for key_, runs in d.cells().items():
        done[key_] = [r for r in runs if r["status"] == "complete" and r["profile"] == "fast"]
    names = [("generates faster or slower", PURPLE), ("writes fewer or more tokens", CREAM), ("the rest: reading prompts, tools", GREY)]
    jobs = [(mode, p) for mode in MODES for p in d.round.problems
            if done[(p, mode, first)] and any(done[(p, mode, m)] for m in others)]
    others = [m for m in others if any(done[(p, mode, m)] for mode, p in jobs)]

    def mean(runs, field):
        return gmean([num(r[field]) for r in runs])

    def ratios(mode, p, m) -> tuple[float, float, float]:
        a, b = done[(p, mode, first)], done[(p, mode, m)]
        speed = mean(b, "avg_tok_per_s") / mean(a, "avg_tok_per_s")
        tokens = mean(a, "output_tokens") / mean(b, "output_tokens")
        return speed, tokens, mean(a, "hours") / mean(b, "hours")

    def cell(mode, p, m) -> str:
        a, b = done[(p, mode, first)], done[(p, mode, m)]
        if not b:
            return lane("") * 3
        speed, tokens, time = ratios(mode, p, m)
        at, out = 0.0, ""
        for (name, color), v in zip(names, (speed, tokens, time / speed / tokens)):
            to = at + math.log2(v)
            about = tip(f"{MODELS[m].name} · {d.round.problems[p]}", {name: f"{v:.2f}×", "in all": f"{time:.2f}×",
                                                              "runs": f"{MODELS[first].name} {len(a)}, {MODELS[m].name} {len(b)}"})
            out += lane(bar(*sorted((scale(at), scale(to))), color, about)
                        + (dot(scale(to), MODELS[m].color, about) if name == names[-1][0] else ""))
            at = to
        whole = bar(*sorted((scale(0), scale(at))), MODELS[m].color, cls="whole")
        return whole + out + words(99, f"{time:.1f}×", cls="strong end")

    if not jobs:
        return ""
    ends = [math.log2(v) for mode, p in jobs for m in others if done[(p, mode, m)]
            for speed, tokens, time in [ratios(mode, p, m)] for v in (speed, speed * tokens, time)]
    reach = max(2, *(abs(v) for v in ends))
    scale = Scale(-reach - 0.3, reach + 0.3)
    ticks = [(-3, "⅛×"), (-2, "¼×"), (-1, "½×"), (0, "same"), (1, "2×"), (2, "4×"), (3, "8×")]
    ticks = [t for t in ticks if abs(t[0]) <= reach]
    # the job with the largest gain first, on average over the models
    def gain(p: str, mode: str) -> float:
        return gmean([ratios(mode, p, m)[2] for m in others if done[(p, mode, m)]])

    groups = [(MODES[mode], [(d.round.problems[p], [cell(mode, p, m) for m in others])
                             for p in sorted((p for g, p in jobs if g == mode), key=lambda p: -gain(p, mode))])
              for mode in MODES if any(g == mode for g, _ in jobs)]
    average = {m: gmean([ratios(mode, p, m)[2] for mode, p in jobs if done[(p, mode, m)]]) for m in others}
    base = MODELS[first].name
    return figure(
        "speed-or-tokens", f"Faster or slower than {base}, and why",
        f"The pale band and the dot are the whole difference: to the right is faster than {base}, to the left slower. "
        "The three bars say where it comes from, each starting where the one above it ends.",
        rows(groups, [(draw.numbers(f"as fast as {base}, on average", [(f"{average[m]:.1f}×", MODELS[m].name, MODELS[m].color, "")]), scale, ticks,
                       f"{MODELS[m].name}, as fast as {base}")
                      for m in others]),
        "".join(key(n, c, "sq") for n, c in names))


def hidden_tests(d: Data) -> str:
    """A square per hidden test (or milestone, level, requirement), for the task loop's runs on `fast`. checks.csv names the failed
    ones, so repeats that miss the same test share its square; passed tests have no names, so
    the failures go last."""
    runs = {k: [r for r in rs if r["profile"] == "fast"] for k, rs in d.cells().items() if k[1] == LOOP}
    where = {r["run"]: k for k, rs in runs.items() for r in rs}
    failed = defaultdict(Counter)
    for c in d.t.checks:
        if c["run"] in where and c["result"] != "ok" and (c["check_file"].startswith("hidden") or c["check_file"] in UNITS):
            k = where[c["run"]]
            # the name without the error behind it, which differs between runs
            short = c["check"].split(":")[0] if k[0] in ("orderdesk-refactor", "sqlite-reports") else c["check"][:45]
            failed[k][short] += 1
    body = '<div></div>' + "".join(f'<div class="mname"><i style="--c:{m.color}"></i>{m.name}</div>' for m in d.models.values())
    total, plain = 0, all(r["score_unit"] == "" for rs in runs.values() for r in rs)
    for p, name in d.round.problems.items():
        n = max((num(r["score_total"], 0) for k, rs in runs.items() if k[0] == p for r in rs), default=0)
        if not n:
            continue
        total += n
        body += f'<div class="name">{esc(name)}</div>'
        for m, model in d.models.items():
            mine = runs.get((p, LOOP, m), [])
            if not mine:
                body += '<div class="none">–</div>'
                continue
            bad = sorted(failed[(p, LOOP, m)].items(), key=lambda kv: kv[1])
            squares = "<i></i>" * (n - len(bad))
            for test, times in bad:
                every = times >= len(mine)
                squares += f'<i class="{"all" if every else "some"}"{tip(test, {"failed": f"{times} of {len(mine)} runs"})}></i>'
            body += f'<div class="times">{len(mine)}×<div class="sqs" style="--c:{model.color}">{squares}</div></div>'
    if not total:
        return ""
    return figure(
        "hidden-tests", f"All {total} hidden tests" if plain else f"All {total} tests, milestones and levels",
        f"One square is one {'hidden test' if plain else 'of them'}, for all runs in the task loop. The number before the squares says how many runs. "
        "One mistake can fail several tests at once.",
        f'<div class="tests" style="grid-template-columns:auto repeat({len(d.models)}, minmax(0, 1fr))">{body}</div>',
        key("passed in every run", OVERLAY1, "t") + key("failed in some runs", TEXT, "some") + key("failed in every run", TEXT, "all"))


VAGUE = "ledger-import-vague"
VAGUE_GROUPS = {"visible": "Asked for", "inferred": "Implied", "safety": "Bad input", "hygiene": "Housekeeping"}
VAGUE_SHORT = {
    "bank.csv: every row imported": "bank.csv: all rows",
    "bank.csv: dates, cents and descriptions exact, one category": "bank.csv: values exact",
    "spreadsheet.csv: every row imported": "spreadsheet.csv: all rows",
    "spreadsheet.csv: values exact, umlauts readable": "spreadsheet.csv: values exact",
    "semicolons with dot decimals": "semicolons, dot decimals",
    "a byte order mark on the original format": "byte order mark",
    "amounts with a euro sign": "euro sign in amounts",
    "a header and no rows: nothing added, exit 0, no traceback": "header only: no error",
    "the original format imported as before": "old format still works",
    "a bad row: no traceback": "bad row: no crash",
    "a bad row: the output says where (line or row number, or the value)": "bad row: says where",
    "a bad row: nothing or every good row imported, never only the rows before it": "bad row: all or nothing",
    "a missing file: a message, exit code not 0, no traceback": "missing file: clear error",
    "the same file imported twice: nothing added the second time": "same file twice: no duplicates",
    "two identical rows in one file are both kept": "identical rows both kept",
    "the original tests still pass": "old tests pass",
    "at least two new tests that pass, and fail on the original import": "new tests",
    "README's import section describes what is accepted now (e.g. semicolons)": "README updated",
    "the import says how many entries it added": "reports how many it added",
}
VAGUE_RUNS = 2       # at most as many for each model


def vague_request(d: Data) -> str:
    """The checks of the vague request, a column per model, joined from its latest runs in the
    task loop (in one session where the round has no loop run of it)."""
    mode = LOOP if d.jobs(LOOP) and VAGUE in d.jobs(LOOP) else ONE
    runs = {m: [r for r in d.cells().get((VAGUE, mode, m), []) if r["status"] == "complete"][-VAGUE_RUNS:] for m in d.models}
    runs = {m: rs for m, rs in runs.items() if rs}
    results: dict[str, dict[str, dict[str, bool]]] = defaultdict(lambda: defaultdict(dict))      # group, check, run
    used = {r["run"] for rs in runs.values() for r in rs}
    for c in d.t.checks:
        if c["run"] in used and c["group"]:
            results[VAGUE_GROUPS.get(c["group"], c["group"])][c["check"]][c["run"]] = c["result"] == "ok"
    if not results:
        return ""

    def passed(rs: list[dict]) -> str:
        got = sorted({num(r["score_passed"]) for r in rs})
        return "–".join(map(str, dict.fromkeys((got[0], got[-1]))))

    # a column is as wide as its model has runs, so that all marks are about the same size
    share = {m: 100 * (len(rs) + 0.4) / sum(len(x) + 0.4 for x in runs.values()) for m, rs in runs.items()}
    body = "<colgroup><col>" + "".join(f'<col style="width:{share[m]:.1f}%">' for m in runs) + "</colgroup>"
    body += '<tr><th class="r0"></th>' + "".join(
        f'<th><div class="mhead" style="--c:{d.models[m].color}">{d.models[m].name}<b>{passed(rs)}<small>/{score(rs[0]).split("/")[1]}</small></b></div></th>'
        for m, rs in runs.items()) + "</tr>"
    for group, checks in results.items():
        body += f'<tr><th class="g">{group}</th></tr>'
        for check, by_run in checks.items():
            body += f'<tr><th class="r">{esc(VAGUE_SHORT.get(check, check))}</th>'
            for m, rs in runs.items():
                marks = "".join(
                    f'<div class="ck{"" if by_run.get(r["run"]) else " no"}"'
                    f'{tip(check, {"model": d.models[m].name, "result": "passed" if by_run.get(r["run"]) else "failed", "run": when(r["started"])})}>'
                    f'{"✓" if by_run.get(r["run"]) else "✕"}</div>' for r in rs)
                body += f'<td><div class="cs">{marks}</div></td>'
            body += "</tr>"
    several = any(len(rs) > 1 for rs in runs.values())
    return figure(
        "vague-request", "What each run did with the vague request",
        "The first four checks are what the prompt asks for. The rest is what a careful developer would probably also do."
        + (" A model with two runs has two marks per check." if several else ""),
        f'<table class="checks">{body}</table>')


CLOUD_SUITE = "cloud-qwen3.8-27b-kilo"       # Qwen3.8 27B, the full-precision model Bonsai compresses
CLOUD_JOBS = ("parson-array-find", "parson-json-pointer", "parson-json-patch")


def compression(d: Data) -> str:
    """Tokens per C job: the cloud's full-precision model in one session next to Bonsai and the
    others, in one session (the largest context they ran) and in the task loop."""
    cloud = {r["problem"]: r for r in d.t.runs if r["suite"] == CLOUD_SUITE and r["status"] == "complete"}
    if "bonsai" not in d.models or not cloud or not set(CLOUD_JOBS) <= set(d.round.problems):
        return ""
    cells, scale = d.cells(), Scale(4000, 240000, log=True)
    groups = []
    for mode in (ONE, LOOP):
        items = []
        for p in CLOUD_JOBS:
            lanes = ""
            for k, m in d.models.items():
                runs = [r for r in cells.get((p, mode, k), []) if r["status"] == "complete"]
                if mode == ONE and runs:
                    runs = [r for r in runs if num(r["context"]) == max(num(x["context"]) for x in runs)]
                lanes += lane("".join(dot(scale(num(r["output_tokens"])), m.color, tip(f"{m.name} · {d.round.problems[p]}", facts(r)))
                                      for r in runs), k)
            if mode == ONE:
                r = cloud[p]
                lanes += lane(dot(scale(num(r["output_tokens"])), MINT, tip(f"Qwen3.8 27B · {d.round.problems[p]}", facts(r))), "cloud")
            items.append((d.round.problems[p], [lanes]))
        groups.append((MODES[mode], items))
    took = sorted(round(num(r["hours"]) * 60) for r in cloud.values())
    return figure(
        "compression", "Tokens used on the three C jobs",
        f"Qwen3.8 27B is the uncompressed model behind Bonsai. It ran in the cloud, in one session per job, and took "
        f"{took[0]} to {took[-1]} minutes. Finished runs only, on a log scale.",
        rows(groups, [("", scale, [(5000, "5K"), (10000, "10K"), (20000, "20K"), (50000, "50K"), (100000, "100K"), (200000, "200K")], "tokens written")]),
        model_key(d) + key("Qwen3.8 27B (cloud)", MINT, model="cloud"))


# -- how the models work ----------------------------------------------------------------
def one_session_or_loop(d: Data) -> str:
    """Per model and job the best run in one session (48K or more) and in the task loop: the most
    hidden tests, then the fastest. The loop only next to a session."""
    best = {}
    for (p, mode, m), runs in d.cells().items():
        fit = [r for r in runs if mode == ONE or r["profile"] == "fast"]
        if fit:
            best[(p, mode, m)] = max(fit, key=lambda r: (num(r["score_passed"], 0), -num(r["hours"])))
    if not any((p, ONE, m) in best and mode == LOOP for p, mode, m in best):
        return ""
    hours, time_ticks = log_axis([num(r["hours"]) for r in best.values()], HOUR_TICKS)
    share = defaultdict(list)
    for (p, mode, _), r in best.items():
        if mode == ONE:
            share[p].append(num(r["score"], 0))
    items = []
    for p in sorted(share, key=lambda p: (-len(share[p]), -sum(share[p]) / len(share[p]), p)):
        lanes = ""
        for k, m in d.models.items():
            pair = [(mode, best[(p, mode, k)]) for mode in (ONE, LOOP) if (p, mode, k) in best and (p, ONE, k) in best]
            at = [hours(num(r["hours"])) for _, r in pair]
            marks = link(*at) if len(at) == 2 else ""
            for (mode, r), x in zip(pair, at):
                shape = ("sq" if mode == LOOP else "") + ("" if full_marks(r) else " hollow")
                marks += dot(x, m.color, tip(f"{m.name} · {d.round.problems[p]}", {"mode": MODES[mode].lower(), **facts(r)}), shape=shape)
                if not full_marks(r):
                    marks += words(x, score(r), cls="l" if x == min(at) else "r")
            lanes += lane(marks, k)
        items.append((d.round.problems[p], [lanes]))
    longer = []
    for k, m in d.models.items():
        both = [[best[(p, mode, k)] for mode in (ONE, LOOP)] for p in share if (p, ONE, k) in best and (p, LOOP, k) in best]
        ratios = [num(loop["hours"]) / num(one["hours"]) for one, loop in both if one["status"] == loop["status"] == "complete"]
        if ratios:
            longer.append((f"{gmean(ratios):.1f}×", m.name, m.color, k))
    return figure(
        "one-session-or-loop", "Time in one session and in the task loop",
        "The best run of each. Hollow marks didn't get the full score. Some single sessions had more than 48K of context.",
        f'<div class="tall">{rows([("", items)], [("", hours, time_ticks, "time")])}</div>',
        ("" if len(longer) == len(d.ran) else model_key(d)) + key("one session", SUBTEXT0) + key("task loop", SUBTEXT0, "sq"),
        draw.numbers("as long in the task loop as in one session, on average", longer) if longer else "")


def written(d: Data, r: dict) -> dict[str, float]:
    """The share of a run's output that was thinking, messages and tool calls, by characters.
    run.json's reasoning_share leaves tool calls out, so it overstates the thinking."""
    chars = {k: sum(num(s[k], 0) for s in d.steps_of[r["run"]]) for k in ("reasoning_chars", "text_chars", "tool_chars")}
    whole = sum(chars.values()) or 1
    return dict({k: v / whole for k, v in chars.items()}, chars=whole)


def stacked(about: str, parts: list[tuple[str, float, str]], extra=lambda name, share: {}) -> str:
    """One bar cut into parts of (name, amount, colour), labelled with their share where it fits."""
    whole, at, out = sum(v for _, v, _ in parts), 0.0, ""
    for name, v, color in parts:
        share = v / whole
        out += bar(100 * at, 100 * (at + share), color, tip(about, {name: f"{share:.0%}", **extra(name, share)}), f"{share:.0%}")
        at += share
    return out


NAME_COLUMN = 122        # px a row's name takes, next to its plot


def named_parts(first: list[tuple[str, float]], legend: str) -> tuple[str, dict]:
    """The names of a stacked bar's parts above the first bar, (name, amount) each, and the
    arguments for a legend that shows only where they have no room."""
    names, room = part_labels([(name, v / sum(v for _, v in first)) for name, v in first])
    room += NAME_COLUMN
    return (f'<div class="row labels {from_px(room)}"><span class="name"></span><div class="plot">{names}</div></div>',
            {"legend": legend, "legend_cls": below_px(room)})


SMALL = 10.5        # px, the text of a bar with many parts
PERCENT = Scale(0, 1)
PERCENT_TICKS = [(i / 4, f"{25 * i}%") for i in range(5)]


def where_time_goes(d: Data) -> str:
    parts = [("thinking", PURPLE), ("writing (answers, tool calls)", CREAM), ("reading prompts", ROSE), ("tools, start-up, other", GREY)]
    total = {m: [0.0] * 4 for m in d.models}
    for r in d.samples:
        secs, dec, pre = num(r["hours"], 0) * 3600, num(r["decode_seconds"], 0), num(r["prefill_seconds"], 0)
        thinking = written(d, r)["reasoning_chars"]
        for i, v in enumerate((dec * thinking, dec * (1 - thinking), pre, max(secs - dec - pre, 0))):
            total[r["model"]][i] += v
    items = [(MODELS[m].name, [stacked(MODELS[m].name, [(n, v, c) for (n, c), v in zip(parts, vs)],
                                       lambda name, share, vs=vs: {"time": hours_text(share * sum(vs) / 3600)})])
             for m, vs in total.items() if sum(vs)]
    if not items:
        return ""
    names, legend = named_parts([(n.split(" (")[0].split(",")[0], v) for (n, _), v in zip(parts, next(vs for vs in total.values() if sum(vs)))],
                                "".join(key(n, c, "sq") for n, c in parts))
    return figure("where-time-goes", "Where the time goes",
                  "Share of the total time of all runs in this round. Writing is answers and tool calls; the grey rest is tools and start-up.",
                  f'<div class="bars">{rows([("", [names, *items])], [("", PERCENT, PERCENT_TICKS, "")])}</div>', **legend)


PHASES = [   # the largest stands out, the rest are greys; after a task's done is with the sessions without an edit
    ("planning", ("planning",), draw.SURFACE2), ("before the first edit", ("before",), TEXT),
    ("until the task's check passes", ("work",), OVERLAY1), ("after that", ("after",), draw.SURFACE1),
    ("the rest", ("done", "no edit"), SURFACE0),
]


def time_by_phase(d: Data) -> str:
    """The models' time in the task loop, by what a session had reached (extract.phase_rows)."""
    models = {r["run"]: r["model"] for r in d.samples if r["mode"] == LOOP}
    total = defaultdict(lambda: [0.0, 0.0])
    for p in d.t.phases:
        if p["run"] in models:
            spent = total[(models[p["run"]], p["phase"])]
            spent[0] += num(p["reading"])
            spent[1] += num(p["writing"])
    items, amounts = [], []
    for m, model in d.models.items():
        parts = {name: [sum(total[(m, p)][i] for p in ps) for i in (0, 1)] for name, ps, _ in PHASES}
        if not sum(map(sum, parts.values())):
            continue
        amounts = amounts or [(name, sum(parts[name])) for name, *_ in PHASES]
        items.append((model.name, [stacked(model.name, [(name, sum(parts[name]), color) for name, _, color in PHASES],
                                           lambda name, share, parts=parts: {
                                               "reading prompts": hours_text(parts[name][0] / 3600),
                                               "thinking and writing": hours_text(parts[name][1] / 3600)})]))
    if not items:
        return ""
    names, legend = named_parts(amounts, "".join(key(n, c, "sq") for n, _, c in PHASES))
    return figure(
        "time-by-phase", "Where the time goes in the task loop",
        "Share of the models' time, without tools, by how far a task's session had got. The plan names a command that checks each task. "
        "The rest is what came after a task was done, and sessions that changed nothing.",
        f'<div class="bars">{rows([("", [names, *items])], [("", PERCENT, PERCENT_TICKS, "")])}</div>', **legend)


def hundred_tokens(d: Data) -> str:
    """What the task loop's output was: tokens split by characters, as the logs don't count them
    apart. Code that stayed is the lines the final diff adds."""
    parts = [("thinking", PURPLE), ("messages", GREY), ("commands, drafts, notes", SAGE), ("code that stayed", CREAM)]
    total = {m: [0.0] * 4 for m in d.models}
    for r in d.samples:
        if r["mode"] != LOOP:
            continue
        share, tokens = written(d, r), num(r["output_tokens"], 0)
        stayed = min(num(r["diff_chars"], 0) / share["chars"], share["tool_chars"])
        for i, v in enumerate((share["reasoning_chars"], share["text_chars"], share["tool_chars"] - stayed, stayed)):
            total[r["model"]][i] += v * tokens
    cols, room = [], 230 * min(sum(1 for vs in total.values() if sum(vs)), 3)        # for the names below the squares
    for m, vs in total.items():
        if not sum(vs):
            continue
        exact = [100 * v / sum(vs) for v in vs]
        n = [int(v) for v in exact]
        for i in sorted(range(4), key=lambda i: n[i] - exact[i])[:100 - sum(n)]:      # round to 100 in all
            n[i] += 1
        squares = "".join(f'<i style="--c:{c}"></i>' * k for (_, c), k in zip(parts, n))
        numbers = "".join(f'<b>{k}</b><i style="--c:{c}"></i><span><span class="{from_px(room)}">{name}</span></span>' for (name, c), k in zip(parts, n))
        cols.append(f'<div><div class="mname">{MODELS[m].name}</div><div class="waffle">{squares}</div>'
                    f'<div class="parts">{numbers}</div></div>')
    if not cols:
        return ""
    return figure(
        "hundred-tokens", "Out of every 100 tokens",
        "What the models wrote in the task loop, estimated from the length of the text. Code that stayed is every line in the "
        "final diff, reports and tests included.",
        f'<div class="cols keep{" four" if len(cols) > 3 else ""}" style="grid-template-columns:repeat({len(cols)}, minmax(0, 1fr))">{"".join(cols)}</div>',
        "".join(key(n, c, "sq") for n, c in parts), legend_cls=below_px(room))


def before_first_change(d: Data) -> str:
    """What a model does before it first changes a file, next to how much it adds in the end. A
    column is a job that all the models changed something in, at the median of a model's runs."""
    jobs = d.shared(lambda r: r["profile"] == "fast" and r["tokens_before_edit"])
    if len(jobs) < 3 or len(d.ran) < 2:
        return ""
    body = ""
    for caption, field, most, scale, ticks, show in (
            ("tokens written before the first change", "tokens_before_edit", "wrote the most", None, 10000, lambda v: f"{v / 1000:.1f}K"),
            ("files opened and commands run before it", "looks_before_edit", "looked the most", None, 10, lambda v: f"{v:.0f}"),
            ("lines added by the end", "diff_lines", "added the most", "log", 0, lambda v: f"{v:,.0f}")):
        at = {job: {m: median([num(r[field]) for r in rs]) for m, rs in runs.items()} for job, runs in jobs.items()}
        order = sorted(at, key=lambda job: max(at[job].values()))
        top = max(v for by in at.values() for v in by.values())
        if scale:
            low = min(v for by in at.values() for v in by.values())
            y, marks = log_axis([max(low, 1), top], LINE_TICKS)
        else:
            y = Scale(0, top * 1.05)
            marks = [(v, f"{v // 1000}K" if v >= 1000 else str(v)) for v in range(0, int(top) + 1, ticks)]
        lead = Counter(next(iter(m for m, v in by.items() if v == max(by.values()))) for by in at.values()
                       if list(by.values()).count(max(by.values())) == 1).most_common(1)
        note = f"{MODELS[lead[0][0]].name} {most} on {lead[0][1]} of {len(at)} jobs" if lead else ""
        plot = Plot(Scale(-0.5, len(at) - 0.5), y, [], marks, 118, xlabel=note)
        for i, job in enumerate(order):
            for n, m in enumerate(d.ran):      # a little beside each other, so that none hides
                runs = jobs[job][m]
                plot.dot(i + 0.15 * (n - (len(d.ran) - 1) / 2), at[job][m], MODELS[m].color, tip(f"{MODELS[m].name} · {job_name(d, *job)}", {
                    caption.split(" before")[0].split(" by")[0]: ", ".join(f"{num(r[field]):,}" for r in runs), "score": ", ".join(map(score, runs))}), model=m)
        middle = [(show(median([by[m] for by in at.values()])), model.name, model.color, m) for m, model in d.ran.items()]
        body += f'<div class="beside">{draw.numbers(caption, middle)}{plot.html()}</div>'
    return figure(
        "before-first-change", "Before the first change",
        f"One column is one job that {'both' if len(d.ran) == 2 else 'all'} models did, in the task loop or in one session, "
        "sorted from low to high. The big numbers are medians over these jobs. Planning counts.", body)


def plans(d: Data) -> str:
    runs = {r["run"]: r for r in d.samples if r["mode"] == LOOP and r["profile"] != "lite"}
    count = Counter(t["run"] for t in d.t.tasks if t["run"] in runs and t["task"] != "T0")
    if not count:
        return ""
    top = max(count.values())
    scale = Scale(0, top + 1)
    items = []
    for p in d.jobs(LOOP):
        lanes = ""
        for k, m in d.models.items():
            same = defaultdict(list)
            for r in d.cells().get((p, LOOP, k), []):
                if count[r["run"]]:
                    same[count[r["run"]]].append(r)
            lanes += lane("".join(
                dot(scale(n), m.color, tip(f"{m.name} · {d.round.problems[p]}", {"tasks planned": n, "runs": len(rs) if len(rs) > 1 else "",
                                                                         UNITS[rs[0]["score_unit"]]: ", ".join(map(score, rs))}))
                for n, rs in same.items()), k)
        items.append((d.round.problems[p], [lanes]))
    jobs = d.shared(lambda r: count[r["run"]] > 0)
    average = [(f"{sum(sum(count[r['run']] for r in rs[m]) / len(rs[m]) for rs in jobs.values()) / len(jobs):.0f}", model.name, model.color, m)
               for m, model in d.ran.items()] if jobs else []
    return figure("plans", "How many tasks each model planned", "Every run in the task loop is a dot.",
                  (draw.numbers(f"tasks on average, on the {len(jobs)} jobs all of them planned" if len(d.ran) > 1 else "tasks on average", average)
                   if jobs else "")
                  + rows([("", items)], [("", scale, [(i, str(i)) for i in range(0, top + 2, 2 if top < 24 else 5)], "tasks planned")]), "" if jobs else model_key(d))


def tools(d: Data) -> str:
    """Tool calls by kind, then the bash calls by program. A call that ran several programs
    (`make | tail`) counts once for each, and the bar is shared out in proportion."""
    kinds = {"read": CREAM, "edit": SAGE, "write": ROSE, "bash": PURPLE, "other tools": GREY}
    calls, programs = {m: Counter() for m in d.models}, {m: Counter() for m in d.models}
    for r in d.samples:
        for step in d.steps_of[r["run"]]:
            for tool in filter(None, step["tools"].split(";")):
                calls[r["model"]][tool if tool in kinds else "other tools"] += 1
            for call in filter(None, (step.get("commands") or "").split(";")):
                programs[r["model"]].update(p for p in call.split("+") if p != "?")
    calls, programs = ({m: n for m, n in counts.items() if n} for counts in (calls, programs))
    if not calls:
        return ""
    first = next(iter(calls.values()))
    names, legend = named_parts([(k, first[k]) for k in kinds], "".join(key(n, c, "sq") for n, c in kinds.items()))
    bars = [names] + [(MODELS[m].name, [stacked(MODELS[m].name, [(k, n[k], c) for k, c in kinds.items()],
                                                lambda name, share, n=n: {"calls": f"{n[name]:,}"})]) for m, n in calls.items()]
    body = rows([("", bars)], [("", PERCENT, PERCENT_TICKS, "")])
    share = Counter()        # of a model's bash calls, summed over the models: the same order for all
    for uses in programs.values():
        for prog, n in uses.items():
            share[prog] += n / sum(uses.values())
    shades = [PURPLE, "#5f4391"]        # neighbours differ, as the names need an edge between them

    def programs_bar(m: str) -> str:
        """A bar for each number of programs it can name, of which CSS shows the one that fits the
        width. So each part has its name, and "other" is exactly those without one."""
        uses, bars = programs[m], ""
        whole = sum(uses.values())
        room = {prog: draw.bar_room(prog, n / whole, SMALL) for prog, n in uses.items()}
        fits = sorted((prog for prog in room if room[prog] <= draw.WIDEST), key=lambda prog: room[prog])
        for k in range(len(fits) + 1):
            named = sorted(fits[:k], key=lambda prog: -share[prog])
            rest = [(prog, n) for prog, n in uses.most_common() if prog not in named]
            parts = [(prog, uses[prog], shades[i % 2], "") for i, prog in enumerate(named)]
            parts.append(("other", sum(n for _, n in rest), GREY, ", ".join(f"{prog} {n / whole:.0%}" for prog, n in rest[:4])))
            at, cells = 0.0, ""
            for prog, n, color, mostly in parts:
                about = tip(f"{MODELS[m].name} · {prog}", {"share": f"{n / whole:.0%}", "times": f"{n:,}", "mostly": mostly})
                cells += bar(100 * at, 100 * (at + n / whole), color, about, prog, "sub", size=SMALL)
                at += n / whole
            shows = (from_px(room[fits[k - 1]]) if k else "") + " " + (below_px(room[fits[k]]) if k < len(fits) else "")
            bars += f'<div class="{shows.strip()}">{cells}</div>'
        return bars

    if programs:        # not on a phone, where most programs would be in "other"
        body += (f'<div class="{from_px(600)}"><h4 class="next">What bash ran</h4>'
                 '<p class="sub">Programs with too little room for their name are in “other”.</p>'
                 + rows([("", [(MODELS[m].name, [programs_bar(m)]) for m in programs])], [("", PERCENT, PERCENT_TICKS, "")]) + "</div>")
    return figure("tools", "Which tools the models used", "Share of all tool calls in this round.", f'<div class="bars">{body}</div>', **legend)


# Word for word from the reasoning in these runs' logs, cut where a sentence or clause ends
QUOTES = {
    "bonsai": ["Ugh, I keep going back and forth.",             # 2026-12-17-0046
               "I think I finally get it!!",                    # 2026-12-18-1810; followed by "no wait"
               "Hmm, hmm, hmm.",                                # the same thought
               "Damn it—I wrote a weird line"],                 # 2026-12-20-1457
    QWEN: ["Wait. Wait wait wait.",                             # 2026-12-19-0733
           "Oh. I think I've got it!!!",                        # 2026-12-20-0225, the failing test in test_runs; it hadn't
           "Actually, you know what?",                          # 2026-12-19-0733
           "I give up trying to remember the exact BNF"],       # 2026-12-21-0410
    GLIMMER: ["Wait why did I write comma?",                     # 2026-12-22-0140
              "Actually keep simple?",                           # 2026-12-22-0643
              "Hmm might be overkill but safe.",                 # 2026-12-22-0643
              "Oops - my loop didn't actually construct?"],      # 2026-12-22-0509
}


def thinking_out_loud(d: Data) -> str:
    """How many words of reasoning go by, on average, until each word of extract.WORDS comes up.
    Words that came up fewer than 10 times in all are left out."""
    models = {r["run"]: r["model"] for r in d.samples}
    count = Counter()
    for w in d.t.words:
        if w["run"] in models:
            count[(models[w["run"]], w["word"])] += num(w["count"], 0)
    total = {w: sum(count[(m, w)] for m in d.models) for w in dict.fromkeys(w["word"] for w in d.t.words) if w}
    scale = Scale(300000, 100, log=True)
    items = []
    for w in sorted((w for w in total if total[w] >= 10), key=lambda w: -total[w]):
        lanes = "".join(lane(dot(scale(count[(k, "")] / count[(k, w)]), m.color, tip(f"{m.name} · “{w}”", {
            "once every": f"{count[(k, '')] / count[(k, w)]:,.0f} words", "times": f"{count[(k, w)]:,}"})) if count[(k, w)] else "", k)
            for k, m in d.models.items())
        items.append((f"“{w}”", [lanes]))
    if not items:
        return ""
    most = max(total, key=lambda w: total[w])
    often = [(f"{count[(k, '')] / count[(k, most)]:,.0f}", m.name, m.color, k) for k, m in d.models.items() if count[(k, most)]]
    quotes = "".join(f'<div><div class="mname"><i style="--c:{m.color}"></i>{m.name}</div>'
                     + "".join(f"<blockquote>“{esc(q)}”</blockquote>" for q in QUOTES.get(k, [])) + "</div>"
                     for k, m in d.models.items())
    return figure(
        "thinking-out-loud", "Thinking out loud",
        "How often some words come up in the models' reasoning. Further right is more often, on a log scale.",
        draw.numbers(f"words of thinking for every “{most}”", often)
        + rows([("", items)], [("", scale, [(v, f"{v:,}") for v in (100000, 10000, 1000, 100)], "words of thinking for each use")])
        + f'<div class="cols quotes" style="grid-template-columns:repeat({len(d.models)}, minmax(0, 1fr))">{quotes}</div>', "" if len(often) == len(d.ran) else model_key(d))


# -- single runs -----------------------------------------------------------------------
def starts(d: Data, run: str) -> dict[int, float]:
    """When each session began, in hours since the run did."""
    sessions = d.sessions_of[run]
    zero = datetime.fromisoformat(sessions[0]["started"])
    return {int(s["n"]): (datetime.fromisoformat(s["started"]) - zero).total_seconds() / 3600 for s in sessions}


# A task session ends this many tokens before its window is full (2K each for the reasoning
# budget, the answer and a margin), and bonsai's message comes at 80% of what is left
SESSION_RESERVE = 6144
WINDOW = 49152


def long_runs(d: Data) -> list[dict]:
    return [r for r in (d.latest(d.round.long_job, m) for m in d.models) if r]


def task_labels(d: Data, r: dict, plot: Plot, y: float, longest: float) -> None:
    """A task's name where its first session starts, on pages wide enough for it."""
    begin, first = starts(d, r["run"]), {}
    for s in d.sessions_of[r["run"]]:
        first.setdefault(s["task"], (plot.x(min(begin[int(s["n"])], longest)), s["title"]))
    top = round(100 - plot.y(y), 2)
    for (task, (x, title)), room in zip(first.items(), fitting([(x, text_px(task, 11) + 3) for task, (x, _) in first.items()], gap=3)):
        plot.marks.append(f'<span class="w in {from_px(room)}" style="left:min({x}%, 100% - {text_px(task, 11) + 3:.0f}px);top:{top}%"'
                          f'{tip(f"{task}: {title}")}>{esc(task)}</span>')


SINCE_START = "time since the start"


def hour_ticks(longest: float) -> list[tuple[float, str]]:
    return [(h, f"{h} h" if h else "0") for h in range(int(longest) + 1)]


def run_title(d: Data, r: dict) -> str:
    m = MODELS[r["model"]]
    return (f'<div class="mname"><i style="--c:{m.color}"></i>{m.name}<span>{score(r)} {UNITS[r["score_unit"]]} in '
            f'{num(r["hours"]):.1f} h</span></div>')


JOB_NAMES = {"parson-json-patch": "JSON Patch", "parson-json-pointer": "JSON Pointer"}


def context_use(d: Data) -> str:
    """Each session's context as it grows; marks where bonsai asked the agent to wrap up and
    where a session ran out of room."""
    picks = long_runs(d)
    if not picks:
        return ""
    limit, longest, body = WINDOW - SESSION_RESERVE, max(num(r["hours"]) for r in picks), ""
    for r in picks:
        begin, color = starts(d, r["run"]), MODELS[r["model"]].color
        wrap_up = 0.8 * limit
        plot = Plot(Scale(0, longest), Scale(0, WINDOW), hour_ticks(longest), [(0, "0"), (16384, "16K"), (32768, "32K"), (WINDOW, "48K")],
                    150, xlabel=SINCE_START, cls="lines")
        plot.level(limit, "limit", "full")
        plot.level(wrap_up, "wrap up")
        steps = defaultdict(list)
        for s in d.steps_of[r["run"]]:
            if num(s["context"]) and int(s["session"]) in begin:
                steps[int(s["session"])].append((begin[int(s["session"])] + num(s["t"], 0) / 3600, num(s["context"])))
        for s in d.sessions_of[r["run"]]:
            mine = steps[int(s["n"])]
            plot.line(mine, color, area=True)
            hit = next((h for h, c in mine if c >= wrap_up), None)
            if s["nudged"] == "True" and hit is not None:
                plot.sign(hit, wrap_up, "▼", tip("asked to wrap up", {"task": s["task"], "after": hours_text(hit)}))
            if s["context_full"] == "True" and mine:
                plot.sign(*mine[-1], "✚", tip("context full", {"task": s["task"], "after": hours_text(mine[-1][0])}))
        task_labels(d, r, plot, WINDOW, longest)
        body += run_title(d, r) + plot.html()
    return figure(
        "context-use", f"Context use during the {JOB_NAMES.get(d.round.long_job, d.round.long_job)} job",
        "Each drop to the bottom is a new session. T0 is the planning, the others are the tasks. "
        f"At the dashed line, bonsai asks the model to wrap up. At the limit, {limit // 1024}K, it ends the session.", body,
        key("asked to wrap up", TEXT, "sign").replace("></i>", ">▼</i>") + key("context full", TEXT, "sign").replace("></i>", ">✚</i>"))


# What a run was stuck on, read from its log: test_runs adds the note to its longest red stretch
STUCK = {"2026-12-20-0225": "a mistake in that test"}


def test_runs(d: Data) -> str:
    """Every result of the project's own tests during the runs of context_use."""
    results = {r["run"]: [(num(t["t"]) / 3600, num(t["tests"]), t["passed"] == "1") for t in d.t.tests if t["run"] == r["run"]]
               for r in long_runs(d)}
    picks = [r for r in long_runs(d) if results[r["run"]]]
    if not picks:
        return ""
    longest = max(num(r["hours"]) for r in picks)
    low = min(n for ts in results.values() for _, n, _ in ts)
    top = max(n for ts in results.values() for _, n, _ in ts)
    low, top, body = low // 100 * 100, top + 100, ""
    for r in picks:
        color, begin, ts = MODELS[r["model"]].color, starts(d, r["run"]), results[r["run"]]
        plot = Plot(Scale(0, longest), Scale(low, top), hour_ticks(longest), [(v, str(v)) for v in range(low, top, 200)], 180, xlabel=SINCE_START, cls="wide")
        for i, s in enumerate(d.sessions_of[r["run"]]):
            if i % 2 == 0:
                at = begin[int(s["n"])]
                plot.stripe(at, min(at + num(s["seconds"], 0) / 3600, longest))
        plot.line([(h, n) for h, n, _ in ts], color, step=True)
        for h, n, ok in ts:
            about = tip("all pass" if ok else "some fail", {"tests passing": n, "after": hours_text(h)})
            plot.dot(h, n, color, about, "small") if ok else plot.sign(h, n, "✚", about)
        stuck = STUCK.get(r["run"][:15])
        if stuck:        # the longest time the tests stayed red
            red, spans = None, []
            for h, n, ok in ts:
                if not ok and red is None:
                    red = h
                elif ok and red is not None:
                    spans.append((h - red, red, h, n))
                    red = None
            took, start, end, n = max(spans)
            plot.line([(start, n - 45), (end, n - 45)], SUBTEXT0, cls="thin")
            plot.text(end, n - 45, f"{took * 60:.0f} minutes on one failing test because of {stuck}", "note")
        task_labels(d, r, plot, top, longest)
        body += run_title(d, r) + plot.html()
    return figure(
        "test-runs", f"A night on {JOB_NAMES.get(d.round.long_job, d.round.long_job)}",
        "Every time a model ran the project's tests. A step up is new tests that pass. The stripes are sessions, "
        "labelled with the task they worked on.", body,
        key("all pass", SUBTEXT0) + key("some fail", TEXT, "sign").replace("></i>", ">✚</i>"))


def sessions(d: Data) -> str:
    """One row per session, one block per tool call. Of each model's runs of the long job, the
    slowest that passed every hidden test."""
    kinds = {"look at files": OVERLAY0, "change files": CREAM, "run tests": SAGE, "other commands": PURPLE, "save progress": TEXT}
    picks = []
    for m in d.models:
        runs = [r for r in d.cells().get((d.round.long_job, LOOP, m), []) if r["profile"] == "fast" and full_marks(r)]
        if runs:
            picks.append(max(runs, key=lambda r: num(r["hours"])))
    if not picks:
        return ""
    calls = {r["run"]: defaultdict(list) for r in picks}
    for c in d.t.calls:
        if c["run"] in calls:
            calls[c["run"]][int(c["session"])].append(c["kind"])
    widest = max(len(ks) for by in calls.values() for ks in by.values())
    body = ""
    for r in picks:
        body += run_title(d, r)
        for s in d.sessions_of[r["run"]]:
            mine = calls[r["run"]][int(s["n"])]
            blocks = "".join(f'<i style="--c:{kinds.get(k, GREY)}"></i>' for k in mine)
            body += (f'<div class="strip"{tip(s["task"] + ": " + s["title"], {"tool calls": len(mine), "time": hours_text(num(s["seconds"], 0) / 3600)})}>'
                     f'<span>{s["task"]}</span><div>{blocks}</div></div>')
    return figure(
        "sessions", "What a session looks like",
        f"One {JOB_NAMES.get(d.round.long_job, d.round.long_job)} run per model. Every row is a session, every block one tool call.",
        f'<div style="--n:{widest}">{body}</div>', "".join(key(n, c, "sq") for n, c in kinds.items()))


# -- the Mac ---------------------------------------------------------------------------
GIB = 2 ** 30
EXPERT_GB = 0.23                     # Qwen's experts of one layer
MEMORY = [   # model, profile, bench, its profile there, context, KV cache, GiB of weights, KiB a token, layers of experts on the CPU
    ("bonsai", "fast", "2026-12-16-2058", "fast", 49152, "f16", 5993834848 / GIB, 64, 0),
    ("bonsai", "long", "2026-12-16-0047", "long-ptq1", 131072, "q4_0", 5993834848 / GIB, 64, 0),
    (QWEN, "fast", "2026-12-16-2322", "fast", 49152, "f16", 11876524128 / GIB, 20, 10),
    (QWEN, "long", "2026-12-16-1913", "long", 98304, "q4_0", 11876524128 / GIB, 20, 14),
    (GLIMMER, "fast", "2026-12-19-1944", "fast", 49152, "f16", 10740580128 / GIB, 13, 0),
    (GLIMMER, "long", "2026-12-19-2023", "long", 131072, "q4_0", 10740580128 / GIB, 13, 0),
]
LIMIT_GB = 13.3


def memory(d: Data) -> str:
    parts = [("macOS (idle)", GREY), ("weights", PURPLE), ("KV cache", CREAM), ("buffers, other", SAGE)]
    paged = ("experts on the CPU (not wired)", OVERLAY1)
    scale, groups = Scale(0, 16), []
    limit = f'<i class="limit" style="left:{scale(LIMIT_GB)}%"></i>'
    for m, model in d.models.items():
        items = []
        for m_, profile, bench, at_profile, context, kv, weights, kib, cpu in MEMORY:
            found = [b for b in d.t.benches if b["bench"].startswith(bench) and b["profile"] == at_profile]
            if m_ != m or not found:
                continue
            wired = max(num(b["peak_wired_gb"], 0) for b in found)
            idle = num(found[0]["idle_wired_gb"], 2.0) or 2.0
            if idle > 3:      # measured with another model still loaded: take a typical idle Mac
                idle = 2.0
            on_gpu = weights - cpu * EXPERT_GB
            cache = context * kib / (4 if kv == "q4_0" else 1) / 2 ** 20
            sizes = [idle, on_gpu, cache, max(wired - idle - on_gpu - cache, 0), cpu * EXPERT_GB]
            title = f"{model.name} {profile}, {context // 1024}K"
            at, cell = 0.0, f'<b class="bar flat" style="left:0;width:100%;--c:{SURFACE0}"></b>'
            for (name, color), v in zip(parts + [paged], sizes):
                if v > 0:
                    cell += bar(scale(at), scale(at + v), color, tip(title, {name: f"{v:.1f} GB", "wired in all": f"{wired:.1f} GB",
                                                                             "KV cache type": kv}), f"{v:.1f}" if name != paged[0] else "",
                                "away" if name == paged[0] else "")
                at += v
            items.append((f"{profile}, {context // 1024}K", [cell + limit + words(99, f"{wired:.1f} GB", cls="strong end " + from_px(6000 / max(100 - scale(max(at, LIMIT_GB)), 0.1)))]))
        if items:
            groups.append((model.name, items))
    if not groups:
        return ""
    used = parts + ([paged] if QWEN in d.models else [])
    return figure(
        "memory", "Where the memory goes",
        f"Peak wired memory on a 16 GB Mac. Everything gets very slow to the right of the dashed line, at about {LIMIT_GB} GB."
        + (f" {MODELS[QWEN].name}'s experts on the CPU aren't wired, so they don't count." if QWEN in d.models else "")
        + " Weights and cache are calculated, the rest is measured.",
        f'<div class="bars">{rows(groups, [("", scale, [(v, f"{v} GB" if v else "0") for v in range(0, 17, 4)], "")])}</div>',
        "".join(key(n, c, "sq away" if n == paged[0] else "sq") for n, c in used))


def bench_line(d: Data, bench: str, profile: str) -> list[tuple[float, float]]:
    return sorted((num(b["prompt_tokens"]), num(b["decode_tps"])) for b in d.t.benches
                  if b["bench"].startswith(bench) and b["profile"] == profile and num(b["decode_tps"]))


SPEED_BENCHES = {"bonsai": ("2026-12-15-0914", "fast-ptq1"), QWEN: ("2026-12-16-1834", "fast"), GLIMMER: ("2026-12-19-1944", "fast")}


def speed_by_context(d: Data) -> str:
    panels = [("The models, 48K, f16 cache", [(m.name, *SPEED_BENCHES[k], m.color) for k, m in d.models.items() if k in SPEED_BENCHES])]
    if "bonsai" in d.models:
        panels += [("Bonsai: cache types, old setup", [("f16", "2026-12-03-1329", "fast", DARK_BLUE),
                                                         ("q4_0", "2026-12-03-1813", "long", SUBTEXT0),
                                                         ("q8_0", "2026-12-03-1358", "q8-64k", SUBTEXT0)])]
    panels = [(title, [(name, bench_line(d, bench, profile), color) for name, bench, profile, color in lines])
              for title, lines in panels]
    panels = [(title, drawn) for title, series in panels for drawn in [[s for s in series if s[1]]] if drawn]
    if not panels:
        return ""
    body = ""
    for title, series in panels:
        series_end = {name: pts[-1][0] for name, pts, _ in series}
        far = max(series_end.values())
        plot = Plot(Scale(0, far), Scale(0, 24), [(v, f"{v // 1000}K" if v else "0") for v in range(0, int(far) + 1, 20000 if far > 50000 else 10000)],
                    [(v, str(v)) for v in (0, 8, 16, 24)], 190, xlabel="tokens in the prompt", cls="names")
        label = {}       # the names' heights, at least 1.9 apart
        for name, pts, _ in sorted(series, key=lambda s: s[1][-1][1]):
            label[name] = max([pts[-1][1]] + [y + 1.9 for n, y in label.items() if abs(series_end[n] - pts[-1][0]) < far / 5])
        for name, pts, color in series:
            plot.line(pts, color)
            for x, y in pts:
                plot.dot(x, y, color, tip(f"{name}", {"prompt": f"{x:,} tokens", "speed": f"{y:.1f} tokens/s"}), "small")
            plot.text(pts[-1][0], label[name], name, "r")
        body += f"<div><h4>{esc(title)}</h4>{plot.html()}</div>"
    return figure("speed-by-context", "Speed as the prompt gets longer",
                  "Tokens per second against the length of the prompt, from the benchmarks.",
                  f'<div class="cols some">{body}</div>')


DRAFTS = [("bonsai", "no drafts", "2026-12-15-0914", "fast-ptq1"), ("bonsai", "MTP", "2026-12-15-1852", "fast-mtp"),
          ("bonsai", "n-gram", "2026-12-15-0931", "fast-ngram"), (QWEN, "no drafts", "2026-12-16-1834", "fast"),
          (QWEN, "MTP, 1 token", "2026-12-16-1844", "mtp1-qwen-35b"), (QWEN, "MTP, 2 tokens", "2026-12-16-1839", "mtp-qwen-35b")]


QWEN4_LAYERS = 10        # what its fast profile uses


def settings(d: Data) -> str:
    """Generation speed at a prompt of about 4K with and without drafts, and for Qwen by how
    many layers keep their experts on the CPU: the mean of every benchmark of the setting."""
    scale, groups = Scale(0, 30), []

    def row(name: str, speed: float, color: str, about: dict, used: bool) -> tuple:
        cell = bar(0, scale(speed), color, tip(name, about), cls="flat" + ("" if used else " faint"))
        return name, [cell + words(scale(speed), f"{speed:.1f}", cls="r strong" if used else "r")]

    for m, model in d.models.items():
        items = []
        for m_, name, bench, profile in DRAFTS:
            speeds = [v for tokens, v in bench_line(d, bench, profile) if tokens < 5000]
            if m_ == m and speeds:
                items.append(row(name, sum(speeds) / len(speeds), model.color, {"benchmarks": len(speeds)}, name == "no drafts"))
        if items:
            groups.append((f"{model.name}, with and without draft tokens", items))
    if QWEN in d.models:
        layers = defaultdict(list)       # every benchmark of a 48K (or 16K) f16 window without drafts
        for b in d.t.benches:
            if (b["model"] == QWEN and num(b["decode_tps"]) and 3000 < num(b["prompt_tokens"], 0) < 5000 and num(b["cpu_moe"])
                    and b["kv"] == "f16" and not b["spec"] and num(b["context"]) in (16384, 49152)):
                layers[num(b["cpu_moe"])].append(b)
        items = []
        for n, bs in sorted(layers.items()):
            read = sum(num(b["paged_in_gb"], 0) for b in bs) / len(bs)
            small = all(num(b["context"]) < WINDOW for b in bs)
            items.append(row(f"{n} layers" + (", 16K" if small else ""), sum(num(b["decode_tps"]) for b in bs) / len(bs), PEACH,
                             {"read from the SSD": f"{read:.1f} GB", "benchmarks": len(bs)}, n == QWEN4_LAYERS))
        groups.append((f"{MODELS[QWEN].name}, layers with experts on the CPU", items))
    if not groups:
        return ""
    return figure(
        "settings", "Speed with other settings",
        "Tokens per second after a 4K prompt, averaged over all benchmarks. The bright bars are what the fast profile uses."
        + (f" With 6 layers, {MODELS[QWEN].name} only had room for 16K of context." if QWEN in d.models else ""),
        f'<div class="bars thin">{rows(groups, [("", scale, [(v, str(v)) for v in range(0, 31, 10)], "tokens per second")])}</div>')


# -- the project so far ------------------------------------------------------------------
MILESTONES = [   # (date, label or "" for the model's name, line above the plot, the model it is about); speed_over_time and reference_job share them
    ("2026-12-06T00:00", "new agent", 1, "bonsai"),
    ("2026-12-08T00:00", "f16 cache", 0, "bonsai"),
    ("2026-12-14T12:00", "", 0, QWEN),
    ("2026-12-15T09:00", "PrismML", 1, "bonsai"),
    ("2026-12-19T17:00", "", 0, GLIMMER),
]


def by_setup(d: Data, runs: list[dict], show) -> list[tuple[str, str, str, str]]:
    """The big numbers for figures that show Bonsai's old setup apart: show(runs) for each."""
    groups = defaultdict(list)
    for r in runs:
        groups[setup(r)].append(r)
    order = [OLD_SETUP, *d.models]
    return [(show(rs), name, color, k) for (name, color, k), rs in sorted(groups.items(), key=lambda g: order.index(g[0][2]))]


def stamp(started: str) -> float:
    return datetime.fromisoformat(started).timestamp()


def day_ticks(first: str, last: str, every: int = 2) -> list[tuple[float, str]]:
    day, end, out = datetime.fromisoformat(first[:10]), datetime.fromisoformat(last), []
    while day <= end:
        if day.timestamp() >= stamp(first):
            out.append((day.timestamp(), f"{day.day} {day:%b}"))
        day += timedelta(days=every)
    return out


def dated(d: Data, plot: Plot, skip: tuple = ()) -> None:
    for date, label, row, model in MILESTONES:
        if model in d.models and label not in skip and plot.x.lo < stamp(date) < plot.x.hi:
            plot.upright(stamp(date), label or MODELS[model].name, row)


POINTER = "parson-json-pointer"
STORY_ENDS = {"bonsai": "2026-12-17", QWEN: "2026-12-17"}      # reference_job, without the later repeats


def finished_pointer_runs(d: Data) -> list[dict]:
    """The JSON Pointer job in the task loop, without broken runs: those that crashed the hidden
    tests or failed more than 5 of them."""
    return [r for r in d.history if r["problem"] == POINTER and r["mode"] == LOOP
            and r["status"] in ("complete", "stopped", "failed") and num(r["output_tokens"])
            and num(r["score_total"], 0) - num(r["score_passed"], 0) <= 5]


def reference_job(d: Data) -> str:
    until = max((STORY_ENDS.get(m, "9999") for m in d.models), default="9999")
    runs = [r for r in finished_pointer_runs(d) if r["started"] < until]
    if len(runs) < 3:
        return ""
    first, last = runs[0]["started"], runs[-1]["started"]
    day = 86400
    plot = Plot(Scale(stamp(first) - day / 4, stamp(last) + day / 4), Scale(0.5, 16, log=True), day_ticks(first, last),
                [(h, f"{h} h" if h >= 1 else "½ h") for h in (0.5, 1, 2, 4, 8, 16)], 320)
    dated(d, plot)
    for r in runs:
        name, color, k = setup(r)
        plot.dot(stamp(r["started"]), num(r["hours"]), color, tip(name, dict(facts(r), agent=r["harness"].capitalize(), bonsai=r["bonsai"])),
                 "" if full_marks(r) else "hollow", k)
    text = f"first run, {hours_text(num(runs[0]['hours']))}"
    plot.text(stamp(first), num(runs[0]["hours"]), text, "r strong")
    named = plot.name_dots(setups(runs), [(*plot.at(stamp(first), num(runs[0]["hours"])), 10, 10 + text_px(text))])
    return figure(
        "reference-job", "How long the JSON Pointer job took",
        "Every finished run in the task loop, except broken ones. Hollow dots failed 1 to 4 of 44 hidden tests. The hours are on a log scale.",
        plot.html(), "" if named else model_key(d, old_setup=True))


def speed_over_time(d: Data) -> str:
    runs = [r for r in d.history if num(r["avg_tok_per_s"]) and r["kv"] in ("f16", "q4_0")]
    if len(runs) < 3:
        return ""
    first, last, day = runs[0]["started"], runs[-1]["started"], 86400
    plot = Plot(Scale(stamp(first) - day / 4, stamp(last) + day / 4), Scale(0, 22), day_ticks(first, last),
                [(v, str(v)) for v in range(0, 21, 5)], 280)
    dated(d, plot, skip=("new agent",))
    for r in runs:
        name, color, k = setup(r)
        plot.dot(stamp(r["started"]), num(r["avg_tok_per_s"]), color,
                 tip(name, {"speed": f"{num(r['avg_tok_per_s']):.1f} tokens/s", "cache": r["kv"], "profile": r["profile"],
                            "started": when(r["started"])}),
                 "small" if r["kv"] == "f16" else "small hollow", k)
    return figure(
        "speed-over-time", "Generation speed of every run",
        "Averaged over the whole run. Hollow dots had a compressed cache (q4_0) instead of f16.",
        draw.numbers("tokens per second, the median run", by_setup(
            d, runs, lambda rs: f"{median([num(r['avg_tok_per_s']) for r in rs]):.0f}")) + plot.html())


def speed_and_tokens(d: Data) -> str:
    """reference_job as a map: tokens written against tokens per second over the whole run, so
    the time is a diagonal."""
    runs = finished_pointer_runs(d)
    if len(runs) < 3:
        return ""
    x0, x1, y0, y1 = 20000, 230000, 2.6, 15
    plot = Plot(Scale(x0, x1, log=True), Scale(y0, y1, log=True), [(v, f"{v // 1000}K") for v in (30000, 50000, 100000, 200000)],
                [(v, str(v)) for v in (3, 4, 6, 8, 12)], 400, "tokens per second, reading prompts included", "tokens written", cls="map",
                rules=False)
    for h in (1, 2, 4, 8, 16):
        plot.line([(x0, x0 / h / 3600), (x1, x1 / h / 3600)], draw.SURFACE2, cls="thin")
        top = y1 * h * 3600
        plot.text(*((top, y1, f"{h} h", "a") if top < x1 else (x1, x1 / h / 3600, f"{h} h", "r")))
    for r in runs:
        name, color, k = setup(r)
        speed = num(r["output_tokens"]) / num(r["hours"]) / 3600
        plot.dot(num(r["output_tokens"]), speed, color, tip(name, dict(facts(r), **{"tokens per second": f"{speed:.1f}"})), model=k)
    plot.text(x0, y1, "faster, fewer tokens", "in strong")
    r = runs[0]
    at, text = (num(r["output_tokens"]), num(r["output_tokens"]) / num(r["hours"]) / 3600), f"first run, {hours_text(num(r['hours']))}"
    plot.text(*at, text, "b strong")
    half, (x, y) = text_px(text) / 2, plot.at(*at)
    named = plot.name_dots(setups(runs), [(x, y + 4, -half, half), (0, 2, 0, text_px("faster, fewer tokens"))])
    return figure(
        "speed-and-tokens", "Speed and tokens for the JSON Pointer job",
        "Every finished run in the task loop, except broken ones. Runs on the same line took equally long. Both scales are logarithmic.",
        plot.html(), "" if named else model_key(d, old_setup=True))


def by_day(started: str, secs: float):
    """(day, from, to) in hours for each day a run touches."""
    at, end = datetime.fromisoformat(started), datetime.fromisoformat(started) + timedelta(seconds=secs)
    while at < end:
        midnight = datetime(at.year, at.month, at.day)
        stop = min(end, midnight + timedelta(days=1))
        yield f"{at:%Y-%m-%d}", (at - midnight).total_seconds() / 3600, (stop - midnight).total_seconds() / 3600
        at = stop


def calendar(d: Data) -> str:
    scale, days = Scale(0, 24), defaultdict(str)
    runs = [r for r in d.history if num(r["hours"], 0) * 3600 >= 120]
    for r in runs:
        secs = num(r["hours"]) * 3600
        name, color, k = setup(r)
        about = tip(name, {"job": d.round.problems.get(r["problem"], r["problem"]), "time": hours_text(secs / 3600), "status": r["status"],
                           "started": when(r["started"])})
        for day, start, stop in by_day(r["started"], secs):
            days[day] += bar(scale(start), scale(stop), color, about, cls="day", model=k)
    if not days:
        return ""
    items = []
    for day, bars in sorted(days.items()):
        t = datetime.fromisoformat(day)
        items.append((f"{t:%a} {t.day} {t:%b}", [bars]))
    return figure(
        "calendar", "When the Mac was running evals",
        f"{sum(num(r['hours']) for r in runs):.0f} hours of runs in total, by day and hour.",
        draw.numbers("hours of runs", by_setup(d, runs, lambda rs: f"{sum(num(r['hours']) for r in rs):.0f}"))
        + f'<div class="bars thin">{rows([("", items)], [("", scale, [(h, f"{h}:00") for h in range(0, 25, 3)], "")])}</div>')


POWER_SINCE = "2026-12-17"


def energy(d: Data) -> str:
    used = {m: [0.0, 0.0] for m in d.models}
    for r in d.history:
        if num(r["energy_wh"]) and num(r["hours"]):
            used[r["model"]][0] += num(r["energy_wh"])
            used[r["model"]][1] += num(r["hours"])
    watts = {m: wh / h for m, (wh, h) in used.items() if h}
    if not watts:
        return ""
    usual = sum(watts.values()) / len(watts)          # for a model without a measured run
    days: dict[str, dict[str, list[float]]] = defaultdict(lambda: defaultdict(lambda: [0.0, 0.0]))     # [measured, estimated] Wh

    def add(started: str, hours: float, wh: float, k: str, estimated: int) -> None:
        for day, start, stop in by_day(started, hours * 3600):
            days[day][k][estimated] += wh * (stop - start) / hours

    for r in d.history:
        hours = num(r["hours"], 0)
        if num(r["energy_wh"]):
            add(r["started"], hours, num(r["energy_wh"]), setup(r)[2], 0)
        else:
            add(r["started"], hours, hours * watts.get(r["model"], usual), setup(r)[2], 1)
    for b in d.t.benches:
        if b["model"] in d.models and b["started"]:
            hours = (num(b["wall_s"], 0) + num(b["load_s"], 0)) / 3600
            add(b["started"], hours, hours * watts.get(b["model"], usual), setup(b)[2], 1)
    days = {day: by for day, by in days.items() if sum(map(sum, by.values())) >= 5}        # not a day with one benchmark
    order = {OLD_SETUP: (OLD_NAME, DARK_BLUE), **{k: (m.name, m.color) for k, m in d.models.items()}}
    dates = sorted(days)
    first = datetime.fromisoformat(dates[0])
    n = (datetime.fromisoformat(dates[-1]) - first).days + 1
    top = max(sum(sum(v) for v in by.values()) for by in days.values()) / 1000
    top = math.ceil(top * 5) / 5
    plot = Plot(Scale(0, n), Scale(0, top), [(i + 0.5, f"{(first + timedelta(days=i)).day}") for i in range(n)],
                [(i / 5, f"{i / 5:.1f}") for i in range(round(top * 5) + 1)], 250, "kWh per day", "December")
    since = (datetime.fromisoformat(POWER_SINCE) - first).days
    if 0 < since < n:
        plot.upright(since, "measured from here")
    total = Counter()
    for day, by in days.items():
        i, at = (datetime.fromisoformat(day) - first).days, 0.0
        for k, (name, color) in order.items():
            measured, estimated = by[k] if k in by else (0, 0)
            kwh = (measured + estimated) / 1000
            if kwh:
                plot.bar(i + 0.06, i + 0.94, at, at + kwh, color, tip(f"{name}, {when(day, clock=False)}", {
                    "used": f"{kwh:.2f} kWh", "measured": f"{measured / 1000:.2f} kWh" if measured else ""}), k)
            at += kwh
            total[k] += kwh
    draws = ", ".join(f"{MODELS[m].name} {w:.0f} W" for m, w in watts.items())
    return figure("energy", "Energy use per day",
                  f"About {sum(total.values()):.0f} kWh in total. Before {when(POWER_SINCE, clock=False)} estimated from each model's average draw ({draws}).",
                  draw.numbers("kWh in all", [(f"{total[k]:.1f}", name, color, k) for k, (name, color) in order.items() if total[k]])
                  + plot.html())


# -- the page ---------------------------------------------------------------------------
SECTIONS = [   # (id, title, [(heading, [figure, …])])
    ("results", "Results", [
        ("", [which_model, scoreboard, time_and_tokens, speed_or_tokens, hidden_tests, vague_request, compression])]),
    ("work", "How the models work", [
        ("", [one_session_or_loop, where_time_goes, time_by_phase, hundred_tokens, before_first_change, plans, tools, thinking_out_loud]),
        ("Single runs", [context_use, test_runs, sessions])]),
    ("mac", "The Mac and the project", [
        ("Speed and memory", [memory, speed_by_context, settings, speed_over_time]),
        ("The project so far", [reference_job, speed_and_tokens, calendar, energy])]),
]
FIGURES = {fn.__name__.replace("_", "-"): fn for _, _, parts in SECTIONS for _, fns in parts for fn in fns}

PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>bonsai-mac: figures</title>
<style>{css}
:root {{ color-scheme: dark; }}
html {{ scroll-padding-top: 64px; }}
body {{ margin: 0; background: {crust}; color: {text}; font: 14px/1.5 {font}; }}
main {{ max-width: 860px; margin: 0 auto; padding: 0 16px 80px; }}
header {{ max-width: 860px; margin: 0 auto; padding: 40px 16px 12px; }}
h1 {{ font-size: 26px; line-height: 1.2; font-weight: 600; margin: 0 0 6px; }}
header p {{ color: {subtext}; margin: 0; }}
nav {{ position: sticky; top: 0; z-index: 5; background: {crust}; border-bottom: 1px solid {line}; }}
nav div {{ max-width: 860px; margin: 0 auto; padding: 0 16px; display: flex; gap: 22px; overflow-x: auto; }}
nav a {{ color: {subtext}; text-decoration: none; padding: 13px 0 11px; white-space: nowrap; border-bottom: 2px solid transparent; }}
nav a:hover, nav a.here {{ color: {text}; border-color: {text}; }}
h2 {{ font-size: 21px; font-weight: 600; margin: 40px 0 6px; }}
main h2 + ul + h3 {{ margin-top: 0; }}
h3.part {{ font-size: 16px; font-weight: 600; margin: 34px 0 14px; color: {subtext1}; }}
ul.toc {{ list-style: none; padding: 0; margin: 0 0 20px; display: flex; flex-wrap: wrap; gap: 4px 18px; }}
ul.toc a {{ color: {subtext}; text-decoration: none; }}
ul.toc span {{ color: {faint}; margin-right: 5px; }}
ul.toc a:hover {{ color: {text}; text-decoration: underline; }}
main .fig {{ scroll-margin-top: 64px; }}
@media (max-width: 600px) {{ nav div {{ gap: 16px; font-size: 13px; }} main {{ padding: 0 8px 60px; }} main h2, main h3.part, ul.toc {{ margin-left: 8px; margin-right: 8px; }} }}
</style></head><body>
<header><h1>{title}</h1>
<p>{lead}</p></header>
<nav><div>{menu}</div></nav>
<main>{body}</main>
<script>{js}
{{
  // The menu marks the section on the screen
  const links = new Map([...document.querySelectorAll("nav a")].map((a) => [a.hash.slice(1), a]));
  const mark = () => {{
    let here = "";
    for (const id of links.keys()) if (document.getElementById(id).getBoundingClientRect().top < innerHeight / 3) here = id;
    for (const [id, a] of links) a.classList.toggle("here", id === here);
  }};
  addEventListener("scroll", mark, {{passive: true}});
  mark();
}}
</script></body></html>
"""


def page(d: Data) -> tuple[str, int]:
    """The page with every figure these models have, and how many there are."""
    menu, body, count = "", "", 0
    for id_, title, parts in SECTIONS:
        drawn = [(heading, [(fn, html) for fn in fns for html in [fn(d)] if html]) for heading, fns in parts]
        drawn = [(heading, figs) for heading, figs in drawn if figs]
        if not drawn:
            continue
        menu += f'<a href="#{id_}">{title}</a>'
        names = [(html.split('id="', 1)[1].split('"', 1)[0], html.split("<h3>", 1)[1].split("</h3>", 1)[0])
                 for _, figs in drawn for _, html in figs]
        toc = "".join(f'<li><a href="#{n}"><span>{NUMBERS[n]}</span>{t}</a></li>' for n, t in names)
        body += f'<section id="{id_}"><h2>{title}</h2><ul class="toc">{toc}</ul>'
        for heading, figs in drawn:
            body += (f'<h3 class="part">{heading}</h3>' if heading else "") + "".join(html for _, html in figs)
            count += len(figs)
        body += "</section>"
    names = [m.name for m in d.models.values()]
    text = PAGE.format(
        css=draw.css("fonts"), js=draw.JS, font=draw.FONT, crust=draw.CRUST, faint=OVERLAY0, text=TEXT, subtext=SUBTEXT0, subtext1=draw.SUBTEXT1,
        line=SURFACE0, title=f"{join(names)} on a 16 GB Mac", menu=menu, body=body,
        lead=f"{count} figures from {len(d.history)} runs of {join([m.full for m in d.models.values()])}. Point at a mark, or tap it, for the numbers behind it.")
    return text, count


def pick_models(text: str) -> list[str]:
    models = [m.strip() for m in text.split(",") if m.strip()]
    unknown = [m for m in models if m not in MODELS]
    if unknown or not models:
        raise SystemExit(f"unknown model {', '.join(unknown) or '(none)'}: one or more of {', '.join(MODELS)}")
    return models


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--models", default=",".join(MODELS), help="which models, in this order (default: %(default)s)")
    ap.add_argument("--round", default=ROUND, choices=list(ROUNDS), help="which round of evals (default: %(default)s)")
    ap.add_argument("--out", type=Path, default=SITE, help="where the page goes (default: build/figures/site)")
    ap.add_argument("--no-extract", action="store_true", help="use build/figures/data as it is")
    a = ap.parse_args(argv)
    models = pick_models(a.models)
    if not a.no_extract:
        subprocess.run([sys.executable, str(HERE / "extract.py")], check=True)
    tables = Tables()
    text, count = page(Data(tables, models, a.round))
    if a.out.exists():
        shutil.rmtree(a.out)
    shutil.copytree(FONTS, a.out / "fonts")
    (a.out / "index.html").write_text(text)
    rest = Counter(r["model"] for r in tables.runs if r["model"] not in MODELS)
    if rest:
        print("not in MODELS, so not drawn: " + ", ".join(f"{m} ({n} run{'s' * (n > 1)})" for m, n in rest.items()))
    print(f"wrote {a.out}/index.html: {count} figures of {join([MODELS[m].name for m in models])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
