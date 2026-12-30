#!/usr/bin/env python3
"""Do an agent's tools work the same in the strict sandbox? python3 tools/replay_runs.py

It repeats what the agents did in recorded eval runs, without a model: their edits, and their commands
in three copies of the project. Two copies are in the normal sandbox, one is in the strict one. A
command counts as different if the two normal copies agree and the strict one doesn't; where the normal
ones disagree (times, addresses), nothing can be said. At the end, the files must be the same too.

By default it takes the run with the most commands of each problem; `--all` takes every run, `--only
TEXT` those with TEXT in their name. Commands that took more than 30 seconds when recorded are left
out. It works in a folder of its own in your home folder and removes it. At the end it lists what the
strict sandbox refused, from macOS's log: a refusal doesn't have to change what a command prints."""
import argparse
import collections
import contextlib
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
from bonsai import harness, ui  # noqa: E402
from bonsai.plan import PlanError, ensure_dir, read_text_safe, write_text_safe  # noqa: E402
from bonsai.sandbox import STRICT_TAG  # noqa: E402
from bonsai_evals import collection  # noqa: E402
from bonsai_evals.run import clone_problem  # noqa: E402

SECONDS = 30
# What differs between two runs of the same command: times, addresses, process ids, dates, temporary names
VARYING = [(re.compile(p), r) for p, r in (
    (r"0x[0-9a-f]+", "0x…"), (r"==\d+==", "==…=="), (r"\b\d+(\.\d+)? ?(ms|s|seconds?|sec)\b", "…s"),
    (r"\b(duration_ms|real|user|sys)\W*[\d.]+", r"\1 …"), (r"xcrun_db-\w+", "xcrun_db-…"),
    (r"\b(tmp[./]?|cc)\w{6,10}\b", r"\1…"), (r"\b\d{1,2}:\d\d(:\d\d)?\b", "…:…"),
    (r"\b[0-9a-f]{7,40}\b", "…hash"), (r"\[\d+\]|\(\d{2,}\)", "[…]"))]


def tool_calls(run):
    """(tool, input, seconds) of a recorded run, in order."""
    for log in sorted((run / "logs").glob("iter-*.jsonl")):
        for line in log.read_text(errors="replace").splitlines():
            try:
                part = json.loads(line).get("part") or {}
            except ValueError:
                continue
            state = part.get("state") or {}
            if part.get("tool") in ("bash", "edit", "write") and state.get("status") == "completed" and state.get("input"):
                yield part["tool"], state["input"], ((state.get("metadata") or {}).get("duration_ms") or 0) / 1000


class Copy:
    """One copy of the project, in the sandbox `bonsai task` would give it."""

    def __init__(self, top, name, source, strict, ports):
        self.repo = top / name / "repo"
        shutil.copytree(source, self.repo, symlinks=True)
        self.tmp = harness.tmp_dir(self.repo)
        self.tmp.mkdir(parents=True)
        # Port 9 stands for the model's: nothing listens there
        self.sandbox = harness.sandbox_for(self.repo, 9, local_ports=ports, strict=strict)
        self.env = {"XDG_CACHE_HOME": str(self.tmp / "cache"), "NODE_COMPILE_CACHE": str(self.tmp / "cache" / "node"),
                    "PYTHONDONTWRITEBYTECODE": "1"}

    def here(self, text):
        """A recorded text with this copy's folders in it."""
        text = re.sub(r"~/\.local/state/bonsai/pi/[\w.-]+/task/tmp", lambda _: str(self.tmp), text)
        text = re.sub(r"~/s/[\w./-]*/evals/runs/[\w.-]+/repo\b", lambda _: str(self.repo), text)
        return text.replace("<repo>", str(self.repo))

    def shell(self, command):
        code, out = self.sandbox.run(f"/bin/bash -c {shlex.quote(self.here(command))}", self.repo, SECONDS, self.env)
        return code, self.neutral(out)

    def neutral(self, text):
        for mine, everyones in ((self.tmp, "<tmp>"), (self.repo, "<repo>"), (Path.home(), "~")):
            for path in {str(mine), os.path.realpath(mine)}:
                text = text.replace(path, everyones)
        for pattern, same in VARYING:
            text = pattern.sub(same, text)
        return text

    def change(self, tool, given):
        """The agent's own write and edit tools. Only in this copy, and never through a link. False: it doesn't fit."""
        path = Path(os.path.normpath(self.repo / self.here(given.get("filePath") or given.get("path") or "")))
        if self.repo not in path.parents:
            return False
        try:
            if tool == "write":
                ensure_dir(self.repo, path.parent)
                write_text_safe(path, self.repo, given["content"])
                return True
            text = read_text_safe(path, self.repo)
            for edit in given.get("edits") or [{"oldText": given["oldString"], "newText": given["newString"]}]:
                if edit["oldText"] not in text:
                    return False
                text = text.replace(edit["oldText"], edit["newText"], -1 if given.get("replaceAll") else 1)
            write_text_safe(path, self.repo, text)
            return True
        except (OSError, KeyError, TypeError, ValueError, PlanError):
            return False

    def files(self):
        """What git sees changed: build products are left out, as in an eval run."""
        out = ""
        for args in (("status", "--short"), ("diff",)):
            out += subprocess.run(["git", "-C", str(self.repo), *harness.gitsafe.SAFE_ARGS, *args], capture_output=True,
                                  text=True, errors="replace").stdout
        return self.neutral(out)


def first_difference(a, b):
    lines, others = a.splitlines() or [""], b.splitlines() or [""]
    for one, other in zip([*lines, ""], [*others, ""]):
        if one != other:
            return one, other
    return lines[-1], others[-1]


def problem_of(run):
    return json.loads((run / "run.json").read_text())["problem"]


def fetch(problem, top):
    """(the project as the agent got it, the ports it may use)."""
    pdir, spec = collection.load_problem(REPO / "evals", problem)
    folder = top / "sources" / problem
    folder.parent.mkdir(exist_ok=True)
    with contextlib.redirect_stdout(None):
        clone_problem(spec, pdir, folder)
    return folder, tuple(spec.get("local_ports") or ())


def replay(run, top, source, ports):
    """(what happened how often, the differences) of one run."""
    different, pool = [], ThreadPoolExecutor(3)
    folder = Path(tempfile.mkdtemp(dir=top))
    copies = [Copy(folder, name, source, name == "strict", ports) for name in ("normal", "again", "strict")]
    count = collections.Counter()
    for tool, given, seconds in tool_calls(run):
        if tool != "bash":
            fits = [c.change(tool, given) for c in copies]
            count["edits"] += 1
            count["edits that didn't fit"] += not all(fits)
            continue
        command = given.get("command") or ""
        if seconds > SECONDS:
            count["left out"] += 1
            continue
        normal, again, strict = pool.map(lambda c: c.shell(command), copies)
        count["commands"] += 1
        if normal != again:
            code_differs = normal[0] == again[0] != strict[0]
            count["different" if code_differs else "unclear"] += 1
            if code_differs:
                different.append((run.name, command, normal, strict))
        elif strict != normal:
            count["different"] += 1
            different.append((run.name, command, normal, strict))
        else:
            count["same"] += 1
    normal, again, strict = (c.files() for c in copies)
    if normal == again and normal != strict:
        count["different files"] += 1
        different.append((run.name, "(the files at the end)", (0, normal), (0, strict)))
    for c in copies:
        harness.forget_project(c.repo)
    pool.shutdown()
    shutil.rmtree(folder, ignore_errors=True)
    print(f"  {run.name}: " + ", ".join(f"{n} {what}" for what, n in count.items() if n), flush=True)
    return count, different


def refused(since):
    """What macOS's log says the strict sandbox refused: {(program, operation and target): times}."""
    if sys.platform != "darwin":
        return {}
    out = subprocess.run(["/usr/bin/log", "show", "--style", "compact", "--start", since.strftime("%Y-%m-%d %H:%M:%S"),
                          "--predicate", f'eventMessage CONTAINS "{STRICT_TAG}"'], capture_output=True, text=True,
                         errors="replace").stdout
    home, seen = str(Path.home()), collections.Counter()
    # "Sandbox: cc(123) deny(1) mach-lookup com.apple.x", with the tag behind or on the next line
    for program, what in re.findall(r"Sandbox: (.+?)\(\d+\) deny\(\d+\) (.+)", out):
        what = re.sub(r"/private/var/folders/\w+/\w+", "/private/var/folders/…", what.replace(home, "~"))
        what = re.sub(r"\.bonsai-replay-\w+/\w+/\w+", "…", re.sub(r"xcrun_db-\w+", "xcrun_db-…", what))
        seen[program, what.replace(STRICT_TAG, "").strip()] += 1
    return seen


def choose(every=False, only=""):
    """The recorded runs to repeat: for each problem the one with the most different commands, or all."""
    runs = sorted((p.parent for p in (REPO / "evals" / "runs").rglob("run.json") if only in p.parent.name
                   and any((p.parent / "logs").glob("iter-*.jsonl"))), key=lambda p: p.name)
    if every:
        return runs
    size = {r: len({str(given.get("command")) for tool, given, _ in tool_calls(r) if tool == "bash"}) for r in runs}
    return sorted({problem_of(r): r for r in sorted(runs, key=size.get)}.values())


def repeat(runs):
    """Repeat these runs and print what differs. True if nothing does."""
    ui.TTY = False
    top = Path(tempfile.mkdtemp(prefix=".bonsai-replay-", dir=Path.home()))
    before, clock = os.environ.get("BONSAI_STATE_DIR"), time.monotonic()
    os.environ["BONSAI_STATE_DIR"] = str(top / "state")
    found, different = collections.Counter(), []
    try:
        print(f"Repeating {len(runs)} runs:", flush=True)
        sources = {problem: fetch(problem, top) for problem in sorted({problem_of(run) for run in runs})}
        with ThreadPoolExecutor(2) as two:
            for count, differences in two.map(lambda run: replay(run, top, *sources[problem_of(run)]), runs):
                found.update(count)
                different += differences
    finally:
        shutil.rmtree(top, ignore_errors=True)
        if before is None:
            del os.environ["BONSAI_STATE_DIR"]
        else:
            os.environ["BONSAI_STATE_DIR"] = before
    print("\nDifferent in the strict sandbox:" if different else "\nNothing was different in the strict sandbox.")
    shown = collections.Counter()
    for name, command, (code, out), (strict_code, strict_out) in different:
        one, other = first_difference(out, strict_out)
        shown[other] += 1
        if shown[other] <= 3:           # one cause shows up in many commands
            print(f"  {name}\n    $ {ui.shorten(' '.join(command.split()), 160)}\n"
                  f"    normal {code}: {ui.shorten(one, 160)}\n    strict {strict_code}: {ui.shorten(other, 160)}")
    more = sum(n - 3 for n in shown.values() if n > 3)
    if more:
        print(f"  … {more} more with the same first line")
    print(f"{', '.join(f'{n} {what}' for what, n in found.items() if n)}, in {(time.monotonic() - clock) / 60:.1f} minutes")
    return not different


def show_refused(since):
    said = refused(since)
    print("Times, program, what:" if said else "Nothing in macOS's log.")
    for (program, what), times in sorted(said.items(), key=lambda kv: -kv[1])[:120]:
        print(f"  {times:>5}  {program}: {what}")


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--all", action="store_true", help="every recorded run, not only the one with the most commands of "
                                                       "each problem")
    ap.add_argument("--only", metavar="TEXT", default="", help="only runs with TEXT in their name")
    a = ap.parse_args()
    if harness.sandbox_for(REPO, 9) is None:
        sys.exit("this needs macOS's sandbox-exec")
    began = datetime.now()
    same = repeat(choose(a.all, a.only))
    show_refused(began)
    return int(not same)


if __name__ == "__main__":
    sys.exit(main())
