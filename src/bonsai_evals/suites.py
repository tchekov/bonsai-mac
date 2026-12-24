"""Suites: lists of eval runs to work through, unattended and resumable.

    evals/suites/<name>.txt          one run per line, written like the arguments of
                                     `bonsai eval run`, e.g.  waterbook -p fast
    evals/suites/legacy/<name>.txt   a retired suite, kept because runs and passes name it
    evals/passes/<name>/<id>.json    one pass through it: when, its status, how many lines

This module knows what a suite is: a Suite has an Entry for each line and is looked at in one
Pass, whose runs and benchmarks are matched to the lines. suiterun.py works through a pass,
listing.py shows it, suitereport.py writes its report, costs.py estimates its cloud runs.

Besides runs, a suite file holds:

- `profile <name> {json}`: a profile for this suite's runs, with the keys of "profiles" in
  config.json, so a suite that compares a custom window needs no setup.
- `price <model> {"input": 0.3, "output": 1.2, "cache_read": 0.01}`: a cloud model's price in US
  dollars per million tokens, for estimates until bonsai has asked the service for it.
- `bench -p <profile> --sizes 4000,32000`: measure that profile the way `bonsai bench` does.
  Minutes per profile instead of hours per run, and no agent in the loop.
- The comment lines at the top describe the suite; they are shown before it starts.

A *pass* is one time through the suite. It has an id, which its runs name as `suite_run`, so
passes can be compared. Within a pass a line is done once it has a finished run; a line written
twice asks for two. A failed run ends its line for that pass, and the next pass tries it again.
A suite whose lines follow the chosen model (`-p fast` without -m) has passes for each model.

Runs and passes name their suite, so a suite that has runs is never renamed or deleted: it moves
to suites/legacy/. An unfinished pass can still be finished there, but no new one starts.
"""
from __future__ import annotations

import argparse
import copy
import itertools
import json
import re
import shlex
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

from bonsai import bench, cloud, machine, runners, ui
from bonsai import config as cfg
from bonsai.cloud import Price
from bonsai.config import Settings
from bonsai.models import MODELS, PROFILES, Profile, make_profile
from .collection import DONE, LEGACY_DIR, EvalError, has_process, is_live, is_problem, load_problem, read_benches, read_runs

FIRST = "16g-probes"        # the one to start with: a few hours, to share
KILO_GONE = "it was for Kilo, which bonsai ran on up to 0.7: only its old runs count"


# --------------------------------------------------------------------------
# The files

def names(root: Path) -> list[str]:
    """The suites to run, the first choice first."""
    return sorted((p.stem for p in (root / "suites").glob("*.txt")), key=lambda n: (n != FIRST, n))


def retired_names(root: Path) -> list[str]:
    """Suites moved to suites/legacy/: their runs and passes keep a definition."""
    return sorted({p.stem for p in (root / "suites" / LEGACY_DIR).glob("*.txt")} - set(names(root)))


def exists(root: Path, name: str) -> bool:
    return name in names(root) or name in retired_names(root)


def kind(root: Path, name: str) -> str:
    """What a name on the command line is: "suite" or "problem"."""
    found = [k for k, known in (("suite", exists), ("problem", is_problem)) if known(root, name)]
    if len(found) > 1:
        raise EvalError(f"`{name}` is both a problem and a suite; rename one of them")
    if not found:
        raise EvalError(f"no problem or suite `{name}`; see `bonsai eval list`")
    return found[0]


def suite_file(root: Path, name: str) -> Path:
    """suites/<name>.txt, or suites/legacy/<name>.txt for a retired suite."""
    return root / "suites" / (LEGACY_DIR if name in retired_names(root) else "") / f"{name}.txt"


def about(path: Path) -> list[str]:
    """The comment block at the top of a suite file, without the '#'."""
    lines = []
    for line in path.read_text().splitlines():
        if not line.startswith("#"):
            break
        lines.append(line[1:].removeprefix(" "))
    while lines and not lines[-1].strip():
        lines.pop()
    return lines


def topic(path: Path, sentence: bool = False) -> str:
    """What the suite is about, for a list: its comment up to the first colon or, with `sentence`
    and for a question, the end of the sentence."""
    text = " ".join(itertools.takewhile(str.strip, about(path)))
    return re.split(r"(?<=\?)\s|[.]\s" if sentence else r"(?<=\?)\s|[:.]\s", text + " ", maxsplit=1)[0]


def results_dir(root: Path, kind: str, name: str) -> Path:
    """passes/<name> or benches/<name>; for a retired suite whose results were moved, the one in legacy/."""
    here, old = root / kind / name, root / kind / LEGACY_DIR / name
    return old if old.is_dir() and not any(here.glob("*.json")) else here


# --------------------------------------------------------------------------
# Passes

@dataclass
class Pass:
    """One time through a suite: a collection of runs, kept so passes can be compared."""
    id: str
    suite: str
    started: str = ""
    finished: str = ""
    status: str = "running"        # running, stopped (more to do), complete
    entries: int = 0
    model: str = ""                # the local model its lines without -m run on; "" if it has none
    path: Path | None = None       # its record; None until it starts


def read_passes(root: Path, name: str) -> list[Pass]:
    """A suite's passes, newest first."""
    found = []
    for path in results_dir(root, "passes", name).glob("*.json"):
        try:
            raw = json.loads(path.read_text())
            found.append(Pass(path=path, **{k: raw[k] for k in ("id", "suite", "started", "finished", "status",
                                                                "entries", "model") if k in raw}))
        except (OSError, ValueError, TypeError):
            continue
    return sorted(found, key=lambda p: p.id, reverse=True)


def write_pass(root: Path, p: Pass) -> None:
    p.path = p.path or results_dir(root, "passes", p.suite) / f"{p.id}.json"
    p.path.parent.mkdir(parents=True, exist_ok=True)
    p.path.write_text(json.dumps({
        "id": p.id, "suite": p.suite, "started": p.started, "finished": p.finished, "status": p.status,
        "entries": p.entries, **({"model": p.model} if p.model else {})}, indent=2) + "\n")


def new_pass(root: Path, name: str, model: str = "") -> Pass:
    """A pass that hasn't started. Its id: the time, the machine, and the model its lines follow, if
    any (`2026-12-17-0256-m1pro-16g-bonsai`)."""
    now = datetime.now()
    stem = f"{now:%Y-%m-%d-%H%M}-{machine.machine_tag()}" + (f"-{model}" if model else "")
    pid, n = stem, 2
    while (results_dir(root, "passes", name) / f"{pid}.json").exists():
        pid, n = f"{stem}-{n}", n + 1
    return Pass(pid, name, started=now.isoformat(timespec="seconds"), model=model)


def find_pass(root: Path, name: str, ref: str) -> Pass:
    """The pass that `ref` names: its id or a part of it that no other pass has."""
    passes = read_passes(root, name)
    matches = [p for p in passes if p.id == ref] or [p for p in passes if ref in p.id]
    if not matches:
        raise EvalError(f"suite {name} has no pass `{ref}`; see `bonsai eval list {name}`")
    if len(matches) > 1:
        raise EvalError(f"`{ref}` names {len(matches)} passes: {', '.join(p.id for p in matches[:5])}")
    return matches[0]


def latest_pass(root: Path, name: str, settings: Settings) -> Pass | None:
    """The newest pass, for a suite whose lines follow the chosen model the newest on that model."""
    model = settings.model if parse(root, name, settings).follows_model else ""
    return next((p for p in read_passes(root, name) if not model or p.model == model), None)


def live_pass(root: Path, name: str) -> str:
    """The id of the pass that has an eval run going on, or being checked, right now ("" if none)."""
    return next((info.get("suite_run", "") for rdir, info in read_runs(root, legacy=False)
                 if info.get("suite") == name and (info.get("status") == "running" or has_process(rdir, info))), "")


def pass_status(root: Path, p: Pass) -> str:
    """A pass's recorded status, but `stopped` for one marked running with no run going on
    (its process was killed)."""
    return "stopped" if p.status == "running" and live_pass(root, p.suite) != p.id else p.status


# --------------------------------------------------------------------------
# Lines

@dataclass
class Entry:
    """A line of a suite: one run of a problem, or one benchmark of a profile."""
    line: int
    text: str
    kind: str = "run"               # or "bench"
    problem: str = ""
    mode: str = "multi"
    model: str = ""                 # what -m names: a local model or a cloud model's id
    profile: str = ""
    effort: str = "high"
    max_minutes: float = 0
    no_compact: bool = False        # single mode: stop at a full context
    harness: str = ""               # "kilo" for lines that ran on it; else Pi
    sizes: list = field(default_factory=list)      # bench: prompt sizes in tokens
    max_tokens: int = 0             # bench: tokens generated per prompt
    error: str = ""                 # why this line can't run
    # What the pass has for this line, each (id, record):
    runs: list = field(default_factory=list)       # the finished run
    failed: list = field(default_factory=list)     # or the failed one
    attempts: list = field(default_factory=list)   # or interrupted and running ones
    live: bool = False                             # one of them is going on right now

    @property
    def cloud(self) -> bool:
        return bool(self.model) and self.model not in MODELS

    @property
    def key(self) -> str:
        """The line in its one canonical form. Its runs record it, and are matched by it."""
        who = (["-m", self.model] if self.model else []) + (["-p", self.profile] if self.profile else [])
        if self.kind == "bench":
            return " ".join(["bench", *who, "--sizes", ",".join(map(str, self.sizes)), "--max-tokens", str(self.max_tokens)])
        return " ".join([self.problem, "--mode", self.mode, *who,
                         *(["--effort", self.effort] if self.effort != "high" else []),
                         *(["--max-minutes", f"{self.max_minutes:g}"] if self.max_minutes else []),
                         *(["--no-compact"] if self.no_compact else []),
                         *(["--harness", self.harness] if self.harness else [])])

    @property
    def how(self) -> str:
        """How a run line runs: "multi", "single · no compaction · effort low"."""
        return f" {ui.DOT} ".join(filter(None, [
            self.mode, "no compaction" if self.no_compact else "",
            f"effort {self.effort}" if self.effort != "high" else "", self.harness]))


@dataclass
class Suite:
    """A suite file, looked at in one pass."""
    name: str
    root: Path
    path: Path
    settings: Settings              # the caller's, plus this suite's profiles and the pass's model
    pass_: Pass
    about: list                     # the comment lines at the top
    retired: bool = False           # in suites/legacy/: no new passes
    entries: list = field(default_factory=list)
    profiles: dict = field(default_factory=dict)   # defined in the suite file
    prices: dict = field(default_factory=dict)     # cloud model -> Price
    errors: list = field(default_factory=list)     # bad `profile` and `price` lines
    lines: int = 0                  # work on the first so many entries only; 0: all

    @property
    def shown(self) -> list:
        """The lines to work on in this invocation, done or not."""
        return self.entries[:self.lines or None]

    @property
    def todo(self) -> list:
        """Lines this pass still has to run."""
        return [e for e in self.shown if not e.runs and not e.failed and not e.error]

    @property
    def done(self) -> int:
        return sum(1 for e in self.entries if e.runs)

    @property
    def failed(self) -> int:
        return sum(1 for e in self.entries if e.failed)

    @property
    def follows_model(self) -> bool:
        """Does a line run on the chosen model: no -m, and no profile of the suite's own?"""
        return any(not e.error and not e.model and e.profile not in self.profiles for e in self.entries)

    def model(self, e: Entry) -> str:
        """The model a line runs on: the one -m names, else that of the profile the suite
        defines for it, else the pass's."""
        own = self.profiles.get(e.profile)
        return e.model or (own.model if own else self.settings.model)

    def profile(self, e: Entry) -> Profile:
        """The profile of a local line. Raises ConfigError if its model has none of that name."""
        return self.settings.profile(e.profile, self.model(e))

    def who(self, e: Entry) -> tuple[str, str]:
        """The model and profile of a line, for tables."""
        return self.model(e), "" if e.cloud else e.profile or "default"

    def price(self, e: Entry) -> Price | None:
        """What the service said last, else the suite's `price` line."""
        return cloud.last_price(self.settings, e.model) or self.prices.get(e.model)

    def models(self) -> str:
        """The models of the pass: of finished lines as their runs recorded it, else as the
        suite says. "qwen-35b", "bonsai, qwen-35b"."""
        found = [m for e in self.entries if not e.error
                 for m in [info.get("model") for _, info in e.runs + e.failed] or [self.model(e)]]
        return ", ".join(dict.fromkeys(filter(None, found)))

    def limit_minutes(self, e: Entry) -> float:
        try:
            spec = load_problem(self.root, e.problem)[1]
        except EvalError:
            spec = {}
        return float(e.max_minutes or spec.get("max_minutes") or cfg.EVAL_MAX_MINUTES)


# --------------------------------------------------------------------------
# Reading a suite

class _LineParser(argparse.ArgumentParser):
    def error(self, message):
        raise EvalError(message)


def _sizes(text: str) -> list[int]:
    return sorted({int(x) for x in text.split(",") if x.strip()})


def _parsers() -> tuple[argparse.ArgumentParser, argparse.ArgumentParser]:
    """For a run line and for a bench line."""
    run = _LineParser(prog="suite line", add_help=False)
    run.add_argument("problem")
    run.add_argument("--mode", choices=("multi", "single"), default="multi")
    run.add_argument("-p", "--profile", default="")
    run.add_argument("-m", "--model", default="")
    run.add_argument("--effort", default="high")
    run.add_argument("--max-minutes", type=float, default=0)
    run.add_argument("--harness", choices=("kilo",), default="")    # only for its old runs
    run.add_argument("--no-compact", action="store_true")
    speed = _LineParser(prog="suite bench line", add_help=False)
    speed.add_argument("-p", "--profile", required=True)
    speed.add_argument("-m", "--model", choices=list(MODELS), default="")
    speed.add_argument("--sizes", type=_sizes, default="4000,16000,32000")
    speed.add_argument("--max-tokens", type=int, default=128)
    return run, speed


def parse(root: Path, name: str, settings: Settings, p: Pass | None = None) -> Suite:
    """The suite with its lines matched to the runs of pass `p`, by default the latest one, on
    the chosen model if there is one."""
    path = suite_file(root, name)
    if not path.exists():
        have = ", ".join(names(root)) or "none"
        raise EvalError(f"no suite `{name}` in {ui.home_path(root / 'suites')} (have: {have})")
    if p is None:
        passes = read_passes(root, name)
        p = next(iter([p for p in passes if p.model in ("", settings.model)] or passes), Pass("", name))
    suite = Suite(name, root, path, copy.copy(settings), p, about(path), retired=name in retired_names(root))
    suite.settings.profiles = {key: dict(table) for key, table in settings.profiles.items()}
    if p.model in MODELS:
        suite.settings.model = p.model      # `-p fast` means what it meant when the pass started
    lines = [(n, raw.split("#", 1)[0].strip()) for n, raw in enumerate(path.read_text().splitlines(), 1)]
    definitions = [(n, text) for n, text in lines if text.startswith(("profile ", "price "))]
    for n, text in definitions:             # first, so a line may use one defined further down
        what, key, body = [*text.split(None, 2), ""][:3]
        try:
            if what == "price":
                suite.prices[key] = Price.parse(body)
            else:
                _define_profile(suite, key, body)
        except ValueError as exc:
            suite.errors.append(f"line {n}: " + (f"price for {key}: " if what == "price" else "") + str(exc))
    parsers = _parsers()
    for n, text in lines:
        if text and (n, text) not in definitions:
            e = Entry(n, text, kind="bench" if text.split()[0] == "bench" else "run")
            try:
                (_read_bench if e.kind == "bench" else _read_run)(suite, e, parsers)
            except (EvalError, ValueError) as exc:
                e.error = ("bench line: " if e.kind == "bench" else "") + str(exc)
            suite.entries.append(e)
    _match(suite)
    for e in suite.entries:
        if e.harness and not e.runs and not e.failed:
            e.error = e.error or KILO_GONE
    return suite


def _define_profile(suite: Suite, name: str, body: str) -> None:
    if any(name in table for table in PROFILES.values()):
        raise ValueError(f"`{name}` is a built-in profile; give the suite's variant its own name")
    if name in suite.profiles:
        raise ValueError(f"`{name}` is defined twice")
    # of the model whose file it loads ("file": "qwen-35b"; Bonsai without one)
    profile = make_profile(name, json.loads(body or "null"), use=f"defined in suite {suite.name}")
    suite.profiles[name] = suite.settings.profiles[profile.model][name] = profile


def _read_run(suite: Suite, e: Entry, parsers: tuple) -> None:
    for key, value in vars(parsers[0].parse_args(shlex.split(e.text))).items():
        setattr(e, key, value)
    load_problem(suite.root, e.problem)
    if e.no_compact and e.mode != "single":
        e.error = "--no-compact is for --mode single"
    elif e.profile and e.cloud:
        e.error = f"-m {e.model} is a cloud model; -p names a local model's profile"
    elif e.profile:
        e.error = _unknown_profile(suite, e)


def _read_bench(suite: Suite, e: Entry, parsers: tuple) -> None:
    e.problem, e.mode = "bench", ""
    for key, value in vars(parsers[1].parse_args(shlex.split(e.text)[1:])).items():
        setattr(e, key, value)
    e.error = _unknown_profile(suite, e)
    if e.error:
        return
    if not e.sizes or e.sizes[0] < 100 or e.max_tokens < 1:
        raise EvalError("--sizes needs token counts of 100 or more, --max-tokens at least 1")
    if e.sizes[0] > bench.usable(suite.profile(e), e.max_tokens):
        raise EvalError(f"no size fits in {e.profile}'s window")


def _unknown_profile(suite: Suite, e: Entry) -> str:
    """Why a line's profile can't be used ('' if it can)."""
    own = suite.profiles.get(e.profile)
    if own and e.model and own.model != e.model:
        return f"-m {e.model}: `{e.profile}` is a profile of {own.model}, defined in this suite"
    try:
        suite.profile(e)
        return ""
    except cfg.ConfigError as exc:
        if "the model goes in -m" in str(exc):
            return str(exc)             # -p qwen-35b-fast: -m qwen-35b -p fast
        return (f"unknown profile `{e.profile}`: {suite.model(e)} has none; define it in the suite with "
                f"`profile {e.profile} {{...}}`, or under \"profiles\" in {ui.home_path(Settings.path())}")


# How versions before 0.8 wrote a line into its run's record, and a problem's name until then.
# To be dropped in 0.9.
_OLD_LINE = re.compile(r"^ledger-import-vague | -p [\w.-]+:| -p \(default\)| --variant | --harness pi\b")


def require_migrated(root: Path, name: str) -> None:
    """Stop if the suite has runs recorded by an older version: they would match none of its
    lines, and be run again."""
    if any(info.get("suite") == name and _OLD_LINE.search(info.get("suite_entry", ""))
           for _, info in read_runs(root, False) + read_benches(root, False)):
        raise EvalError(f"{name} has results of an older bonsai, which it would run again; first bring them up to "
                        "date: `python3 tools/migrate_evals.py --apply`")


def _match(suite: Suite) -> None:
    """Give each line the pass's runs and benchmarks that ran it, the oldest first. Of a line
    written twice, the first takes the first finished run, and so on."""
    if not suite.pass_.id:
        return
    live = runners.live_projects()
    found = [(path, info) for path, info in read_runs(suite.root)[::-1] + read_benches(suite.root)
             if info.get("suite") == suite.name and info.get("suite_run") == suite.pass_.id]
    for field_name, statuses in (("runs", DONE), ("failed", ("failed",))):
        for e in suite.entries:
            hit = next((x for x in found if x[1].get("suite_entry") == e.key and x[1].get("status") in statuses), None)
            if hit and not e.runs:
                getattr(e, field_name).append((hit[0].stem if e.kind == "bench" else hit[0].name, hit[1]))
                found.remove(hit)
    for e in suite.entries:
        if not e.runs and not e.failed:
            mine = [(path, info) for path, info in found if info.get("suite_entry") == e.key]
            e.attempts = [(path.name, info) for path, info in mine]
            e.live = any(info.get("status") == "running" and is_live(path, live) for path, info in mine)
