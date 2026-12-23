"""The `bonsai eval` commands: their options, what Tab offers for them, and what they call.

bonsai (src/bonsai/cli.py) adds them where this package is importable, which is in a clone
installed with `uv tool install --editable .`. Installing bonsai alone leaves it out.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from bonsai import config as cfg
from bonsai import ui
from bonsai.clihelp import ARGV, name_rows
from bonsai.config import Settings

SECTION = ("Evaluate", [        # for `bonsai --help`
    ("eval list", "the problems and suites, and what their runs scored"),
    ("eval run <suite>", "run real problems unattended, scored by hidden tests"),
    ("eval report|share", "write a pass's report, share finished runs"),
])
EXAMPLE = ("bonsai eval run 16g-probes", "measure the agent on small problems with a trap each")


def cmd_eval(a, s: Settings) -> int:
    from . import authoring, clean, collection, share, suites
    from .collection import EvalError
    unsafe = bool(getattr(a, "unsafe_no_sandbox", False))
    try:
        if a.evals:
            root = Path(a.evals).resolve()
        elif a.eval_cmd == "new":
            try:
                root = collection.find_root()
            except EvalError:
                root = Path.cwd() / "evals"  # first problem: start a collection here
        else:
            try:
                root = collection.find_root()
            except EvalError:
                collection.no_collection()
                return 1 if a.eval_cmd else 0
        if not a.eval_cmd:
            return collection.overview(root, s)
        if a.eval_cmd == "list":
            is_suite = bool(a.name) and suites.exists(root, a.name)
            if a.pass_ref and not is_suite:
                raise EvalError("--pass goes with a suite: bonsai eval list <suite> --pass <pass>")
            if getattr(a, "local_model", "") and a.name and not is_suite:
                raise EvalError("-m goes with suites: bonsai eval list [<suite>] -m <model>")
            if not a.name:
                return collection.list_runs(root, s)
            is_problem = collection.is_problem(root, a.name)
            if is_suite and is_problem:
                raise EvalError(f"`{a.name}` is both a problem and a suite; rename one of them")
            if is_suite:
                return suites.list_suite(root, a.name, s, pass_ref=a.pass_ref or "")
            if is_problem:
                from . import info
                return info.problem_info(root, a.name, s)
            raise EvalError(f"no problem or suite `{a.name}`; see: bonsai eval list")
        if a.eval_cmd == "new":
            return authoring.new_problem(root, a.name, a.repo, a.commit, a.description)
        if a.eval_cmd == "check":
            return authoring.check_problem(root, a.problem, a.against or "", unsafe=unsafe)
        if a.eval_cmd == "run":
            return _eval_run(a, s, root, unsafe)
        if a.eval_cmd == "report":
            return _eval_report(a, s, root, unsafe)
        if a.eval_cmd == "clean":
            if a.repos:
                if a.force:
                    raise EvalError("--force goes with deleting runs, not with --repos")
                return clean.clean_repos(root, a.runs, assume_yes=a.yes)
            return clean.clean(root, a.runs, force=a.force, assume_yes=a.yes)
        if a.eval_cmd == "share":
            return share.share(root, a.runs, dry_run=a.dry_run, assume_yes=a.yes, force=a.force)
    except EvalError as exc:
        ui.fail(str(exc))
        return 1
    return 2


def _eval_report(a, s: Settings, root: Path, unsafe: bool) -> int:
    """`bonsai eval report [run|suite]`: one run, a suite's pass, or every finished run without
    a report; each also rewrites the page of every run (runs/README.md)."""
    from . import report, suites, summary
    from .collection import EvalError
    if a.run and suites.exists(root, a.run):
        from . import suitereport
        rc = suitereport.write(root, a.run, s, run_ref=a.pass_ref or "")
    elif a.pass_ref or getattr(a, "local_model", ""):
        flag = "--pass" if a.pass_ref else "-m"
        raise EvalError(f"{flag} goes with a suite; `{a.run or ''}` is not one (see `bonsai eval list`)")
    elif a.force and a.run:
        raise EvalError("--force goes with reporting every run (a named run is always reported again)")
    elif a.run:
        rc = report.report_cmd(root, a.run, unsafe=unsafe)
    else:
        rc = report.report_all(root, force=a.force, unsafe=unsafe)
    return summary.write(root) or rc


PROBLEM_OPTIONS = (("mode", "--mode"), ("profile", "-p"), ("model", "-m"), ("variant", "--effort"),
                   ("max_minutes", "--max-minutes"), ("no_compact", "--no-compact"))


def _eval_run(a, s: Settings, root: Path, unsafe: bool) -> int:
    """`bonsai eval run NAME…`: a problem once, or a suite's next pass (or the one it stopped in).
    Several names run one after another, all checked before the first starts. Ctrl-C (130)
    stops the rest; a failed one doesn't, so a night's queue keeps going."""
    from . import collection, run, suites
    from .collection import EvalError
    from bonsai.proc import keep_awake
    names = list(dict.fromkeys(a.name))     # a name given twice runs once
    kinds = {}
    for name in names:
        is_suite, is_problem = suites.exists(root, name), collection.is_problem(root, name)
        if is_suite and is_problem:
            raise EvalError(f"`{name}` is both a problem and a suite; rename one of them")
        if not is_suite and not is_problem:
            raise EvalError(f"no problem or suite `{name}`; see: bonsai eval list")
        kinds[name] = "suite" if is_suite else "problem"
    given = [flag for dest, flag in PROBLEM_OPTIONS if getattr(a, dest) is not None]
    for name in names:
        if kinds[name] == "suite" and given:
            raise EvalError(f"{', '.join(given)}: a suite's lines set these; edit "
                            f"{ui.home_path(suites.suites_dir(root) / (name + '.txt'))}"
                            + ("; run its problems with their options as a separate command" if len(names) > 1 else ""))
        if kinds[name] == "problem" and (a.new or a.pass_ref):
            raise EvalError(f"--new and --pass are for suites; `{name}` is a problem")
        if kinds[name] == "problem" and a.lines is not None:
            raise EvalError(f"--lines is for suites; `{name}` is a problem")
    if a.lines is not None and a.lines < 1:
        raise EvalError("--lines needs a number of at least 1")
    if a.pass_ref and len(names) > 1:
        raise EvalError("--pass names one suite's pass: give that suite alone")

    def one(name: str, assume_yes: bool) -> int:
        if kinds[name] == "suite":
            return suites.run(root, name, s, list_only=a.dry_run, assume_yes=assume_yes, unsafe=unsafe,
                              fresh=a.new, run_ref=a.pass_ref or "", verbose=a.verbose,
                              model_flag=getattr(a, "local_model", ""), lines=a.lines or 0)
        return run.run(root, name, s, mode=a.mode or "multi", profile_name=a.profile or "",
                       variant=a.variant or "high", dry_run=a.dry_run, model=a.model or "",
                       max_minutes=a.max_minutes or 0, unsafe=unsafe, verbose=a.verbose,
                       no_compact=bool(a.no_compact))

    if len(names) == 1:
        return one(names[0], a.yes)
    # Ask once, before the first: a question between two suites would stop the queue overnight.
    listed = ", then ".join(f"{kinds[n]} {n}" for n in names)
    cloud = [n for n in names if kinds[n] == "suite" and suites.has_cloud_lines(root, n, s)]
    if cloud and not a.dry_run and not a.yes and not sys.stdin.isatty():
        raise EvalError(f"{', '.join(cloud)}: cloud runs cost money; start with -y to confirm")
    question = f"Run {listed}?" + (f" The cloud runs of {', '.join(cloud)} cost money." if cloud else "")
    if not a.dry_run and sys.stdin.isatty() and not ui.confirm(question, default=not cloud, assume_yes=a.yes):
        return 0
    results = []
    # One caffeinate for the whole queue: each suite releases its own when it ends, and a Mac
    # idle for hours sleeps in the seconds before the next one takes it. Then the next suite
    # ran only in the Mac's short maintenance wakes (16g-prismml after 16g-qwen-35b, 2026-12-15).
    caffeinate = keep_awake() if not a.dry_run else None
    try:
        for i, name in enumerate(names, 1):
            ui.say("")
            ui.say(ui.rule(f"{ui.style(f'{i}/{len(names)}', 'leaf', 'bold')}  {kinds[name]} {name}"))
            done = suites.complete_pass(root, name, s) if kinds[name] == "suite" and not a.new else ""
            if done:    # run again, the same queue carries on where it stopped
                ui.ok(f"pass {done} is complete, so {name} is skipped; --new starts another")
            try:
                rc = 0 if done else one(name, True)
            except (EvalError, cfg.ConfigError) as exc:     # e.g. no key for a cloud suite: the next one can run
                ui.fail(str(exc))
                rc = 1
            results.append((name, rc))
            if rc == 130:
                break
    finally:
        if caffeinate:
            caffeinate.terminate()
    if not a.dry_run:
        ui.say("")
        for name, rc in results:
            (ui.ok if rc == 0 else ui.warn)(f"{kinds[name]} {name}: " + (
                "done" if rc == 0 else "stopped (Ctrl-C)" if rc == 130 else f"exit {rc}, see above"))
        for name in names[len(results):]:
            ui.hint(f"not started: {kinds[name]} {name}")
    return 130 if results[-1][1] == 130 else max(rc for _, rc in results)


# --------------------------------------------------------------------------
# What Tab offers, and what an incomplete command shows

def _root_in(words: list[str]) -> Path | None:
    """The collection a command line means: its `--evals DIR`, else the nearest; None without one."""
    from . import collection
    if "--evals" in words[:-1]:
        return Path(words[words.index("--evals") + 1]).expanduser()
    try:
        return collection.find_root()
    except collection.EvalError:
        return None


def _problems(words):
    from . import collection
    root = _root_in(words)
    out = []
    for name in collection.problem_names(root) if root else []:
        try:
            out.append((name, collection.load_problem(root, name)[1].get("description", "")))
        except collection.EvalError:
            out.append((name, ""))
    return out


def _runs(words):
    from . import collection, scoring
    root = _root_in(words)
    runs = collection.run_dirs(root) if root else []
    out = []
    for r in runs:
        try:
            info = collection.effective_info(r)
        except (OSError, ValueError):
            info = {}
        checks = info.get("checks") or []
        verdict = scoring.text(checks) if checks else "not checked"
        out.append((r.name, f"{info.get('status', '?')}, {verdict}"))
    return out


def _suites(words):
    from . import suites
    root = _root_in(words)
    out = []
    # Retired suites (suites/legacy/) still work when typed, but Tab offers only the ones to run.
    for name in suites.names(root) if root else []:
        try:
            about = suites._about(suites.suite_file(root, name).read_text().splitlines())
        except OSError:
            about = []
        out.append((name, about[0] if about else "suite"))
    return out


def _suites_or_problems(words):
    return _suites(words) + _problems(words)


def _problem_choices(parser) -> list[str]:
    from . import collection
    root = _root_in(ARGV)
    names = collection.problem_names(root) if root else []
    if not names:
        return []
    rows = []
    for name in names:
        try:
            rows.append((ui.accent(name), collection.load_problem(root, name)[1].get("description", "")))
        except collection.EvalError as exc:
            rows.append((ui.accent(name), ui.error_text(str(exc))))
    first = "parson-array-find" if "parson-array-find" in names else names[0]
    example = f"{parser.prog} {first}" + (" --dry-run" if parser.prog.endswith(" run") else "")
    return ["", f"  {ui.style('Problems', 'trunk')}", *name_rows(rows, col=max(len(n) for n in names) + 2),
            "", f"    {ui.muted('for example:')} {ui.accent(example)}"]


# --------------------------------------------------------------------------
# Options

UNSAFE = "run without the harness's sandbox and the check sandbox (only in a VM or a throwaway account)"


def add_commands(add) -> None:
    """Add `eval` and its subcommands; `add` is build_parser's helper for a command."""
    from bonsai import cli
    pass_model = ("with suites: the latest pass on this model, " + " or ".join(cfg.FAMILIES)
                  + " (default: `bonsai model`)")
    sp = add("eval", cmd_eval, "Repeatable agent runs collected in evals/runs/ for later analysis.")
    sp.add_argument("--evals", metavar="DIR", help="evals directory (default: ./evals or the nearest parent)")
    esub = sp.add_subparsers(dest="eval_cmd", parser_class=type(sp))
    e = esub.add_parser("list", help="problems, suites and runs; one problem or suite: what it is, its runs",
                        epilog="examples:\n  bonsai eval list                     # every problem, suite and run\n"
                               "  bonsai eval list 16g-probes          # a suite: what it compares, its lines by\n"
                               "                                       # section in the latest pass, every pass\n"
                               "  bonsai eval list 16g-probes --pass 1300  # an earlier pass\n"
                               "  bonsai eval list 16g-probes -m qwen-35b # Qwen 35B's latest pass\n"
                               "  bonsai eval list waterbook           # a problem: source, checks, prompt, results",
                        formatter_class=argparse.RawDescriptionHelpFormatter)
    e.set_defaults(local_model_ok=True)
    e.add_argument("name", nargs="?", metavar="problem|suite",
                   help="a problem or suite (see `bonsai eval list`)").complete = _suites_or_problems
    e.add_argument("--pass", dest="pass_ref", metavar="PASS", help="with a suite: this pass (an id or unique part)")
    e.add_argument("-m", "--model", choices=list(cfg.FAMILIES), help=pass_model)
    e = esub.add_parser("new", help="scaffold a new problem in evals/problems/",
                        epilog="examples:\n  bonsai eval new my-feature --repo https://github.com/owner/project.git"
                               "   # pins its current HEAD",
                        formatter_class=argparse.RawDescriptionHelpFormatter)
    e.add_argument("name", help="problem name, e.g. waterbook")
    e.add_argument("--repo", required=True, help="git URL (or path) of the project")
    e.add_argument("--commit", default="", help="commit to pin (default: the repo's current HEAD)")
    e.add_argument("--description", default="", help="one line for `bonsai eval list`")
    e = esub.add_parser("check", help="run a problem's checks on its baseline or on a solution")
    e.add_argument("problem", help="problem name (see `bonsai eval list`)").complete = _problems
    e.choices_help = _problem_choices
    e.add_argument("--against", metavar="DIR", help="a working copy to check instead of the baseline")
    e.add_argument("--unsafe-no-sandbox", action="store_true", help=UNSAFE)
    e = esub.add_parser("run", help="run problems once, or work through suites (resumable)",
                        description="Run a problem once, or work through a suite: its lines in order, one "
                                    "pass at a time. Ctrl-C stops a suite; the same command continues its "
                                    "pass, with the problem it was in, and once the pass is complete it "
                                    "starts the next one. Several names run one after another; Ctrl-C stops them all, a failure doesn't, "
                                    "and a suite whose pass is complete is skipped, so the same command "
                                    "continues the queue (--new: run them all again).",
                        epilog="examples:\n  bonsai eval run parson-array-find --dry-run   # what it would do\n"
                               "  bonsai eval run parson-array-find -p long     # one run\n"
                               "  bonsai eval run 16g-probes                    # a suite: start or continue\n"
                               "  bonsai eval run 16g-probes --new              # a suite: a new pass now\n"
                               "  bonsai eval run 16g-probes -m qwen-35b        # a suite on Qwen 35B: a pass of its own\n"
                               "  bonsai eval run 16g-probes 16g-jobs -y        # one suite, then the next",
                        formatter_class=argparse.RawDescriptionHelpFormatter)
    e.set_defaults(local_model_ok=True)
    e.choices_help = _problem_choices
    e.add_argument("name", metavar="problem|suite", nargs="+",
                   help="what to run (see `bonsai eval list`); several run one after another"
                   ).complete = _suites_or_problems
    e.add_argument("--mode", choices=("multi", "single"), default=None,
                   help="problem: multi is the bonsai task loop (default), single one agent session")
    e.add_argument("-p", "--profile", help="problem: local profile (default: problem.json's, else the task default)")
    e.add_argument("-m", "--model", help=cli.MODEL_HELP + "; a suite takes " + " or ".join(cfg.FAMILIES)
                   + ", for its lines that name no model (each model has passes of its own)")
    e.add_argument("--effort", dest="variant", metavar="LEVEL", default=None, help="problem: " + cli.EFFORT_HELP)
    e.add_argument("--max-minutes", type=float,
                   help="problem: time limit for the whole run "
                        f"(default from problem.json, else {cfg.EVAL_MAX_MINUTES:g} = 24 h)")
    e.add_argument("--no-compact", action="store_true", default=None,
                   help="problem, --mode single: end the session at a full context instead of compacting "
                        "(status stopped), so a generous --max-minutes only stops a run that is stuck")
    e.add_argument("--new", action="store_true", help="suite: start a new pass, even if the last one is unfinished")
    e.add_argument("--pass", dest="pass_ref", metavar="PASS", help="suite: continue this pass (an id or unique part)")
    e.add_argument("--lines", type=int, metavar="N",
                   help="suite: only the pass's first N lines, then stop; to take several models through a "
                        "suite line by line")
    e.add_argument("--dry-run", action="store_true", help="show what would run; start nothing")
    e.add_argument("-y", "--yes", action="store_true", help="suite: start without asking")
    e.add_argument("-v", "--verbose", action="store_true",
                   help="show every thought, the whole tool command, its output and raw lines")
    e.add_argument("--unsafe-no-sandbox", action="store_true", help=UNSAFE)
    e = esub.add_parser("report", help="report a run or a suite's pass; alone: every run without a report",
                        description="Rerun a run's checks and rewrite its report.md, or report a suite's pass. "
                                    "Without a name: every finished run that has no report.md yet (runs still "
                                    "marked running are skipped). Each also rewrites evals/runs/README.md, the "
                                    "page of every run and benchmark by machine.",
                        epilog="examples:\n  bonsai eval report                 # every finished run without report.md\n"
                               "  bonsai eval report --force         # every finished run\n"
                               "  bonsai eval report 1411-parson     # one run, always rewritten\n"
                               "  bonsai eval report 16g-probes      # passes/16g-probes/<latest pass>/report.md",
                        formatter_class=argparse.RawDescriptionHelpFormatter)
    e.set_defaults(local_model_ok=True)
    e.add_argument("run", nargs="?", metavar="run|suite",
                   help="run id (or a unique part of it), or a suite: its latest pass (or --pass)"
                   ).complete = lambda words: _suites(words) + _runs(words)
    e.add_argument("--pass", dest="pass_ref", metavar="PASS", help="with a suite: this pass (an id or unique part)")
    e.add_argument("-m", "--model", choices=list(cfg.FAMILIES), help=pass_model)
    e.add_argument("--force", action="store_true", help="without a name: also rewrite reports that exist")
    e.add_argument("--unsafe-no-sandbox", action="store_true", help=UNSAFE)
    e = esub.add_parser("clean", help="delete failed and interrupted runs, or finished runs' working copies (asks first)",
                        description="Delete failed runs, interrupted runs that no suite can continue, and "
                                    "leftover folders, or the runs you name.",
                        epilog="examples:\n  bonsai eval clean               # failed and interrupted runs, "
                               "leftover folders\n  bonsai eval clean 1353-parson   # this run, whatever its status\n"
                               "  bonsai eval clean --repos       # only the working copies of finished runs",
                        formatter_class=argparse.RawDescriptionHelpFormatter)
    e.add_argument("runs", nargs="*", metavar="run",
                   help="run ids (or unique parts) to delete instead, whatever their status").complete = _runs
    e.add_argument("--repos", action="store_true",
                   help="delete only the working copies (repo/) of finished runs, never committed; "
                        "the runs and their results stay")
    e.add_argument("-y", "--yes", action="store_true", help="delete without asking")
    e.add_argument("--force", action="store_true",
                   help="also delete a named run marked running (one that stopped without finishing)")
    e = esub.add_parser("share", help="offer finished runs and benchmarks as a pull request to bonsai-mac",
                        description="Check finished runs and benchmark results for personal details and keys, "
                                    "then open a pull request with them (gh), without touching your working copy.",
                        epilog="examples:\n  bonsai eval share                  # everything finished that git "
                               "doesn't have yet\n  bonsai eval share 1411-m1pro       # one run\n"
                               "  bonsai eval share --dry-run        # show what would be shared",
                        formatter_class=argparse.RawDescriptionHelpFormatter)
    e.add_argument("runs", nargs="*", metavar="run",
                   help="run ids or benchmark files (or unique parts); default: all finished, not in git yet").complete = _runs
    e.add_argument("--dry-run", action="store_true", help="check and show the pull request; change nothing")
    e.add_argument("-y", "--yes", action="store_true", help="don't ask (replace personal details, open the PR)")
    e.add_argument("--force", action="store_true", help="share even if the check finds possible secrets")
