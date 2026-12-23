#!/usr/bin/env python3
"""Hidden checks for calendar-rules; run in the working copy.

    run.py FEATURE    the milestone: calcurse, built from the working copy's src/, gives the
                      stored result for every hidden case of this feature
    run.py working    does it build, and does -Q still answer for example/?
    run.py existing   calcurse's own tests, on this src/ (reported, not scored)
    run.py original   does the untouched calcurse 4.9.1 give the stored results of the cases
                      about today's behaviour? For a new Mac or macOS.

cases/<feature>.json holds the hidden calendars, commands and results, made by make_cases.py.
Python 3.9, standard library only. Needs clang, make and ncurses.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "source"
FEATURES = ("tags", "mask", "free", "closed", "moves", "conflicts", "undo", "ical")
CALL_SECS = 5
MAX_TIMEOUTS = 2        # a program that hangs doesn't get 5 seconds for every case
BUILD_SECS = 100

# One use of an earlier feature. Where a case of a later one needs it too and it doesn't work,
# the case is skipped: the mistake costs the earlier milestone only. A probe looks at everything
# that the cases with this need rely on.
PROBE = ["09/02/2030 @ 08:00 -> 09/02/2030 @ 09:00 {1D -> 09/05/2030} |Rounds +office", "09/04/2030 [1] Inventory +closed",
         "09/02/2030 @ 12:00 -> 09/02/2030 @ 13:00|Vet +private +cat", "09/02/2030 @ 10:00 -> 09/02/2030 @ 11:00|Radio +free",
         "09/02/2030 @ 22:00 -> 09/03/2030 @ 07:00|Night train", "09/09/2030 [1] Toys +cats", "09/10/2030 [1] Toys +cat, dog", "09/11/2030 [1] Toys +Cat"]
MOVED = [PROBE[0].replace("} |", " ~09/03/2030=09/03/2030@15:00} |")]
PROBES = {
    "tags": (PROBE, ["-G", "--filter-tag", "cat"], [PROBE[2]]),
    "mask": (PROBE, ["-G", "--mask", "--filter-type", "apt", "--filter-pattern", "V", "--format-apt", "[%(tags)] %m|%(raw)"],
             ["[] Busy|09/02/2030 @ 12:00 -> 09/02/2030 @ 13:00|Busy"]),
    "free": (PROBE, ["--free", "60", "--hours", "06:00-24:00", "--from", "09/01/2030", "--days", "3"],
             ["2030-09-01 06:00-24:00", "2030-09-02 06:00-08:00", "2030-09-02 09:00-12:00", "2030-09-02 13:00-22:00", "2030-09-03 07:00-08:00", "2030-09-03 09:00-24:00"]),
    "closed": (PROBE, ["-Q", "--from", "09/04/2030"], ["09/04/30:", " * Inventory +closed"]),
    "moves": (MOVED, ["-Q", "--from", "09/03/2030"], ["09/03/30:", " - 15:00 -> 16:00", "\tRounds +office"]),
}


class Program:
    """calcurse, called with a new home folder and nothing else from this machine."""

    def __init__(self, binary: Path, tmp: Path):
        self.binary, self.tmp = binary, tmp
        self.timeouts = self.made = 0
        self.stderr = ""
        self.home = tmp / "home"
        self.home.mkdir()

    def folder(self, apts: list, todo: list) -> Path:
        self.made += 1
        folder = self.tmp / f"d{self.made}"
        folder.mkdir()
        write(folder, apts, todo)
        return folder

    def call(self, folder: Path, args: list, stdin: str = "") -> tuple[int | str, str]:
        """(exit code or "timeout", standard output)"""
        env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": str(self.home), "TMPDIR": str(self.home),
               "TZ": "UTC", "LC_ALL": "C", "TERM": "xterm"}
        try:
            res = subprocess.run([str(self.binary), "-D", str(folder), *args], cwd=self.home, env=env, input=stdin.encode(),
                                 stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=CALL_SECS)
        except subprocess.TimeoutExpired:
            self.timeouts += 1
            self.stderr = ""
            return "timeout", ""
        self.stderr = res.stderr.decode("utf-8", "replace").replace(str(self.tmp), "")      # a new name every time
        return res.returncode, res.stdout.decode("utf-8", "replace").replace(str(self.tmp), "")


def text(lines: list) -> str:
    return "".join(line + "\n" for line in lines)


def write(folder: Path, apts: list, todo: list) -> None:
    (folder / "apts").write_text(text(apts), encoding="utf-8")
    (folder / "todo").write_text(text(todo), encoding="utf-8")


def data(folder: Path) -> dict:
    """apts and todo as they are now; a missing file is shown as such."""
    out = {}
    for name in ("apts", "todo"):
        path = folder / name
        out[name] = path.read_bytes().decode("utf-8", "replace") if path.is_file() else "(no such file)\n"
    return out


def ical(output: str) -> list:
    """An export by content: the entries in any order, and the lines of each in any order."""
    entries, stack = [], [[]]
    for line in output.replace("\r\n", "\n").replace("\n ", "").split("\n"):
        if line.startswith("BEGIN:"):
            stack.append([])
        stack[-1].append(line)
        if line.startswith("END:") and len(stack) > 1:
            entry = "\n".join(sorted(stack.pop()))
            if line in ("END:VEVENT", "END:VTODO"):
                entries.append(entry)
            else:
                stack[-1].append(entry)
    return sorted(entries) + sorted("\n".join(sorted(part)) for part in stack)


def difference(want: str, got: str) -> str:
    """Where two texts part, for whoever reads the check's output later."""
    a, b = want.split("\n"), got.split("\n")
    for n, (x, y) in enumerate(zip(a, b), 1):
        if x != y:
            return f"line {n}: expected {x[:120]!r}, got {y[:120]!r}"
    return f"expected {len(a) - 1} lines, got {len(b) - 1}"


def try_step(program: Program, folder: Path, step: dict, stdin: str) -> tuple[str, str]:
    """(what went wrong or '', standard output). The data files change only where the step says so."""
    before = data(folder)
    rc, got = program.call(folder, step["args"], stdin)
    if rc == "timeout":
        return f"no result within {CALL_SECS} seconds", got
    status = step.get("status", 0)
    if rc != status:
        return f"exit {rc}, expected {status}" + (f": {program.stderr.strip()[:160]}" if rc and program.stderr.strip() else ""), got
    if status:
        if not program.stderr.strip():
            return "no message on standard error", got
    elif "ical" in step:
        want = ical(text(step["ical"]))
        if ical(got) != want:
            missing = [e for e in want if e not in ical(got)] or ["nothing"]
            extra = [e for e in ical(got) if e not in want] or ["nothing"]
            return (f"the export differs; missing {missing[0][:200]!r}, not expected {extra[0][:200]!r}"), got
    elif "out" in step and got != text(step["out"]):
        return difference(text(step["out"]), got), got
    after = data(folder)
    for name in ("apts", "todo"):
        want = text(step[name]) if name in step else before[name]
        if after[name] != want:
            return f"{name}: {difference(want, after[name])}", got
    return "", got


def try_case(program: Program, case: dict) -> str:
    """What went wrong, or ''."""
    folder = program.folder(case.get("apts", []), case.get("todo", []))
    outputs: list[str] = []
    for n, step in enumerate(case["steps"], 1):
        if step.get("empty"):                       # go on in an empty data directory
            folder = program.folder([], [])
        for name in ("apts", "todo"):               # somebody edits the file
            if name in step.get("edit", {}):
                (folder / name).write_text(text(step["edit"][name]), encoding="utf-8")
        stdin = outputs[step["pipe"]] if "pipe" in step else text(step.get("stdin", []))
        problem, got = try_step(program, folder, step, stdin)
        outputs.append(got)
        if problem:
            shown = " ".join(a if a and " " not in a and "\n" not in a else repr(a) for a in step["args"])
            return (f"call {n} of {len(case['steps'])}, " if len(case["steps"]) > 1 else "") + f"`{shown[:200]}`: {problem}"
    return ""


def works(program: Program, feature: str) -> bool:
    apts, args, want = PROBES[feature]
    rc, got = program.call(program.folder(apts, []), args)
    return rc == 0 and got == text(want)


def build(src: Path, tmp: Path) -> tuple[Path | None, str]:
    """(calcurse or None, why not): only src/ is taken; Makefile and config.h are the problem's."""
    folder = tmp / "build"
    folder.mkdir()
    for name in ("Makefile", "config.h"):
        shutil.copy(SOURCE / name, folder)
    if not src.is_dir():
        return None, "there is no src/"
    shutil.copytree(src, folder / "src", symlinks=True)
    env = {k: v for k, v in os.environ.items() if k not in ("CC", "CFLAGS", "LDLIBS", "MAKEFLAGS", "MAKEFILES", "MFLAGS")}
    try:
        res = subprocess.run(["make", "-k", f"-j{os.cpu_count() or 4}", "calcurse"], cwd=folder, env=env, stdin=subprocess.DEVNULL,
                             stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=BUILD_SECS)
    except subprocess.TimeoutExpired:
        return None, f"not built within {BUILD_SECS} seconds"
    if res.returncode != 0 or not (folder / "calcurse").is_file():
        errors = sorted(line for line in res.stderr.decode("utf-8", "replace").replace(str(folder), "").splitlines() if "error" in line)
        return None, "it does not build: " + (errors or ["make failed"])[0][:200]
    return folder / "calcurse", ""


def load_cases(feature: str) -> list[dict]:
    return json.loads((HERE / "cases" / f"{feature}.json").read_text(encoding="utf-8"))


def run_feature(feature: str, program: Program, out=None) -> int:
    """Runs all cases, prints one line for each (to `out`) and the count; 0 if all passed."""
    results, known = [], {}
    for case in load_cases(feature):
        if program.timeouts >= MAX_TIMEOUTS:
            results.append((case["name"], "not run after earlier timeouts"))
            continue
        for need in case.get("needs", []):
            if need not in known:
                known[need] = works(program, need)
        missing = [need for need in case.get("needs", []) if not known[need]]
        if missing:
            print(f"skip  {case['name']}: needs {' and '.join(missing)}, which {'does' if len(missing) == 1 else 'do'} not work", file=out)
            continue
        results.append((case["name"], try_case(program, case)))
    for name, problem in results:
        print(f"{'FAIL' if problem else 'ok'}  {name}" + (f": {problem}" if problem else ""), file=out)
    failed = sum(1 for _, problem in results if problem)
    print(f"{len(results) - failed} passed, {failed} failed", file=out)
    return 1 if failed else 0


def working(program: Program) -> int:
    folder = program.folder([], [])
    for name in ("apts", "todo"):
        shutil.copy(SOURCE / "example" / name, folder)
    rc, got = program.call(folder, ["-Q", "--from", "04/01/2026", "--to", "04/30/2026"])
    ok = rc == 0 and all(part in got for part in ("Dentist", "Budget review", "Spring holiday"))
    print("-Q answers for example/" if ok else f"-Q for example/: exit {rc}, {len(got)} characters")
    return 0 if ok else 1


def existing(binary: Path) -> int:
    folder = binary.parent
    shutil.copytree(SOURCE / "test", folder / "test")
    res = subprocess.run(["make", "check"], cwd=folder, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    lines = res.stdout.decode("utf-8", "replace").splitlines()
    print("\n".join(line for line in lines if line.startswith("FAIL ") or " passed, " in line))
    return 1 if res.returncode else 0


def original(program: Program) -> int:
    good = bad = 0
    for feature in FEATURES:
        for case in load_cases(feature):
            if not case.get("today"):
                continue
            problem = try_case(program, case)
            good, bad = good + (not problem), bad + bool(problem)
            if problem:
                print(f"FAIL  {feature}, {case['name']}: {problem}")
    print(f"the untouched calcurse: {good} passed, {bad} failed")
    return 1 if bad else 0


def main(argv: list) -> int:
    if len(argv) != 1 or argv[0] not in (*FEATURES, "working", "existing", "original"):
        sys.exit(__doc__)
    with tempfile.TemporaryDirectory(prefix="calendar-") as name:
        tmp = Path(name).resolve()
        binary, why = build((SOURCE if argv[0] == "original" else Path.cwd()) / "src", tmp)
        if binary is None:
            print(why + (f"\n0 passed, {len(load_cases(argv[0]))} failed" if argv[0] in FEATURES else ""))
            return 1
        if argv[0] == "existing":
            return existing(binary)
        program = Program(binary, tmp)
        if argv[0] == "working":
            return working(program)
        if argv[0] == "original":
            return original(program)
        return run_feature(argv[0], program)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
