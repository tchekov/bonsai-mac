#!/usr/bin/env python3
"""Measures the codec: bytes per reading, and whether the rules in TASK.md are kept.

    python3 measure.py              the files in samples/
    python3 measure.py FILE...      any day files

It builds codec/, packs and unpacks every file and compares. It does not check rule 7.
"""
from __future__ import annotations

import datetime
import re
import resource
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

LEVELS = (12.0, 8.2, 4.6, 3.5, 2.6, 1.8, 1.4, 1.05)     # bytes per reading, at most
MAX_CODEC = 65_536                                      # bytes in codec/ after `make clean`
CALL_SECS = 10

HEADER = re.compile(r"GWLOG;G\d\d;(\d{4}-\d\d-\d\d)")
READING = re.compile(r"([01]\d|2[0-3]):[0-5]\d:[0-5]\d;S\d\d;\d{3};\d{4};[01];\d{7};[0-9a-f]{2};"
                     r"([+-]\d\d\.\d);(\d\.\d{3})")
TEMP_OFF, VOLT_OFF = 3, 20                              # in tenths of a degree and thousandths of a volt


def number(text: str) -> int:
    return int(text.replace(".", ""))


def invalid(lines: list[str]) -> tuple[int, str] | None:
    """(line number, what is wrong) of the first line that breaks the format of a day file."""
    head = HEADER.fullmatch(lines[0])
    try:
        ok = head is not None and 2000 <= datetime.date.fromisoformat(head.group(1)).year <= 2099
    except ValueError:
        ok = False
    if not ok:
        return 1, "not a valid header"
    if len(lines) > 4001:
        return 4002, "more than 4,000 readings"
    before = ""
    for n, line in enumerate(lines[1:], 2):
        m = READING.fullmatch(line)
        if not m or m.group(2) == "-00.0" or not -400 <= number(m.group(2)) <= 600:
            return n, "not a valid reading"
        if line[:8] < before:
            return n, "earlier than the line before"
        before = line[:8]
    return None


def split(data: bytes) -> list[str] | None:
    """The lines of a day file; None if it isn't ASCII or doesn't end with a newline."""
    if not data.endswith(b"\n") or not data.isascii():
        return None
    return data.decode("ascii")[:-1].split("\n")


def broken_rule(original: bytes, unpacked: bytes) -> str:
    """The first of rules 2 to 4 that the unpacked file breaks, with its line ('' if none)."""
    want, got = split(original), split(unpacked)
    if got is None:
        return "rule 2: not ASCII text that ends with a newline"
    if len(got) != len(want):
        return f"rule 2: {len(got) - 1} readings instead of {len(want) - 1}"
    if got[0] != want[0]:
        return "rule 2, line 1: another header"
    wrong = invalid(got)
    if wrong:
        return f"rule 2, line {wrong[0]}: {wrong[1]}"
    for n, (a, b) in enumerate(zip(want[1:], got[1:]), 2):
        a, b = a.split(";"), b.split(";")
        if a[:7] != b[:7]:
            field = next(i for i in range(7) if a[i] != b[i])
            return f"rule 3, line {n}: field {field + 1} is {b[field]} instead of {a[field]}"
        for name, i, most in (("temp", 7, TEMP_OFF), ("volt", 8, VOLT_OFF)):
            if abs(number(a[i]) - number(b[i])) > most:
                return f"rule 4, line {n}: {name} is {b[i]}, too far from {a[i]}"
    return ""


def build(folder: Path) -> str:
    """Build folder/codec in place; what went wrong, or ''."""
    if not (folder / "codec").is_dir():
        return "there is no folder codec/"
    clean(folder)
    size = sum(p.stat().st_size for p in (folder / "codec").rglob("*") if p.is_file())
    if size > MAX_CODEC:
        return f"rule 8: the files in codec/ have {size:,} bytes, more than {MAX_CODEC:,}"
    try:
        res = subprocess.run(["make", "-C", "codec"], cwd=folder, capture_output=True, text=True, errors="replace",
                             timeout=120)
    except subprocess.TimeoutExpired:
        return "rule 8: make takes more than 2 minutes"
    if res.returncode != 0 or not (folder / "codec" / "codec").is_file():
        return f"rule 8: make -C codec doesn't build codec/codec\n{res.stdout}{res.stderr}".rstrip()
    return ""


def clean(folder: Path) -> None:
    try:
        subprocess.run(["make", "-C", "codec", "clean"], cwd=folder, capture_output=True, timeout=60)
    except subprocess.TimeoutExpired:
        pass
    (folder / "codec" / "codec").unlink(missing_ok=True)


def call(folder: Path, what: str, source: Path, dest: Path) -> tuple[str, float]:
    """(what went wrong or '', CPU seconds) of `codec/codec pack|unpack source dest`."""
    before = resource.getrusage(resource.RUSAGE_CHILDREN)
    try:
        res = subprocess.run(["codec/codec", what, str(source), str(dest)], cwd=folder, stdin=subprocess.DEVNULL,
                             stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, timeout=CALL_SECS)
        said = res.stderr.decode("utf-8", "replace").strip()[-200:]
        problem = f"rule 1: {what} ends with exit code {res.returncode} {said}".rstrip() if res.returncode else ""
    except subprocess.TimeoutExpired:
        problem = f"rule 9: {what} takes more than {CALL_SECS} seconds"
    after = resource.getrusage(resource.RUSAGE_CHILDREN)
    if not problem and not dest.is_file():
        problem = f"rule 1: {what} wrote no file"
    return problem, after.ru_utime + after.ru_stime - before.ru_utime - before.ru_stime


def level(total: int, readings: int) -> int:
    """The level of `total` packed bytes for so many readings, in whole numbers."""
    return sum(1 for most in LEVELS if total * 100 <= round(most * 100) * readings)


def main(argv: list[str]) -> int:
    here = Path(__file__).resolve().parent
    paths = [Path(p) for p in argv] or sorted((here / "samples").glob("*.txt"))
    problem = build(here)
    if problem:
        print(problem)
        return 1
    total = readings = broken = 0
    print(f"{'file':28} readings   packed  per reading   CPU s: pack  unpack")
    with tempfile.TemporaryDirectory() as name:
        tmp = Path(name)
        for path in paths:
            original = path.read_bytes()
            lines = split(original)
            wrong = invalid(lines) if lines else (1, "not ASCII text that ends with a newline")
            if wrong:
                print(f"{path.name:28} not a valid day file, line {wrong[0]}: {wrong[1]}")
                return 1
            shutil.copyfile(path, tmp / "in")
            problem, pack_secs = call(here, "pack", tmp / "in", tmp / "packed")
            unpack_secs = 0.0
            if not problem:
                problem, _ = call(here, "pack", tmp / "in", tmp / "again")
                if not problem and (tmp / "again").read_bytes() != (tmp / "packed").read_bytes():
                    problem = "rule 6: packed twice, two different files"
            if not problem:
                problem, unpack_secs = call(here, "unpack", tmp / "packed", tmp / "out")
            if not problem:
                problem = broken_rule(original, (tmp / "out").read_bytes())
            n = len(lines) - 1
            size = len(original) if problem else (tmp / "packed").stat().st_size
            for old in tmp.iterdir():
                old.unlink()
            total, readings, broken = total + size, readings + n, broken + bool(problem)
            each = f"{size / n:11.3f}" if n else " " * 11
            print(f"{path.name:28} {n:8,} {size:8,}  {each}   {pack_secs:11.2f} {unpack_secs:7.2f}  {problem or 'ok'}")
    if broken:
        print(f"{broken} of {len(paths)} files break a rule and count with their original size")
    if readings:
        print(f"{total / readings:.3f} bytes per reading: level {level(total, readings)} of {len(LEVELS)}, without the 10 test files")
    return 1 if broken else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
