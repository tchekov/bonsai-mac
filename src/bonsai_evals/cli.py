"""The `bonsai eval` commands: their options, what Tab offers for them, and what they call.

bonsai (src/bonsai/cli.py) adds them where this package is importable, which is in a clone
installed with `uv tool install --editable .`. Installing bonsai alone leaves it out.
"""
from __future__ import annotations

from pathlib import Path

from bonsai import config as cfg
from bonsai import models, ui
from bonsai.clihelp import ARGV, name_rows
from bonsai.config import Settings

SECTION = ("Evaluate", [        # for `bonsai --help`
    ("eval list", "the problems, the suites and the results so far"),
    ("eval run <suite>", "run problems unattended; hidden tests score them"),
    ("eval share", "offer your results as a pull request"),
])
EXAMPLE = ("bonsai eval run 16g-small", "measure how well the agent does, in at most 4 hours")


def cmd_eval(a, s: Settings) -> int:
    from . import authoring, clean, collection, garden, listing, share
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
                listing.no_collection()
                return 1 if a.eval_cmd else 0
        if not a.eval_cmd:
            return listing.list_runs(root, s)
        if a.eval_cmd == "list":
            return _eval_list(a, s, root)
        if a.eval_cmd == "garden":
            return garden.garden(root)
        if a.eval_cmd == "new":
            return authoring.new_problem(root, a.name, a.repo, a.commit, a.description)
        if a.eval_cmd == "check":
            return _eval_check(a, root, unsafe)
        if a.eval_cmd == "run":
            return _eval_run(a, s, root, unsafe)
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


def _eval_list(a, s: Settings, root: Path) -> int:
    """`bonsai eval list [problem|suite]`: everything, or one of them."""
    from . import info, listing, suites
    from .collection import EvalError
    kind = suites.kind(root, a.name) if a.name else ""
    if a.pass_ref and kind != "suite":
        raise EvalError("--pass goes with a suite: `bonsai eval list <suite> --pass <pass>`")
    if getattr(a, "local_model", "") and kind == "problem":
        raise EvalError("-m goes with suites: `bonsai eval list [<suite>] -m <model>`")
    if kind == "suite":
        return listing.list_suite(root, a.name, s, pass_ref=a.pass_ref or "")
    return info.problem_info(root, a.name, s) if kind else listing.list_runs(root, s, every=a.all)


def _eval_check(a, root: Path, unsafe: bool) -> int:
    """`bonsai eval check NAME`: a problem's checks, or those of a run."""
    from . import authoring, recheck
    from .collection import EvalError, is_problem, resolve_run
    if is_problem(root, a.name):
        return authoring.check_problem(root, a.name, a.against or "", unsafe=unsafe)
    if a.against:
        raise EvalError(f"--against goes with a problem; `{a.name}` is not one")
    return recheck.recheck(root, resolve_run(root, a.name), unsafe)


PROBLEM_OPTIONS = (("mode", "--mode"), ("profile", "-p"), ("model", "-m"), ("variant", "--effort"),
                   ("max_minutes", "--max-minutes"), ("no_compact", "--no-compact"),
                   ("sandbox", "--sandbox"))


def _eval_run(a, s: Settings, root: Path, unsafe: bool) -> int:
    """`bonsai eval run NAME…`: a problem once, or a suite's next pass (or the one it stopped in).
    Several names run one after another, all checked before the first starts."""
    from bonsai.taskview import possible
    from . import listing, recheck, run, suiterun, suites, suiteview
    from .collection import EvalError
    kinds = {name: suites.kind(root, name) for name in a.name}      # a name given twice runs once
    given = [flag for dest, flag in PROBLEM_OPTIONS if getattr(a, dest) is not None]
    for name, kind in kinds.items():
        if kind == "suite" and given:
            raise EvalError(f"{', '.join(given)}: a suite's lines set these; edit "
                            f"{ui.home_path(suites.suite_file(root, name))}"
                            + ("; run its problems with their options as a separate command" if len(kinds) > 1 else ""))
        if kind == "problem" and (a.new or a.pass_ref):
            raise EvalError(f"--new and --pass are for suites; `{name}` is a problem")
        if kind == "problem" and a.lines is not None:
            raise EvalError(f"--lines is for suites; `{name}` is a problem")
    if a.lines is not None and a.lines < 1:
        raise EvalError("--lines needs a number of at least 1")
    if a.pass_ref and len(kinds) > 1:
        raise EvalError("--pass names one suite's pass: give that suite alone")
    model_flag = getattr(a, "local_model", "")
    # Runs are compared with each other, so the setting for your own tasks doesn't count here
    s.sandbox = a.sandbox or cfg.EVAL_SANDBOX
    live = possible() and not (a.steps or a.verbose)

    def start(name: str, assume_yes: bool = True) -> int:
        if kinds[name] == "problem":
            return run.run(root, name, s, mode=a.mode or "multi", profile_name=a.profile or "",
                           variant=a.variant or "high", dry_run=a.dry_run, model=a.model or "",
                           max_minutes=a.max_minutes or 0, unsafe=unsafe, verbose=a.verbose,
                           no_compact=bool(a.no_compact), view=suiteview.standalone(name) if live else None)
        if a.dry_run:
            return listing.preview(root, name, s, pass_ref=a.pass_ref or "", model_flag=model_flag)
        return suiterun.run(root, name, s, assume_yes=assume_yes, unsafe=unsafe, fresh=a.new,
                            pass_ref=a.pass_ref or "", verbose=a.verbose, model_flag=model_flag, lines=a.lines or 0,
                            live=live, place=f"{list(kinds).index(name) + 1} of {len(kinds)}" if len(kinds) > 1 else "")

    if a.dry_run:
        return max([start(name) for name in kinds])
    recheck.check_ended(root, unsafe)
    if len(kinds) == 1:
        return start(a.name[0], a.yes)
    return suiterun.queue(root, kinds, s, start, assume_yes=a.yes, fresh=a.new)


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
            hard, what = collection.level(collection.load_problem(root, name)[1], short=True)
            out.append((name, f"{hard}: {what}" if hard else what))
        except collection.EvalError:
            out.append((name, ""))
    return out


def _runs(words):
    from . import collection, scoring
    root = _root_in(words)
    return [(folder.name, f"{info.get('status', '?')}, "
                          + (scoring.text(info["checks"]) if info.get("checks") else "not checked"))
            for folder, info in (collection.read_runs(root) if root else [])]


def _suites(words):
    from . import suites
    root = _root_in(words)
    out = []
    # Retired suites (suites/legacy/) still work when typed, but Tab offers only the ones to run.
    for name in suites.names(root) if root else []:
        try:
            out.append((name, suites.topic(suites.suite_file(root, name)) or "suite"))
        except OSError:
            out.append((name, "suite"))
    return out


def _suites_or_problems(words):
    return _suites(words) + _problems(words)


def _choices(parser) -> list[str]:
    """For a command that lacks its problem, suite or run: the names it takes, and an example."""
    groups = [("Suites", _suites(ARGV))] if parser.prog.endswith(" run") else []
    groups = [(title, rows) for title, rows in [*groups, ("Problems", _problems(ARGV))] if rows]
    out = []
    for title, rows in groups:
        out += ["", f"  {ui.bold(title)}", *name_rows([(ui.accent(name), what) for name, what in rows],
                                                      col=max(len(name) for name, _ in rows) + 2)]
    if not groups:
        return []
    example = f"{parser.prog} {groups[0][1][0][0]}" + (" --dry-run" if parser.prog.endswith(" run") else "")
    return [*out, "", f"  {ui.muted('For example:')} {ui.accent(example)}"]


# --------------------------------------------------------------------------
# Options

UNSAFE = "run the agent and the checks without a sandbox: only in a VM or a throwaway account"


def add_commands(add) -> None:
    """Add `eval` and its subcommands; `add` is build_parser's helper for a command."""
    from bonsai import cli
    local = " or ".join(models.MODELS)
    sp = add("eval", cmd_eval, "Let models work on real problems and score the results with checks they never see. "
             "Without a command: the problems, the suites and the newest runs.")
    sp.add_argument("--evals", metavar="DIR", help="the evals folder (default: ./evals, or the nearest one above)")
    esub = sp.add_subparsers(dest="eval_cmd", parser_class=type(sp))
    esub.gone = {"report": "reports are written automatically now; to check a run again: `bonsai eval check <run>`"}
    e = esub.add_parser("list", help="show the problems, suites and runs, or one of them in detail",
                        epilog=[
                            ("bonsai eval list", "the problems, the suites and the newest runs"),
                            ("bonsai eval list 16g-small", "a suite: what it asks, its latest pass, all passes"),
                            ("bonsai eval list 16g-small --pass 1300", "an earlier pass"),
                            ("bonsai eval list 16g-small -m qwen-35b", "Qwen 35B's latest pass"),
                            ("bonsai eval list waterbook", "a problem: its source, checks, prompt and results")])
    e.set_defaults(local_model_ok=True)
    e.add_argument("name", nargs="?", metavar="problem|suite",
                   help="show this one in detail").complete = _suites_or_problems
    e.add_argument("--pass", dest="pass_ref", metavar="PASS", help="with a suite: show this pass (any unique part of its id)")
    e.add_argument("-m", "--model", choices=list(models.MODELS), help=f"show the suites' latest passes on {local} (default: your choice in "
                   "`bonsai model`)")
    e.add_argument("--all", action="store_true", help="show every run, not only the newest")
    e = esub.add_parser("garden", help="show the runs as trees, on a shelf per week or per day",
                        description="Show every run of a problem in many sessions as the tree it grew, older versions "
                                    "of the problems included. It blossoms if the plan was finished, which doesn't "
                                    "mean that the hidden tests passed. Runs in a single session have no tree.")
    e = esub.add_parser("new", help="create the files of a new problem",
                        epilog=[
                            ("bonsai eval new my-feature --repo https://github.com/owner/project.git",
                             "a problem on the newest commit of that project")])
    e.add_argument("name", help="its name: lower-case letters, digits and dashes")
    e.add_argument("--repo", required=True, help="the project's git URL, or its path")
    e.add_argument("--commit", default="", help="start from this commit (default: the newest)")
    e.add_argument("--description", default="", help="what it is about, in one line for `bonsai eval list`")
    e = esub.add_parser("check", help="try out a problem's checks, or run a finished run's again",
                        description="With a problem: run its checks on the untouched project, where they should "
                                    "fail, and on its reference solution, where they should pass. With a run: run "
                                    "its checks again on what the agent left, and rewrite its report. An "
                                    "interrupted run ends there, and its suite can't continue it any more.",
                        epilog=[
                            ("bonsai eval check waterbook", "a problem you wrote or changed"),
                            ("bonsai eval check waterbook --against ~/solution", "your own solution of it"),
                            ("bonsai eval check 1411-m1pro", "a run, after a fix to its problem's checks")])
    e.add_argument("name", metavar="problem|run",
                   help="a problem, or a run (any unique part of its id)"
                   ).complete = lambda words: _problems(words) + _runs(words)
    e.choices_help = _choices
    e.add_argument("--against", metavar="DIR", help="with a problem: check the solution in this folder")
    e.add_argument("--unsafe-no-sandbox", action="store_true",
                   help="run the checks without a sandbox: only in a VM or a throwaway account")
    e = esub.add_parser("run", help="run problems, or work through a suite",
                        description="Run a problem once, or work through a suite, one line after another. If a "
                                    "suite stops (Ctrl-C, a crash, a restart), the same command goes on where it "
                                    "was; after its last line, it starts a new pass. Several names run one after "
                                    "another, and a suite whose pass is complete is skipped then.",
                        epilog=[
                            ("bonsai eval run 16g-small", "start a suite, or go on with it"),
                            ("bonsai eval run 16g-small -m qwen-35b", "the same suite on Qwen 35B, in a pass of its own"),
                            ("bonsai eval run 16g-small 16g-medium -y", "two suites, unattended"),
                            ("bonsai eval run parson-array-find -p long", "one problem"),
                            ("bonsai eval run parson-array-find --dry-run", "only show what it would do")])
    e.set_defaults(local_model_ok=True)
    e.choices_help = _choices
    e.add_argument("name", metavar="problem|suite", nargs="+",
                   help="what to run; `bonsai eval list` shows them").complete = _suites_or_problems
    e.add_argument("-m", "--model", help=cli.MODEL_HELP + f". A suite takes {local}, and keeps a pass for each")
    e.add_argument("--dry-run", action="store_true", help="only show what would run")
    e.add_argument("-y", "--yes", action="store_true", help="start without asking")
    e.add_argument("-v", dest="steps", action="store_true",
                   help="print every step instead of the live view, as `bonsai task -v` does")
    e.add_argument("-vv", "--verbose", action="store_true", help="print the steps in full, as `bonsai task -vv` does")
    e.add_argument("--unsafe-no-sandbox", action="store_true", help=UNSAFE)
    of_problem = e.add_argument_group("options for a problem")
    of_problem.add_argument("--mode", choices=("multi", "single"), default=None,
                            help="multi: a plan and many sessions, as in `bonsai task` (default); single: one long session")
    of_problem.add_argument("-p", "--profile", help="the local model's profile (default: the problem's own, else that "
                                                    "of `bonsai task`)")
    of_problem.add_argument("--effort", dest="variant", metavar="LEVEL", default=None, help=cli.EFFORT_HELP)
    of_problem.add_argument("--max-minutes", type=float,
                            help="stop after N minutes (default: the problem's own limit, else "
                                 f"{cfg.EVAL_MAX_MINUTES:g}: 24 h)")
    of_problem.add_argument("--no-compact", action="store_true", default=None,
                            help="with --mode single: end when the context is full, instead of summing it up and "
                                 "going on")
    of_problem.add_argument("--sandbox", choices=cfg.SANDBOXES, default=None,
                            help="the agent's sandbox (default: normal, whatever your config.json says, so that "
                                 "runs stay comparable)")
    of_suite = e.add_argument_group("options for a suite")
    of_suite.add_argument("--new", action="store_true", help="start a new pass, even if the last one is unfinished")
    of_suite.add_argument("--pass", dest="pass_ref", metavar="PASS", help="go on with this pass (any unique part of its id)")
    of_suite.add_argument("--lines", type=int,
                          help="stop after the pass's first N lines, for example to take several models through a "
                               "suite one line at a time")
    e = esub.add_parser("clean", help="delete failed runs, or only what takes up space (asks first)",
                        description="Delete the runs that have no result: those that failed, those that were "
                                    "interrupted and that no suite can continue, and leftover folders. Or "
                                    "delete the runs you name. It shows them and asks first.",
                        epilog=[
                            ("bonsai eval clean", "the runs without a result"),
                            ("bonsai eval clean 1353-parson", "this run, even if it has a result"),
                            ("bonsai eval clean --repos", "free disk space, and keep all results")])
    e.add_argument("runs", nargs="*", metavar="run",
                   help="delete these instead (any unique part of an id)").complete = _runs
    e.add_argument("--repos", action="store_true",
                   help="delete only the working copies of finished runs, which take up most of the "
                        "space; the results stay, but their checks can't run again")
    e.add_argument("-y", "--yes", action="store_true", help="delete without asking")
    e.add_argument("--force", action="store_true",
                   help="delete a run you name even if it is marked as running")
    e = esub.add_parser("share", help="offer your results as a pull request to bonsai-mac",
                        description="Offer your finished runs and benchmarks to bonsai-mac as a pull request. "
                                    "Before that, it looks for keys and for anything that names you or your "
                                    "Mac. Your branch and your files stay as they are.",
                        epilog=[
                            ("bonsai eval share --dry-run", "first look at what it would send"),
                            ("bonsai eval share", "everything finished that git doesn't have yet"),
                            ("bonsai eval share 1411-m1pro", "one run")])
    e.add_argument("runs", nargs="*", metavar="run",
                   help="share these runs or benchmarks (any unique part of a name; default: all that "
                        "are finished and not in git yet)").complete = _runs
    e.add_argument("--dry-run", action="store_true", help="show the pull request, but don't open it")
    e.add_argument("-y", "--yes", action="store_true", help="don't ask: replace what names you, and open the pull request")
    e.add_argument("--force", action="store_true", help="share even if it finds something that looks like a key")
