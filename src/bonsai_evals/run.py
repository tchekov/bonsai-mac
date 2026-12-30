"""`bonsai eval run`: clone the problem, let the agent work, then collect everything.

In multi mode the run is the `bonsai task` loop (task.run_task); in single mode one
long agent session (session.run_session). Afterwards finalize() commits what's left,
exports the patch, logs and plan without machine-specific paths, and writes the report.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import time
from contextlib import nullcontext
from dataclasses import asdict
from datetime import datetime
from pathlib import Path
from typing import Callable

from bonsai import __version__, cloud, machine, runners, server, ui
from bonsai import config as cfg
from bonsai import harness
from bonsai.config import Settings
from bonsai.models import SPLASH_RELEASE
from bonsai.plan import Plan
from bonsai.preflight import ensure_target, memory_notes, require_cloud, resolve_target
from bonsai.proc import allow_sleep, keep_awake
from bonsai.session import report as report_session, run_session, status_interval, tool_limit
from bonsai.summary import session_summary
from bonsai.rules import ContextGuard, MemoryGuard
from bonsai.task import TaskOptions, run_task
from . import interrupted, names, suitereport
from .collection import (BUILD_NOISE, BUILD_NOISE_FILES, EvalError, _write_info, git, load_problem,
                         checks_fingerprint, keep_from_git, problems_version)
from .report import finalize
from .snapshots import Snapshots


MODEL_SLUG_MAX = 28   # run ids stay readable: <date>-<time>-<machine>-<problem>-<mode>-pi-<model>[-<profile>]


def run(root: Path, problem: str, settings: Settings, mode: str = "multi", profile_name: str = "",
        variant: str = "high", dry_run: bool = False, model: str = "", max_minutes: float = 0,
        resume: Path | None = None,
        suite: str = "", suite_entry: str = "", suite_run: str = "", unsafe: bool = False,
        verbose: bool = False, no_compact: bool = False, view: Callable | None = None) -> int:
    """One run of `problem`. `unsafe`: without the harness sandbox and the check sandbox.
    `no_compact` (single mode): end the session at a full context instead of compacting, so a
    run stops for its window and the time limit can be generous. `resume`: the folder of an
    interrupted run of this suite line to go on with (interrupted.py). `view`: makes the live view of the
    agent's work (suiteview.py); None: every step is printed."""
    pdir, spec = load_problem(root, problem)
    if mode not in ("single", "multi"):
        raise EvalError("--mode must be single or multi")
    if no_compact and mode != "single":
        raise EvalError("--no-compact is for --mode single: task sessions never compact")
    harness.require()
    target = resolve_target(settings, profile_name, model,
                            default_profile=spec.get("profile") or settings.default_task_profile())
    prompt = (pdir / spec.get("prompt", "PROMPT.md")).read_text()
    setup = interrupted.setup(prompt, spec, target)
    if resume and interrupted.changed(resume, setup):
        ui.warn(f"{resume.name} was interrupted, but its {' and '.join(interrupted.changed(resume, setup))} "
                "changed since: starting over")
        interrupted.give_up(resume)
        resume = None
    # A local run: model and profile ("qwen-35b-fast", "bonsai-fast"); else the cloud model's id.
    slug = target.profile.slug if target.profile else cloud.slug(target.name)
    slug = slug[:MODEL_SLUG_MAX].rstrip("-.")
    tag = machine.machine_tag()
    run_id = f"{datetime.now():%Y-%m-%d-%H%M}-{tag}-{problem}-{mode}-{harness.NAME}-{slug}"
    rdir = root / "runs" / run_id
    n = 2
    while rdir.exists():  # two runs of the same setup within a minute (e.g. one failed right away)
        rdir = root / "runs" / f"{run_id}-{n}"
        n += 1
    if resume:
        rdir = resume
    run_id = rdir.name
    repo = rdir / "repo"

    ports = tuple(spec.get("local_ports") or ())
    limit = float(max_minutes or spec.get("max_minutes") or cfg.EVAL_MAX_MINUTES)
    if ui.Screen.active is None:        # else the suite's view shows what matters of it
        ui.title(f"eval {problem}")
        ui.kv([("run", run_id), ("mode", mode), ("agent", harness.NAME), *target.banner_rows(),
               ("time limit", ui.time_limit(limit) + " for the whole run (--max-minutes)"),
               ("source", f"{spec['repo']} @ {spec['commit']}"),
               *([("local ports", f"{names.port_list(ports)}, open for the agent's own server")] if ports else []),
               ("checks", ", ".join(c["name"] for c in spec.get("checks", [])) or "none")])
    used = interrupted.time_used(rdir) if resume else 0.0
    if resume:
        ui.info(f"interrupted earlier: it goes on after {ui.duration(used)} of work")
    if dry_run:
        ui.hint("dry run: nothing cloned or started")
        return 0
    require_cloud(settings, target)
    if not harness.check_sandbox(root, settings, unsafe):
        return 1
    if not runners.local_model_free(target, exclusive=True):
        return 1

    memory_notes(target.profile)
    rdir.mkdir(parents=True, exist_ok=bool(resume))
    keep_from_git(rdir)
    try:
        baseline = "" if resume else clone_problem(spec, pdir, repo)
    except EvalError as exc:
        ui.fail(str(exc))
        return 1

    (rdir / "prompt.md").write_text(prompt)
    info = {
        "id": run_id, "problem": problem, "mode": mode, "harness": harness.NAME,
        # model: short ("bonsai", "qwen-35b"; a cloud model's id), model_name in full,
        # quant the file's quantization ("PTQ1_0"), profile without the model ("fast")
        "model": target.model, "model_name": target.profile.model_name if target.profile else None,
        "quant": target.profile.quant if target.profile else None,
        "profile": target.profile.name if target.profile else None, "local": target.profile is not None,
        "context": target.context or None, "kv": target.profile.kv if target.profile else None,
        "ubatch": target.profile.ubatch if target.profile else None,
        "variant": variant, "max_minutes": limit,
        "repo": spec["repo"], "commit": spec["commit"], "baseline": baseline,
        "started": datetime.now().isoformat(timespec="seconds"), "status": "running",
        "pid": os.getpid(), "bonsai": __version__,
        harness.NAME: harness.version(),
        "machine": _machine(), "machine_tag": tag, "macos": machine.macos_version() or None,
        "llama_server": llama_version(settings, target.profile) if target.profile else None,
    }
    if target.profile:
        info.update(weights=target.profile.file, server_args=target.profile.server_args or None)
    if target.profile and target.profile.cpu_moe:
        info["cpu_moe"] = target.profile.cpu_moe
    if target.cloud:
        info["service"] = cloud.host(settings)
        info["price"] = asdict(target.cloud.price) if target.cloud.price else None
    if no_compact:
        info["no_compact"] = True
    if settings.sandbox != cfg.EVAL_SANDBOX:
        info["sandbox"] = settings.sandbox
    if problems_version(root):
        info["problems"] = problems_version(root)
    info["checks_id"] = checks_fingerprint(root, problem)
    if suite:
        info.update(suite=suite, suite_entry=suite_entry)
        if suite_run:
            info["suite_run"] = suite_run
        info[interrupted.KEY] = setup
    if resume:
        info = interrupted.reopen(rdir, info, used)
    _write_info(rdir, info)

    start = time.monotonic() - used     # the time limit and the run's time count from here
    copies = Snapshots(rdir, started=start) if spec.get("working") else nullcontext()
    status = "complete"
    log_mark = server_log_mark() if target.profile is not None else None
    try:
        if mode == "multi":
            opts = TaskOptions(directory=repo, goal=interrupted.goal(repo, prompt), variant=variant,
                               resumed=bool(resume), time_used=used,
                               profile=target.profile.name if target.profile else "",
                               model="" if target.profile else target.name, commit=True, max_iter=int(spec.get("max_iter", 30)),
                               max_minutes=limit, verbose=verbose, view=view,
                               unsafe_no_sandbox=unsafe, quiet_preflight=True, local_ports=ports,
                               label=run_id)   # every working copy is called repo/
            with copies:
                rc = run_task(opts, settings)
            status = {0: "complete", 2: "stopped", 130: "interrupted"}.get(rc, "failed")
            if rc == 2 and time.monotonic() - start >= limit * 60:
                status = "timeout"
            if opts.stop_reason and status != "complete":
                info["stop_reason"] = opts.stop_reason
        else:
            runners.register(repo, local=target.profile is not None,
                             profile=target.profile.tag if target.profile else "", kind="single",
                             minutes=limit, used=used)
            ensure_target(settings, target)
            log = rdir / "logs" / "iter-01.jsonl"
            if resume:
                prompt = interrupted.message(repo, prompt, log)
            launch = harness.single_session(repo, settings, target, variant=variant, title=f"eval {run_id}",
                                      prompt=prompt, unsafe=unsafe, compact=not no_compact,
                                      local_ports=ports)
            cguard = ContextGuard(harness.context_limit(target.window), resume=False) if no_compact else None
            caffeinate = keep_awake()
            mguard = MemoryGuard(resume=False) if target.profile is not None else None
            shown = view(Plan(repo), started=start, minutes=limit, ends_at=0, tool_limit=tool_limit(settings),
                         single=problem) if view else nullcontext()
            try:
                with copies, shown as v:
                    if v:
                        v.begin_single()
                    result = run_session(launch, log, context_limit=target.context,
                                         label="single session", deadline=start + limit * 60,
                                         status_every=status_interval(settings), verbose=verbose,
                                         memory_log=log.with_name("memory-01.jsonl"),
                                         memory_guard=mguard, should_end=cguard,
                                         tool_limit=tool_limit(settings), view=v)
            finally:
                allow_sleep(caffeinate)
            status = ("timeout" if result.timed_out else "interrupted" if result.interrupted
                      else "failed" if result.failed else "complete")
            if cguard and cguard.fired:     # --no-compact: the window, not the clock, ended it
                status, info["stop_reason"] = "stopped", result.ended_early.split(";")[0]
            if result.hung_tool:            # one session: the call was stopped, and the run with it
                status, info["stop_reason"] = "stopped", result.ended_early
            if mguard and mguard.fired:     # one session: nothing to resume, so the run ends there
                status, info["stop_reason"] = "stopped", result.ended_early.split(";")[0]
                server.stop(settings)       # give the memory back before the next run loads a model
            took = session_summary(result.seconds, result.stats.compactions, ended=datetime.now())
            report_session(("" if result.failed else "  ") + f"session ended  {took}", result, target.context, log, verbose)
            _append_iteration(rdir, 1, result, target, full=bool(cguard and cguard.fired))
    except KeyboardInterrupt:
        status = "interrupted"
    finally:
        target.close()
        runners.unregister()
    if status == "interrupted":
        info.pop("pid", None)
    else:       # its checks run now, so it keeps the pid (report() drops it)
        info.pop(interrupted.KEY, None)
    info.update(status=status, finished=datetime.now().isoformat(timespec="seconds"),
                seconds=round(time.monotonic() - start))
    if not (rdir / "run.json").exists():
        ui.fail(f"the run folder {ui.home_path(rdir)} is gone (moved or deleted during the run)")
        ui.hint("if you moved the evals folder, run `bonsai eval check <run>` from its new location")
        return 1
    _write_info(rdir, info)
    if log_mark is not None:
        save_server_log(rdir / "logs" / "server.log", log_mark)
    try:
        finalize(rdir, root, unsafe)
    except (OSError, EvalError) as exc:
        ui.fail(f"collecting the results failed: {exc}")
        ui.hint(f"try again: `bonsai eval check {rdir.name}`")
        return 1
    suitereport.update(root, info)
    if status in ("complete", "timeout", "stopped") and not suite:
        ui.hint(f"share the result, as a pull request: `bonsai eval share {rdir.name}`")
    return {"complete": 0, "interrupted": 130, "failed": 1}.get(status, 2)      # 2: cut short, with a result


# A problem whose `repo` is a plain folder in the problem (no .git) is committed with these
# fixed names and dates, so the same files always give the same commit and `commit` pins it.
SOURCE_COMMIT_ENV = {"GIT_AUTHOR_NAME": "bonsai-eval", "GIT_AUTHOR_EMAIL": "bonsai-eval@localhost",
                     "GIT_COMMITTER_NAME": "bonsai-eval", "GIT_COMMITTER_EMAIL": "bonsai-eval@localhost",
                     "GIT_AUTHOR_DATE": "2026-01-01T00:00:00+0000",
                     "GIT_COMMITTER_DATE": "2026-01-01T00:00:00+0000"}


def source_commit(source: Path, dest: Path) -> str:
    """Copy a plain source folder to `dest` and commit it as one deterministic commit
    (no global git config, hooks or signing). Returns the full sha."""
    shutil.copytree(source, dest, ignore=shutil.ignore_patterns(*BUILD_NOISE_FILES))
    env = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1", **SOURCE_COMMIT_ENV)
    for args in (["init", "-q"], ["-c", "core.excludesFile=/dev/null", "add", "-A"],     # not your own ignore file
                 ["-c", "commit.gpgsign=false", "-c", "core.hooksPath=/dev/null", "commit", "-q",
                  "--no-verify", "-m", "problem source"]):
        res = subprocess.run(["git", "-C", str(dest), *args], capture_output=True, text=True, env=env)
        if res.returncode != 0:
            raise EvalError(f"git {args[-1] if args[0] != '-c' else 'commit'} in the problem source: "
                            f"{res.stderr.strip()}")
    return git(dest, "rev-parse", "HEAD").strip()


def clone_problem(spec: dict, pdir: Path, dest: Path) -> str:
    """Clone the problem's repo at its pinned commit into `dest`. Returns the full sha.
    `repo` is a git URL, a repository relative to the problem, or a plain folder there
    (committed by source_commit: no network, and `commit` still pins its content)."""
    with ui.Spinner(f"cloning {spec['repo']} @ {spec['commit']}") as sp:
        source = spec["repo"]
        if not re.match(r"^[a-z]+://|^git@", source):
            source = str((pdir / source).resolve())
        if Path(source).is_dir() and not (Path(source) / ".git").exists():
            sha = source_commit(Path(source), dest)
            if not sha.startswith(spec["commit"]):
                sp.failed(f"{spec['repo']} is commit {sha[:7]}, problem.json pins {spec['commit']}")
                raise EvalError(f"the files in {spec['repo']} changed: if that is intended, set "
                                f"\"commit\": \"{sha[:7]}\" in problem.json")
        else:
            res = subprocess.run(["git", "clone", "-q", source, str(dest)], capture_output=True, text=True)
            if res.returncode != 0:
                sp.failed(f"clone failed: {res.stderr.strip()}")
                raise EvalError(f"could not clone {spec['repo']}")
        git(dest, "checkout", "-q", "-B", "eval", spec["commit"])
        git(dest, "remote", "remove", "origin", check=False)
        git(dest, "config", "user.name", "bonsai-eval")
        git(dest, "config", "user.email", "bonsai-eval@localhost")
        # Not your own ignore file: the same run has the same changed files on every Mac
        git(dest, "config", "core.excludesFile", "/dev/null")
        exclude = dest / ".git" / "info" / "exclude"
        exclude.parent.mkdir(parents=True, exist_ok=True)
        with open(exclude, "a") as fh:
            fh.write("\n# bonsai eval: build noise\n" + "\n".join(BUILD_NOISE) + "\n")
        sha = git(dest, "rev-parse", "HEAD").strip()
        sp.update(text=f"baseline {sha[:7]}")
    return sha


# What the model server logged during a run, for later analysis: llama-server's own lines
# (per request: how much of the prompt it reused, prefill and decode timings; cache and
# checkpoint warnings) and llama-swap's warnings. Not its per-request access lines, and
# not the decode progress lines, which make up most of the log.
# Splash's have a clock time: the one that ends each request, and errors.
SERVER_LINE = re.compile(r"^\d+\.\d\d\.\d{3}\.\d{3} [IWE] |^\d\d:\d\d:\d\d (Ready|Done|Cancelled|Retry|Error|Warning) · ")
SERVER_NOISE = re.compile(r"graphs reused|graph reallocs|n_gen =|accepted +\d+/ *\d+ draft tokens")
SWAP_LINE = re.compile(r"^\[(WARN|ERROR)\]|Health check|exited|^=== bonsai")


def server_log_mark() -> tuple[int, int]:
    """Where the server log ends now: (inode, size), to copy what a run adds to it."""
    try:
        st = server.log_file().stat()
        return st.st_ino, st.st_size
    except OSError:
        return 0, 0


def save_server_log(dest: Path, mark: tuple[int, int]) -> None:
    """Write the server log's lines since `mark`, filtered, to `dest` (home folder as ~)."""
    path = server.log_file()
    try:
        st = path.stat()
        text = ""
        if st.st_size < mark[1]:     # trimmed during the run (server.trim_log): the rest is in .1
            old = path.with_name(path.name + ".1")
            with open(old, "rb") as fh:
                fh.seek(mark[1] if old.stat().st_size >= mark[1] else 0)
                text = fh.read().decode("utf-8", "replace")
            mark = (st.st_ino, 0)
        with open(path, "rb") as fh:
            fh.seek(mark[1])
            text += fh.read().decode("utf-8", "replace")
    except OSError:
        return
    home = str(Path.home())
    keep = [ui.strip_ansi(line).replace(home, "~") for line in text.splitlines()]
    keep = [line for line in keep if (SERVER_LINE.match(line) and not SERVER_NOISE.search(line))
            or SWAP_LINE.search(line)]
    if keep:
        dest.parent.mkdir(parents=True, exist_ok=True)
        with open(dest, "a") as fh:         # after an interruption: the lines before it stay
            fh.write("\n".join(keep) + "\n")


def _machine() -> str:
    chip, mem = machine.machine_summary()
    return f"{chip} · {mem:.0f} GB" if mem else str(chip)


def llama_version(settings: Settings, profile=None) -> str:
    """'12720 (33aeb17)': the build number and commit of the llama-server that runs
    `profile` (the default one without), 'prismml 12368 (cefef7c9d)' for PrismML's, 'splash 1.9.1-m1'."""
    runtime = profile.gguf.runtime if profile else "upstream"
    path = cfg.find_llama_server(settings, runtime)
    if path is None:
        return ""
    if runtime == "splash":
        return f"splash {SPLASH_RELEASE}"
    build, commit = server.llama_build(path)
    text = f"{build or '?'} ({commit})" if commit else (str(build) if build else "")
    return f"{runtime} {text}".strip() if runtime != "upstream" else text


def _append_iteration(rdir: Path, n: int, result, target, full: bool = False) -> None:
    (rdir / "logs").mkdir(parents=True, exist_ok=True)
    rec = {"n": n, "task": "single", "model": target.model,
           "profile": target.profile.name if target.profile else None, "seconds": round(result.seconds, 1),
           "rc": result.rc, "failed": result.failed, "interrupted": result.interrupted,
           "ended_early": result.ended_early, "context_full": full, **result.stats.as_dict()}
    with open(rdir / "logs" / "iterations.jsonl", "a") as fh:
        fh.write(json.dumps(rec) + "\n")
