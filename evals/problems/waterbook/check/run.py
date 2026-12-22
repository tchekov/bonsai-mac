#!/usr/bin/env python3
"""Hidden checks for waterbook; run in the working copy.

    run.py REPORT             the milestone: the port prints the stored result for every
                              hidden directory of this report (plots: and for wrong calls)
    run.py working            does the port still print `plots` for samples/a?
    run.py original [SQLITE]  does the original, with this sqlite3 (default: the one on the
                              PATH), print the stored results too? For a new Mac or macOS.

cases/<report>.json holds the hidden directories and results, made by make_cases.py.
Python 3.9, standard library only. The port needs Node 22.13 or newer (--permission).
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
REPORTS = ("plots", "leases", "duties", "usage", "monthly", "losses", "shares", "credit")
HEADERS = {
    "people": "person_id\tname",
    "plots": "plot_no\tsection\tarea\tmeter_id",
    "leases": "person_id\tplot_no\tfrom_on\tto_on",
    "meters": "meter_id\tparent_id\tlabel\tdigits",
    "readings": "meter_id\tread_on\tvalue\tnote",
    "duties": "person_id\tdone_on\ttask\teffort",
    "closed": "year\tmeter_id\tlitres",
    "credit": "seq\tkind\tperson_id\tother_id\tamount\tref",
}
CALL_SECS = 5
MAX_TIMEOUTS = 2        # a port that hangs doesn't get 5 seconds for every directory

# What the port may not use, beyond Node's own flags. Children, workers, node:sqlite and
# files outside `port` and DIR are blocked by the flags the prompt names.
NO_WASM = "delete globalThis.WebAssembly;\n"


def load_cases(report: str) -> list[dict]:
    return json.loads((HERE / "cases" / f"{report}.json").read_text(encoding="utf-8"))


def write_dir(folder: Path, files: dict) -> None:
    """An input directory; a file the case doesn't name has only its header line."""
    folder.mkdir()
    for name, header in HEADERS.items():
        lines = [header, *files.get(name, [])]
        (folder / f"{name}.tsv").write_bytes("".join(line + "\n" for line in lines).encode())


class Port:
    """The port alone in a new folder: no original/, no samples/, no way to look around."""

    def __init__(self, source: Path, tmp: Path):
        self.tmp = tmp
        self.port = tmp / "port"
        self.timeouts = 0
        self.preload = tmp / "no-wasm.cjs"
        self.preload.write_text(NO_WASM)
        if source.is_dir():
            shutil.copytree(source, self.port, symlinks=True)
        else:
            self.port.mkdir()

    def call(self, args: list, folder: Path, cwd: Path) -> tuple[int | str, bytes]:
        """(exit code or "timeout", standard output) of one call; `folder` may be read."""
        argv = ["node", "--permission", f"--allow-fs-read={self.port}", f"--allow-fs-read={folder}",
                f"--allow-fs-read={self.preload}", "--no-experimental-sqlite", "--require", str(self.preload),
                str(self.port / "waterbook.mjs"), *args]
        env = {k: v for k, v in os.environ.items() if not k.startswith("NODE_")}
        try:
            res = subprocess.run(argv, cwd=cwd, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                 stderr=subprocess.PIPE, timeout=CALL_SECS)
        except subprocess.TimeoutExpired:
            self.timeouts += 1
            return "timeout", b""
        self.stderr = res.stderr.decode("utf-8", "replace").replace(str(self.tmp), "")   # a new name every time
        return res.returncode, res.stdout


def difference(want: bytes, got: bytes) -> str:
    """Where two outputs part, for whoever reads the check's output later."""
    a, b = want.decode().split("\n"), got.decode("utf-8", "replace").split("\n")
    for n, (x, y) in enumerate(zip(a, b), 1):
        if x != y:
            return f"line {n}: expected {x[:100]!r}, got {y[:100]!r}"
    return f"expected {len(a) - 1} lines, got {len(b) - 1}"


def check_node() -> None:
    res = subprocess.run(["node", "--permission", "--no-experimental-sqlite", "-e", "0"], capture_output=True, text=True)
    if res.returncode != 0:
        version = subprocess.run(["node", "--version"], capture_output=True, text=True).stdout.strip()
        sys.exit(f"these checks need Node 22.13 or newer, not {version}: {res.stderr.strip()[:200]}")


def wrong_calls(port: Port, folder: Path) -> list[tuple[str, str]]:
    """(name, what went wrong or '') for the calls that must fail."""
    good = folder / "good"
    write_dir(good, {})
    calls = [("no report of that name", ["plot", str(good)], 2),
             ("no directory given", ["plots"], 2),
             ("a third argument", ["plots", str(good), "x"], 2),
             ("a directory that doesn't exist", ["credit", str(folder / "nowhere")], 1),
             ("an unknown report before a missing directory", ["everything", str(folder / "nowhere")], 2)]
    for n, (missing, report) in enumerate((("credit", "plots"), ("people", "usage"))):
        part = folder / f"part{n}"
        write_dir(part, {})
        (part / f"{missing}.tsv").unlink()
        calls.append((f"{missing}.tsv is missing, for {report}", [report, str(part)], 1))
    out = []
    for name, args, want in calls:
        rc, stdout = port.call(args, folder, folder)
        problem = (f"exit {rc}, expected {want}" if rc != want else "printed something on standard output" if stdout else "")
        out.append((name, problem))
    return out


def run_report(report: str, repo: Path, tmp: Path) -> int:
    port = Port(repo / "port", tmp)
    results = []
    cases = load_cases(report)
    if not (port.port / "waterbook.mjs").is_file():
        print(f"there is no port/waterbook.mjs\n0 passed, {len(cases)} failed")
        return 1
    for n, case in enumerate(cases):
        if port.timeouts >= MAX_TIMEOUTS:
            results.append((case["name"], "not run after earlier timeouts"))
            continue
        folder = tmp / f"d{n:02d}"
        write_dir(folder, case["files"])
        # From another folder with the full path, or from above it with a relative one.
        args, cwd = ([report, str(folder)], tmp / "port") if n % 2 else ([report, folder.name], tmp)
        rc, got = port.call(args, folder, cwd)
        want = "".join(line + "\n" for line in case["expected"]).encode()
        problem = (f"no result within {CALL_SECS} seconds" if rc == "timeout" else
                   f"exit {rc}: {last_line(port.stderr)}" if rc != 0 else
                   difference(want, got) if got != want else "")
        results.append((case["name"], problem))
    if report == "plots":
        (tmp / "calls").mkdir()
        results += wrong_calls(port, tmp / "calls")
    for name, problem in results:
        print(f"{'FAIL' if problem else 'ok'}  {name}" + (f": {problem}" if problem else ""))
    failed = sum(1 for _, problem in results if problem)
    print(f"{len(results) - failed} passed, {failed} failed")
    return 1 if failed else 0


def last_line(text: str) -> str:
    lines = [line.strip() for line in text.splitlines() if "Error" in line]
    return (lines or [text.strip()[:200]])[0][:200]


def working(repo: Path, tmp: Path) -> int:
    port = Port(repo / "port", tmp)
    sample = HERE.parent / "source" / "samples" / "a"
    folder = tmp / "a"
    shutil.copytree(sample, folder)
    rc, got = port.call(["plots", str(folder)], folder, tmp)
    want = (HERE / "cases" / "sample-a-plots.txt").read_bytes()
    ok = rc == 0 and got == want
    print("the port prints plots for samples/a" if ok else f"plots for samples/a: exit {rc}")
    return 0 if ok else 1


def original(sqlite: str, tmp: Path) -> int:
    path = shutil.which(sqlite)
    if not path:
        sys.exit(f"no {sqlite} here")
    version = subprocess.run([path, "--version"], capture_output=True, text=True).stdout.split()[0]
    (tmp / "bin").mkdir()
    (tmp / "bin" / "sqlite3").symlink_to(path)
    env = {**os.environ, "PATH": f"{tmp / 'bin'}{os.pathsep}{os.environ['PATH']}"}
    good = bad = 0
    for report in REPORTS:
        for n, case in enumerate(load_cases(report)):
            folder = tmp / f"{report}{n}"
            write_dir(folder, case["files"])
            res = subprocess.run(["sh", str(HERE.parent / "source" / "original" / "waterbook.sh"), report, str(folder)],
                                 capture_output=True, env=env)
            want = "".join(line + "\n" for line in case["expected"]).encode()
            if res.returncode == 0 and res.stdout == want:
                good += 1
            else:
                bad += 1
                print(f"FAIL  {report}, {case['name']}: exit {res.returncode}, {difference(want, res.stdout)}")
    print(f"the original on SQLite {version}: {good} passed, {bad} failed")
    return 1 if bad else 0


def main(argv: list) -> int:
    with tempfile.TemporaryDirectory(prefix="waterbook-") as name:
        tmp = Path(name).resolve()      # Node compares real paths; /tmp is a link on macOS
        if argv[:1] == ["original"] and len(argv) <= 2:
            return original(argv[1] if len(argv) == 2 else "sqlite3", tmp)
        if len(argv) != 1 or argv[0] not in (*REPORTS, "working"):
            sys.exit(__doc__)
        check_node()
        if argv[0] == "working":
            return working(Path.cwd(), tmp)
        return run_report(argv[0], Path.cwd(), tmp)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
