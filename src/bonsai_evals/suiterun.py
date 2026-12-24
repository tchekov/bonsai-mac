"""`bonsai eval run <suite>`: work through a pass, one line after another, and through a queue of
several suites and problems.

A pass that was stopped (Ctrl-C, a crash) goes on where it was, with the run it was in
(interrupted.py); a benchmark starts over. Once a pass is complete, the same command starts the
next one.
"""
from __future__ import annotations

import json
import sys
import time
import traceback
from contextlib import nullcontext
from dataclasses import asdict
from datetime import datetime
from pathlib import Path

from bonsai import __version__, bench, cloud, harness, machine, runners, server, ui
from bonsai import config as cfg
from bonsai.config import Settings
from bonsai.models import MODELS
from bonsai.preflight import ensure_server
from bonsai.proc import allow_sleep, keep_awake
from . import costs, interrupted, listing, suitereport, suites, suiteview
from . import run as eval_run
from .collection import EvalError
from .suites import Entry, Pass, Suite

QUICK_FAIL_SECONDS = 120   # a run failing this fast points at the setup, not the problem


def run(root: Path, name: str, settings: Settings, assume_yes: bool = False, unsafe: bool = False,
        fresh: bool = False, pass_ref: str = "", verbose: bool = False, model_flag: str = "", lines: int = 0,
        live: bool = False, place: str = "") -> int:
    """Work through the latest unfinished pass, else a new one (`fresh`: a new one anyway;
    `pass_ref`: that pass). `model_flag`: the -m it was given (already in settings.model), to say
    when it changes nothing. `lines`: stop once the pass's first so many lines are done, and start
    no pass after a complete one: a loop over models with a growing number compares them line by line.
    `live`: show the live view (suiteview.py); `place`: "1 of 2" in a queue, for its title."""
    suites.require_migrated(root, name)
    follows = suites.parse(root, name, settings).follows_model
    if model_flag and not follows:
        ui.warn(f"-m {model_flag}: every line of {name} names its model, so it runs as written")
    if pass_ref:
        p = suites.find_pass(root, name, pass_ref)
    else:
        p = None if fresh else suites.latest_pass(root, name, settings)
        if p and p.status == "complete":
            if lines:
                ui.ok(f"pass {p.id} of {name} is complete")
                return 0
            p = None
        p = p or suites.new_pass(root, name, settings.model if follows else "")
    is_new = p.path is None
    suite = suites.parse(root, name, settings, p)
    if is_new and suite.retired:
        raise EvalError(f"suite {name} is retired, so no new pass starts"
                        + (f" ({suites.topic(suite.path, sentence=True)})" if suite.about else "")
                        + "; the current suites: `bonsai eval list`")
    busy = suites.live_pass(root, name)
    unfinished = suite.todo
    suite.lines = lines
    if unfinished and not suite.todo:
        ui.ok(f"nothing left to run in the first {lines} line{'s' if lines != 1 else ''} of {name}, pass {p.id}")
        return 0
    _look_up_models(suite)
    est = costs.estimates(root, suite)
    listing.show(suite, about=True, est=est)
    if busy:
        ui.fail(f"suite {name} is already going on (pass {busy}); `bonsai eval list {name}` shows it")
        return 1
    if not suite.todo:
        if suite.failed:
            ui.warn(f"{suite.failed} run{'s' if suite.failed != 1 else ''} failed; "
                    f"the wording or setup can be fixed, then `bonsai eval run {name}` tries them in a new pass")
        else:
            ui.ok("nothing left to run" + (" (fix the invalid lines first)" if any(e.error for e in suite.entries) else ""))
        if not is_new and p.status != "complete":
            _close(suite)
        return 0
    if any(e.kind == "run" for e in suite.todo):    # what every run would hit: say it once, before the first
        harness.require()
        if not harness.check_sandbox(root, settings, unsafe):
            return 1
    for line in plan_summary(suite, est):
        (ui.hint if line.startswith("  ") else ui.warn if line.startswith(("estimated cost", "no price", "no finished run"))
         else ui.info)(line.strip())
    if any(e.error for e in suite.entries):
        ui.warn("invalid lines are skipped (see above)")
    if any(not e.cloud for e in suite.todo) and runners.local_runs():
        other = runners.local_runs()[0]
        ui.fail(f"another run uses the local model: {ui.home_path(other['project'])} "
                f"({other.get('profile') or 'local'}, pid {other['pid']}), perhaps an earlier start of this suite")
        ui.hint("two at once load their models in turn and cut each other's sessions off")
        ui.hint(f"wait for it to end, or stop it (Ctrl-C in its terminal, or `kill {other['pid']}`)")
        return 1
    if follows:
        ui.info(f"this pass is for {MODELS[suite.settings.model].name}; -m starts one for another model")
    paid = any(e.cloud for e in suite.todo)
    question = f"Start suite {name}" + (" in a new pass" if is_new else "") + \
               ("? Its cloud runs cost money." if paid else "?")
    if not _confirm(question, paid, assume_yes, f"suite {name} has"):
        return 0 if sys.stdin.isatty() else 1
    return _work(suite, unsafe, verbose, suiteview.SuiteView(suite, place) if live else None)


def _confirm(question: str, paid: bool, assume_yes: bool, who: str) -> bool:
    """Ask before a start. Without a terminal only cloud runs need the yes that -y gives."""
    if assume_yes:
        return True
    if sys.stdin.isatty():
        return ui.confirm(question, default=not paid)
    if paid:
        ui.fail(f"{who} cloud runs that cost money; start it with -y to confirm")
    return not paid


def _look_up_models(suite: Suite) -> None:
    """What every cloud run needs: the key, a model that the service has, its price."""
    try:
        for model in sorted({e.model for e in suite.todo if e.cloud}):
            cloud.require_key(suite.settings)
            cloud.look_up(suite.settings, model)
    except cloud.CloudError as exc:
        raise EvalError(f"{exc}" + (f" ({exc.hint})" if exc.hint else "")) from None


def plan_summary(suite: Suite, est: dict) -> list[str]:
    """What starting the suite will do, in a few lines (shown before it starts)."""
    benches = [e for e in suite.todo if e.kind == "bench"]
    runs = [e for e in suite.todo if e.kind == "run"]
    paid = [e for e in runs if e.cloud]
    local = len(runs) - len(paid)
    lines = []
    if benches:
        hours = sum(listing.bench_minutes(suite, e) for e in benches) / 60
        lines.append(f"{len(benches)} benchmark{'s' if len(benches) != 1 else ''} (about {hours:.1f} h; "
                     "one cold prompt per size, no agent)")
    if runs:
        lines.append(f"{len(runs)} run{'s' if len(runs) != 1 else ''} to go, one after another"
                     + (f" ({local} on this Mac, {len(paid)} on cloud models)" if local and paid else ""))
        each = " or ".join(f"{m / 60:.3g} h" if m >= 60 else f"{m:g} min"
                           for m in sorted({suite.limit_minutes(e) for e in runs}))
        lines.append(f"each run stops when the agent is done, or at its time limit ({each})")
    if local or benches:
        lines.append("local runs use the model server; close big apps (profiles wire 10-13 GB)")
    if paid:
        lines.append("cloud runs send prompts, code and command output to the provider, and cost money")
        lines += costs.cost_lines(suite, est)
    return lines + ["Ctrl-C stops; the same command continues where it stopped"]


def _close(suite: Suite, stopped: bool = False) -> Pass:
    """Write the pass's record at the end of an invocation: complete if nothing is left to do, and
    no line has a mistake that can be fixed."""
    p = suite.pass_
    now = suites.parse(suite.root, suite.name, suite.settings, p)
    left = stopped or now.todo or any(e.error not in ("", suites.KILO_GONE) for e in now.entries)
    p.status, p.finished = "stopped" if left else "complete", datetime.now().isoformat(timespec="seconds")
    p.entries = len(suite.entries)
    suites.write_pass(suite.root, p)
    suitereport.update(suite.root, {"suite": suite.name, "suite_run": p.id})
    return p


def _work(suite: Suite, unsafe: bool, verbose: bool, view: suiteview.SuiteView | None = None) -> int:
    """Run the pass's open lines."""
    root, name, p, todo = suite.root, suite.name, suite.pass_, suite.todo
    p.status, p.finished, p.entries = "running", "", len(suite.entries)
    suites.write_pass(root, p)
    caffeinate = keep_awake()
    failed = quick_fails = 0
    listed = False              # the view has left the list of lines in the terminal
    try:
        with view if view is not None else nullcontext():
            try:
                for i, e in enumerate(todo, 1):
                    started = time.monotonic()
                    if view:
                        view.line(e)
                    else:
                        ui.say("")
                        ui.say(ui.rule(f"{ui.style(f'suite {name}', 'leaf', 'bold')}  {i}/{len(todo)}  {e.key}"))
                    rc = _run_line(suite, e, unsafe, verbose, view)
                    rc = 0 if rc == 2 else rc       # stopped early or out of time: a result like any other
                    if rc == 130:
                        raise KeyboardInterrupt
                    quick_fails = quick_fails + 1 if rc and time.monotonic() - started < QUICK_FAIL_SECONDS else 0
                    failed += bool(rc)
                    if quick_fails >= 2:
                        break
            finally:
                if view:
                    view.line(None)
                    listed = True
        if quick_fails >= 2:
            _close(suite, stopped=True)
            ui.fail(f"two runs in a row failed within {QUICK_FAIL_SECONDS // 60} minutes; suite {name} stopped")
            ui.hint("fix what failed above, then run the same command to continue")
            return 1
    except KeyboardInterrupt:
        _close(suite, stopped=True)
        ui.warn(f"suite {name} stopped; `bonsai eval run {name}` continues it")
        return 130
    finally:
        allow_sleep(caffeinate)
    _close(suite)
    ui.say("")
    if not listed:
        listing.show(suites.parse(root, name, suite.settings, p))
    folder = ui.home_path(suites.results_dir(root, "passes", name) / p.id)
    if listed:
        ui.hint(f"every step: `bonsai watch -v --dir {folder}`")
    if p.status == "complete":
        ui.hint(f"report: {folder}/report.md")
        ui.hint(f"start a new pass: `bonsai eval run {name}`")
    ui.hint("share the results, as a pull request: `bonsai eval share`")
    return 1 if failed else 0


def _run_line(suite: Suite, e: Entry, unsafe: bool, verbose: bool, view: suiteview.SuiteView | None = None) -> int:
    try:
        if e.kind == "bench":
            return run_bench(suite, e)
        return eval_run.run(suite.root, e.problem, suite.settings.on(suite.model(e)) if not e.cloud else suite.settings,
                            mode=e.mode, profile_name=e.profile, resume=interrupted.latest(suite.root, e.attempts),
                            variant=e.effort, model=e.model if e.cloud else "", max_minutes=e.max_minutes,
                            suite=suite.name, suite_entry=e.key, suite_run=suite.pass_.id, unsafe=unsafe,
                            verbose=verbose, no_compact=e.no_compact, view=view.half if view else None)
    except (EvalError, cfg.ConfigError) as exc:
        ui.fail(str(exc))
        return 1
    except SystemExit:             # e.g. a model the service no longer has: skip that line
        return 1
    except Exception:              # a bug in bonsai costs this line, not the night
        if ui.Screen.active is not None:        # what goes to the terminal directly would break its view
            ui.fail("a bug in bonsai:")
            for line in traceback.format_exc().splitlines():
                ui.hint(line)
        else:
            traceback.print_exc()
        return 1


def run_bench(suite: Suite, e: Entry) -> int:
    """One `bench` line: measure the profile, write benches/<suite>/<date>-<model>-<profile>.json."""
    profile = suite.profile(e)
    ensure_server(suite.settings, profile, load=False)   # serves a profile defined in the suite too
    idle = machine.memory()
    started = datetime.now()
    t0 = time.monotonic()
    out = suites.results_dir(suite.root, "benches", suite.name)
    out.mkdir(parents=True, exist_ok=True)
    runners.register(out, local=True, profile=profile.tag, kind="bench",       # no other run may load its model now
                     **{"pass": str(suites.results_dir(suite.root, "passes", suite.name) / suite.pass_.id)})
    try:
        results = bench.bench_profile(suite.settings, profile, e.sizes, e.max_tokens)
        server.unload_all(suite.settings)
    finally:
        runners.unregister()
    tag = machine.machine_tag()
    stem = f"{started:%Y-%m-%d-%H%M}-{tag}-{profile.slug}"
    path, n = out / f"{stem}.json", 2
    while path.exists():
        path, n = out / f"{stem}-{n}.json", n + 1
    ok = bool(results) and not all(r.error for r in results)
    chip, mem = machine.machine_summary()
    info = {
        "kind": "bench", "suite": suite.name, "suite_run": suite.pass_.id,
        "suite_entry": e.key, "status": "complete" if ok else "failed",
        "model": profile.model, "model_name": profile.model_name, "quant": profile.quant,
        "profile": profile.name,
        "context": profile.context, "kv": profile.kv, "ubatch": profile.ubatch,
        "sizes": e.sizes, "max_tokens": e.max_tokens, "prompt_text": bench.PROMPT_TEXT,
        "started": started.isoformat(timespec="seconds"), "seconds": round(time.monotonic() - t0),
        "bonsai": __version__, "machine": f"{chip} · {mem:.0f} GB" if mem else str(chip),
        "machine_tag": tag, "macos": machine.macos_version() or None,
        "llama_server": eval_run.llama_version(suite.settings, profile) or None,
        "weights": profile.file, "cpu_moe": profile.cpu_moe or None, "server_args": profile.server_args or None,
        "server_flags": server.server_flags(profile),
        "idle_wired_gb": round(idle.wired / 2**30, 2) if idle else None,
        "idle_swap_gb": round(idle.swap_used / 2**30, 2) if idle else None,
        "results": [asdict(r) for r in results],
    }
    path.write_text(json.dumps(info, indent=2) + "\n")
    drafts = any(r.draft_tokens for r in results)
    rows = [[ui.tokens(r.prompt_tokens or r.target_tokens), f"{r.prefill_tps:.0f}", f"{r.decode_tps:.1f}",
             *([bench.accepted(r)] if drafts else []),
             f"{r.peak_wired_gb:.1f} GB", f"{r.peak_server_footprint_gb:.1f} GB", f"{r.peak_swap_gb:.1f} GB",
             ui.error_text(ui.shorten(r.error, 40)) if r.error else r.level and f"memory {r.level}"] for r in results]
    if rows and ui.Screen.active is None:
        ui.table(["prompt", "prefill t/s", "decode t/s", *(["drafts kept"] if drafts else []),
                  "wired", "server", "swap", ""], rows, align="rrr" + ("r" if drafts else "") + "rrrl", indent=4)
    suitereport.update(suite.root, info)
    ui.hint(f"saved {ui.home_path(path)}")
    return 0 if ok else 1


# --------------------------------------------------------------------------
# Several, one after another

def queue(root: Path, kinds: dict[str, str], settings: Settings, start, assume_yes: bool = False,
          fresh: bool = False) -> int:
    """Run what `kinds` names ({name: "suite" or "problem"}) with `start(name)`. Ctrl-C (130) stops
    the rest; a failed one doesn't, so a night's queue keeps going. A suite whose pass is complete
    is skipped unless `fresh`, so the same command run again carries on where the queue stopped."""
    paid = [n for n, kind in kinds.items() if kind == "suite" and
            any(e.cloud for e in suites.parse(root, n, settings).entries)]
    # Ask once, before the first: a question between two suites would stop the queue overnight.
    question = f"Run {', then '.join(f'{kind} {n}' for n, kind in kinds.items())}?" \
        + (f" The cloud runs of {', '.join(paid)} cost money." if paid else "")
    if not _confirm(question, bool(paid), assume_yes, f"{', '.join(paid)}:"):
        return 0 if sys.stdin.isatty() else 1
    results: dict[str, int] = {}
    # One caffeinate for the whole queue: each suite releases its own when it ends, and a Mac
    # idle for hours sleeps in the seconds before the next one takes it. Then the next suite
    # ran only in the Mac's short maintenance wakes (16g-prismml after 16g-qwen-35b, 2026-12-15).
    caffeinate = keep_awake()
    try:
        for i, (name, kind) in enumerate(kinds.items(), 1):
            ui.say("")
            ui.say(ui.rule(f"{ui.style(f'{i}/{len(kinds)}', 'leaf', 'bold')}  {kind} {name}"))
            p = suites.latest_pass(root, name, settings) if kind == "suite" and not fresh else None
            if p and p.status == "complete":
                ui.ok(f"pass {p.id} is complete, so {name} is skipped; --new starts another")
                results[name] = 0
                continue
            try:
                results[name] = start(name)
            except (EvalError, cfg.ConfigError) as exc:     # e.g. no key for a cloud suite: the next one can run
                ui.fail(str(exc))
                results[name] = 1
            if results[name] == 130:
                break
    finally:
        allow_sleep(caffeinate)
    ui.say("")
    for name, kind in kinds.items():
        rc = results.get(name)
        if rc is None:
            ui.hint(f"not started: {kind} {name}")
        else:
            (ui.ok if rc == 0 else ui.warn)(f"{kind} {name}: " + (
                {0: "done", 2: "ended early, with a result", 130: "stopped (Ctrl-C)"}.get(rc, f"exit {rc}, see above")))
    return max(results.values())
