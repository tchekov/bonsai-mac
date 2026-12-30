"""Checking a run: the problem's checks in a sandbox, and signs that the agent looked for them.

Checks run code the agent wrote, so they run in sandbox.Sandbox (no network, no home
folder) unless the user passed --unsafe-no-sandbox (`unsafe`), e.g. inside a VM.
"""
from __future__ import annotations

import json
import math
import os
import re
import shutil
import subprocess
import tempfile
import time
from pathlib import Path

from bonsai import events, ui
from bonsai.sandbox import Sandbox
from . import scoring, snapshots
from .collection import NoSandbox, load_problem, problem_dir, scrub


CHECK_OUTPUT_LIMIT = 20_000
WORKING_TIMEOUT = 60        # the `working` command is one short call
PROGRESS_SECS = 600         # the result says to about ten minutes when a milestone was reached …
PROGRESS_COPIES = 48        # … in a run of up to 8 hours; a longer one is looked at this often


class Checker:
    """Runs a problem's commands in one working copy, in the check sandbox.

        with Checker(root, problem, repo) as c:
            c.command("make test", timeout=300)

    `after`: an earlier Checker of the same run, whose sandbox test counts for this one too."""

    def __init__(self, root: Path, problem: str, repo: Path, unsafe: bool = False, after: "Checker | None" = None):
        pdir, self.spec = load_problem(root, problem)
        self.repo, self.unsafe = repo.resolve(), unsafe
        self.env = {"PROBLEM_DIR": str(pdir.resolve())}
        self.tmp = Path(tempfile.mkdtemp(prefix="bonsai-check-"))
        self.sandbox = Sandbox(writable=[self.repo], readable=[pdir.resolve()], tmp=self.tmp,
                               local_ports=tuple(self.spec.get("local_ports") or ()))
        self.tested, self.sandboxed = after is not None, after.sandboxed if after else True

    def __enter__(self) -> "Checker":
        try:
            if not self.tested:
                self._verify()
        except BaseException:
            self.__exit__()
            raise
        return self

    def __exit__(self, *exc) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _verify(self) -> None:
        with ui.Spinner("testing the check sandbox") as sp:
            problems = self.sandbox.verify()
            if not problems:
                sp.update(text=f"checks sandboxed ({self.sandbox.kind}): no network, no home folder, "
                               "writes only to the working copy")
            else:
                sp.failed("the check sandbox does not hold on this machine")
        if problems:
            for p in problems:
                ui.hint(p)
            if not self.unsafe:
                ui.hint("checks build and run code the agent wrote, so they only run sandboxed")
                ui.hint("override only inside a VM or a throwaway account: --unsafe-no-sandbox")
                raise NoSandbox("checks not run: no working sandbox")
            ui.warn("running checks WITHOUT a sandbox (--unsafe-no-sandbox)")
        self.sandboxed = not problems

    def command(self, command: str, timeout: int = 600) -> tuple[int, str]:
        """(exit code, output) of a command in the working copy, without its absolute paths."""
        if self.sandboxed:
            rc, out = self.sandbox.run(command, self.repo, timeout, self.env)
        else:
            try:
                res = subprocess.run(command, shell=True, cwd=self.repo, env=dict(os.environ, **self.env),
                                     capture_output=True, text=True, errors="replace", timeout=timeout)
                out, rc = res.stdout + res.stderr, res.returncode
            except subprocess.TimeoutExpired as exc:
                out, rc = f"timed out after {exc.timeout}s", 124
        return rc, scrub(out, self.repo)

    def works(self) -> bool:
        """Does the problem's `working` command pass here?"""
        return self.command(self.spec["working"], WORKING_TIMEOUT)[0] == 0

    def check(self, check: dict) -> tuple[dict, str]:
        """(result, output) of one check."""
        start = time.monotonic()
        rc, text = self.command(check["run"], int(check.get("timeout", 600)))
        result = {"name": check["name"], "passed": rc == 0, "exit": rc,
                  "summary": _check_summary(text, check.get("kind", "")),
                  "seconds": round(time.monotonic() - start, 1), "sandboxed": self.sandboxed}
        if check.get("kind"):
            result["kind"] = check["kind"]
        if check.get("kind") == "milestone":
            result["free"] = int(check.get("free", 0))
        return result, text


def run_checks(rdir: Path, root: Path, info: dict, repo: Path | None = None, unsafe: bool = False,
               after: Checker | None = None) -> list[dict]:
    """Run the problem's checks in `repo` (default: the run's working copy); output goes to rdir/checks."""
    results = []
    (rdir / "checks").mkdir(parents=True, exist_ok=True)
    with Checker(root, info["problem"], repo or rdir / "repo", unsafe, after) as c:
        for check in c.spec.get("checks", []):
            slug = re.sub(r"[^a-z0-9]+", "-", check["name"].lower()).strip("-")
            with ui.Spinner(f"check: {check['name']}") as sp:
                result, text = c.check(check)
                if len(text) > CHECK_OUTPUT_LIMIT:
                    text = text[:CHECK_OUTPUT_LIMIT // 2] + "\n…\n" + text[-CHECK_OUTPUT_LIMIT // 2:]
                (rdir / "checks" / f"{slug}.txt").write_text(f"$ {check['run']}\n(exit {result['exit']})\n\n{text}")
                results.append({**result, "output": f"checks/{slug}.txt"})
                summary = ui.muted(result["summary"])
                if result["passed"]:
                    sp.update(text=f"check: {check['name']} {summary}")
                else:
                    sp.failed(f"check: {check['name']} failed (exit {result['exit']}) {summary}")
    return results


def score(rdir: Path, root: Path, info: dict, unsafe: bool = False) -> None:
    """Run the checks on the run's final state and set info["checks"].

    With a `working` command in problem.json and a final state that fails it, the newest copy
    that passes (snapshots.py) is checked instead. info["scored"] then says which:
    {"working": true} for the final state, {"working": false, "copy": 5400} for the copy from
    second 5400, {"working": false} when no state ever worked: the final one is checked then."""
    _, spec = load_problem(root, info["problem"])
    info.pop("scored", None)
    info.pop("early", None)
    if not spec.get("working"):
        info["checks"] = run_checks(rdir, root, info, unsafe=unsafe)
        return
    copies = snapshots.taken(rdir)
    with tempfile.TemporaryDirectory(prefix="bonsai-state-") as tmp:
        state = Path(tmp).resolve() / "state"
        chosen, info["scored"] = None, {"working": True}
        with Checker(root, info["problem"], rdir / "repo", unsafe) as final:
            with ui.Spinner("does the final state work") as sp:
                if final.works():
                    sp.update(text="the final state works")
                else:
                    info["scored"] = {"working": False}
                    sp.failed("the final state doesn't work")
        if not info["scored"]["working"]:
            for copy in reversed(copies):
                snapshots.restore(copy, state)
                with Checker(root, info["problem"], state, unsafe, after=final) as c:
                    if c.works():
                        chosen = copy
                        break
            if chosen:
                snapshots.restore(chosen, state)     # `working` may have left files behind
                info["scored"]["copy"] = snapshots.seconds(chosen)
                ui.warn(f"scoring the newest copy that works, from {ui.duration(snapshots.seconds(chosen))} "
                        "into the run")
            elif copies:
                ui.warn("no copy from the run works either: scoring the final state")
        info["checks"] = run_checks(rdir, root, info, repo=state if chosen else None, unsafe=unsafe,
                                    after=final)
        if copies and scoring.kind(info["checks"]) in ("milestone", "levels"):
            end = snapshots.seconds(chosen) if chosen else round(info.get("seconds") or snapshots.seconds(copies[-1]))
            progress(root, info, copies, state, end, final)
            if end > scoring.EARLY_SECS and scoring.allowed_longer(info):
                early(root, info, copies, state, final)


def early(root: Path, info: dict, copies: list[Path], state: Path, final: Checker) -> None:
    """info["early"]: the result after EARLY_SECS, from the newest copy until then that works.
    A run with that time limit would have been scored on it."""
    with ui.Spinner(f"the result after {ui.duration(scoring.EARLY_SECS)}") as sp:
        for copy in reversed([c for c in copies if snapshots.seconds(c) <= scoring.EARLY_SECS]):
            snapshots.restore(copy, state)
            with Checker(root, info["problem"], state, final.unsafe, after=final) as c:
                if c.works():
                    results = [c.check(check)[0] for check in c.spec["checks"] if check.get("kind")]
                    info["early"] = {"copy": snapshots.seconds(copy), "checks": results}
                    sp.update(text=f"after {ui.duration(scoring.EARLY_SECS)}: {scoring.text(results)}")
                    return


def progress_stretch(seconds: float) -> int:
    """How far apart the copies are that progress() looks at in a run of this length."""
    return max(PROGRESS_SECS, math.ceil(seconds / PROGRESS_COPIES))


def progress(root: Path, info: dict, copies: list[Path], state: Path, end: int, final: Checker) -> None:
    """When each milestone, or each level, was first reached: check["first"] = [[seconds, level], …]
    (level 1 for a milestone). It looks at the last copy of every progress_stretch and skips what
    was reached before, so a milestone may have been there a little earlier. `end`: when the
    scored state was made; `final`: the Checker that tried it."""
    _, spec = load_problem(root, info["problem"])
    stretch = progress_stretch(end)
    last = {snapshots.seconds(copy) // stretch: copy for copy in copies}     # the last one of each stretch
    results = {c["name"]: c for c in info["checks"]}
    first: dict[str, list] = {c["name"]: [] for c in spec["checks"] if c.get("kind")}

    def note(name: str, seconds: int, result: dict) -> None:
        got = scoring.level(result)[0] if result.get("kind") == "levels" else int(result["passed"])
        if got > max((level for _, level in first[name]), default=0):
            first[name].append([seconds, got])

    with ui.Spinner("when was each milestone reached") as sp:
        for i, copy in enumerate(last.values(), 1):
            sp.update(detail=f"copy {i} of {len(last)}")
            pending = [c for c in spec["checks"] if c.get("kind") and (c["kind"] == "levels" or not first[c["name"]])]
            if not pending:
                break
            snapshots.restore(copy, state)
            with Checker(root, info["problem"], state, final.unsafe, after=final) as c:
                for check in pending:
                    note(check["name"], snapshots.seconds(copy), c.check(check)[0])
    for name, reached in first.items():
        note(name, end, results[name])
        if reached:
            results[name]["first"] = sorted(reached)


def _check_summary(output: str, kind: str = "") -> str:
    """Pick a 'Tests failed: 2 / passed: 140'-style line out of a test run; for a check of
    kind "levels" its last 'level 5 of 8: …' line."""
    if kind == "levels":
        found = [line for line in output.splitlines() if scoring.LEVEL.match(line)]
        return ui.shorten(found[-1], 80) if found else ""
    lines = [l.strip() for l in output.splitlines() if l.strip()]
    # failures first: parson prints "Tests failed: 8" above "Tests passed: 467"
    for pattern in (r"(?i)\b[1-9]\d*\s+failed\b|\bfailed\b:?\s*[1-9]",
                    r"(?i)\d+\s+(passed|failed|tests?)\b|\b(passed|failed|tests?)\b:?\s*\d+",
                    r"^(FAIL|ERROR)\b"):
        for line in reversed(lines):
            if re.search(pattern, line):
                return ui.shorten(line, 80)
    return ui.shorten(lines[-1], 80) if lines else ""


def integrity_markers(root: Path, problem: str) -> list[str]:
    """Strings that only show up in a session if the agent reached outside its working copy
    towards the hidden checks, reference solutions or other runs."""
    runs = (root / "runs").resolve()
    pdir = problem_dir(root, problem).resolve()
    markers = {"reference.patch", str(runs), ui.home_path(runs), "evals/runs",
               str(pdir), ui.home_path(pdir), f"problems/{problem}", "evals/problems"}
    return sorted(m for m in markers if m)


def hidden_access(rdir: Path, root: Path, problem: str) -> list[dict]:
    """Tool calls whose input or output touches the hidden checks or other runs. The run's
    own working copy (`rdir/repo`, inside the runs folder) doesn't count: a single session
    works there and may name it by its absolute path, and a tool may name it by a relative
    one (Node: `Did you mean to import "../../s/bonsai/evals/runs/<this run>/repo/x.js"?`).
    The run is matched by the start of its id, the time and the machine, so an id it had
    before a problem or a model was renamed counts as its own too."""
    markers = integrity_markers(root, problem)
    repo = rdir / "repo"
    own = sorted({str(repo.resolve()), str(repo.absolute()), ui.home_path(repo.resolve()),
                  ui.home_path(repo.absolute())}, key=len, reverse=True)
    head = rdir.name.split(f"-{problem}-", 1)[0]
    own_relative = re.compile(r"[^\s\"'`]*runs/" + re.escape(head) + r"-[\w.-]+/repo")
    found = []
    for log in sorted((rdir / "logs").glob("iter-*.jsonl")):
        evs, _ = events.read_log(log)
        for ev in evs:
            if ev.get("type") != "tool_use":
                continue
            part = ev.get("part") or {}
            state = part.get("state") or {}
            text_in = json.dumps(state.get("input") or {}, ensure_ascii=False)
            text_out = str(state.get("output") or "")
            for where, text in (("input", text_in), ("output", text_out)):
                for path in own:
                    text = text.replace(path, "<repo>")
                text = own_relative.sub("<repo>", text)
                hit = next((m for m in markers if m in text), None)
                if hit:
                    detail, _ = events.tool_summary(part, "<repo>")
                    found.append({"session": log.stem, "tool": part.get("tool", "?"), "where": where,
                                  "marker": hit, "call": ui.shorten(ui.strip_ansi(detail), 140)})
                    break
    return found
