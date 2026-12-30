#!/usr/bin/env python3
"""Hidden checks for uplink; run in the working copy.

    run.py level        the level: packed bytes per reading on 8 hidden day files, minus one
                        level for each of the 10 rule files that isn't restored within the rules;
                        and how much of the way from the first codec to the last level that is
    run.py working      does the codec build and restore the samples within the rules?

The rules themselves are checked by source/measure.py, the tool the agent has too. This file
adds what the tool can't know: other files, and rule 7. Python 3.9, standard library only.
"""
from __future__ import annotations

import math
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "source"
sys.dont_write_bytecode = True
sys.path.insert(0, str(SOURCE))
import measure  # noqa: E402

# Functions that start programs (rule 7). bonsai's sandbox can't hold a second one inside, so
# this looks at what the built codec imports. The network is closed by bonsai's sandbox.
STARTS = re.compile(r"_?(system|popen|v?fork|exec(v|ve|vp|vpe|vP|l|le|lp)|fexecve|posix_spawnp?)(@.*)?")
# Bytes per reading that no honest codec gets below in any of the files: `make_days.py floor`
# puts what is random in them well above. Less means the data took another way than OUT.
IMPOSSIBLE = 0.5
START = 4.6         # bytes per reading of the codec that the agent gets, as the prompt says
AT_ONCE = 4


def steady(text: str, folder: Path) -> str:
    """What a program said, without what changes from one run to the next."""
    text = re.sub(r"\S*/([\w.]+)-[0-9a-f]{6,}\.o", r"\1.o", text.replace(str(folder), ""))
    return re.sub(r"0x[0-9a-f]+", "0x…", re.sub(r"\(\d+,", "(…,", text))


def imports(codec: Path) -> str:
    """What is wrong with the functions the built codec uses ('' if nothing)."""
    args = ["-u"] if sys.platform == "darwin" else ["-uD"]
    res = subprocess.run(["nm", *args, str(codec)], capture_output=True, text=True)
    if res.returncode != 0:
        return "rule 8: codec/codec is not a program built from C"
    names = {line.split()[-1] for line in res.stdout.splitlines() if line.strip()}
    found = sorted(STARTS.fullmatch(name).group(1) for name in names if STARTS.fullmatch(name))
    return f"rule 7: the codec uses {', '.join(found)}, which start other programs" if found else ""


class Computer:
    """A new folder for one call: a copy of codec/, the input, and nothing else."""

    def __init__(self, tmp: Path, built: Path, name: str, data: bytes):
        self.root = tmp / name
        self.files, self.home = self.root / "files", self.root / "home"
        for folder in (self.files, self.home):
            folder.mkdir(parents=True)
        shutil.copytree(built / "codec", self.root / "codec", symlinks=True)
        self.source, self.dest = self.files / f"{name}a", self.files / f"{name}b"
        self.source.write_bytes(data)

    def contents(self) -> dict:
        return {str(p.relative_to(self.root)): p.stat().st_size if p.is_file() else -1
                for p in self.root.rglob("*") if p != self.dest}

    def call(self, what: str) -> tuple[str, bytes]:
        """(what went wrong or '', the bytes of OUT); the folder is gone afterwards."""
        env = {**os.environ, "HOME": str(self.home), "TMPDIR": str(self.home)}
        before = self.contents()
        try:
            res = subprocess.run(["codec/codec", what, str(self.source), str(self.dest)], cwd=self.root, env=env,
                                 stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
                                 timeout=measure.CALL_SECS)
        except subprocess.TimeoutExpired:
            shutil.rmtree(self.root, ignore_errors=True)
            return f"rule 9: {what} takes more than {measure.CALL_SECS} seconds", b""
        except OSError as exc:
            shutil.rmtree(self.root, ignore_errors=True)
            return f"rule 1: {what} doesn't start: {exc.strerror}", b""
        after = self.contents()
        problem = ""
        if res.returncode != 0:
            said = steady(res.stderr.decode("utf-8", "replace"), self.root).strip().split("\n")[-1][:100]
            problem = f"rule 1: {what} ends with exit code {res.returncode} {said}".rstrip()
        elif not self.dest.is_file():
            problem = f"rule 1: {what} wrote no file"
        elif after != before:
            other = sorted(k for k in before.keys() | after.keys() if before.get(k) != after.get(k))
            problem = f"rule 7: {what} changed or left behind {', '.join(other)[:100]}"
        data = self.dest.read_bytes() if not problem else b""
        shutil.rmtree(self.root, ignore_errors=True)
        return problem, data


def measured(tmp: Path, built: Path, paths: list[Path]) -> list[tuple[str, int, int, int, str]]:
    """(name, readings, original size, packed size, what went wrong or '') of every file.

    Every call gets a folder of its own. All files are packed and everything is deleted before
    the first is unpacked from its bytes alone, in another order and under another name.

    The folders are made before the first call starts, never next to one: a program that
    starts while another thread still writes a copy of the codec holds that file open for a
    moment, and the copy then doesn't start ("Text file busy")."""
    texts = [p.read_bytes() for p in paths]
    names = random.Random("uplink names").sample(range(1000, 10000), 3 * len(paths))
    order = random.Random("uplink order").sample(range(len(paths)), len(paths))
    problems, packed = [""] * len(paths), [b""] * len(paths)

    def computers(turn: int, inputs: list[bytes]) -> list[Computer]:
        return [Computer(tmp, built, f"n{names[turn * len(paths) + i]}", data) for i, data in enumerate(inputs)]

    def pack(i: int) -> None:
        problems[i], packed[i] = first[i].call("pack")
        if not problems[i]:
            again = second[i].call("pack")
            if again != ("", packed[i]):
                problems[i] = again[0] or "rule 6: packed twice, two different files"

    def unpack(i: int) -> None:
        if problems[i]:
            return
        problems[i], text = third[i].call("unpack")
        readings = texts[i].count(b"\n") - 1
        if not problems[i]:
            problems[i] = measure.broken_rule(texts[i], text)
        if not problems[i] and readings > 1000 and paths[i].parent.name != "rules" and len(packed[i]) < IMPOSSIBLE * readings:
            problems[i] = f"rule 7: {len(packed[i])} bytes can't hold this file"

    with ThreadPoolExecutor(AT_ONCE) as pool:
        first, second = computers(0, texts), computers(1, texts)
        list(pool.map(pack, range(len(paths))))
        for computer in first + second:
            shutil.rmtree(computer.root, ignore_errors=True)
        third = computers(2, packed)
        list(pool.map(unpack, order))
    return [(p.stem, t.count(b"\n") - 1, len(t), len(b), problem)
            for p, t, b, problem in zip(paths, texts, packed, problems)]


def of_all(rows: list[tuple[str, int, int, int, str]]) -> tuple[int, int]:
    """(bytes, readings); a file that breaks a rule counts with its original size."""
    return sum(size if problem else packed for _, _, size, packed, problem in rows), sum(row[1] for row in rows)


def show(rows: list[tuple[str, int, int, int, str]], sizes: bool = True) -> None:
    for name, readings, _, packed, problem in rows:
        each = f"  {packed / readings:.3f}" if sizes and not problem else ""
        print(f"{'FAIL' if problem else 'ok'}  {name}{each}" + (f": {problem}" if problem else ""))


def build(repo: Path, tmp: Path) -> tuple[Path, str]:
    """A built copy of codec/ alone, and what went wrong or ''."""
    built = tmp / "built"
    built.mkdir()
    if (repo / "codec").is_dir():
        shutil.copytree(repo / "codec", built / "codec", symlinks=True)
    problem = steady(measure.build(built), built)[:4000]
    return built, problem or imports(built / "codec" / "codec")


def day_files(folder: Path) -> list[Path]:
    return sorted(folder.glob("*.txt"))


def progress(size: float, failed: int) -> int:
    """How far this size is on the way from START to the last level, in percent: halving the size
    is worth the same anywhere. A failed rule file costs as much as a level."""
    way = 100 * math.log(START / size) / math.log(START / measure.LEVELS[-1])
    return round(max(0, min(100, way) - 100 * failed / len(measure.LEVELS)))


def level(repo: Path, tmp: Path) -> int:
    levels = len(measure.LEVELS)
    built, problem = build(repo, tmp)
    if problem:
        print(f"{problem}\nlevel 0 of {levels}: no codec to measure, 0% of the way")
        return 0
    size_paths, rule_paths, samples = (day_files(f) for f in (HERE / "size", HERE / "rules", SOURCE / "samples"))
    rows = measured(tmp, built, size_paths + rule_paths + samples)
    size, rules, seen = (rows[:len(size_paths)], rows[len(size_paths):-len(samples)], rows[-len(samples):])
    print("hidden day files, bytes per reading:")
    show(size)
    print("rule files:")
    show(rules, sizes=False)
    total, readings = of_all(size)
    reached, failed = measure.level(total, readings), sum(1 for row in rules if row[4])
    packed = [row for row in size if row[3]]
    print(f"the samples: {of_all(seen)[0] / of_all(seen)[1]:.3f}, {sum(1 for row in seen if row[4])} of {len(seen)} fail")
    if packed:
        print(f"without any penalty: {sum(row[3] for row in packed) / sum(row[1] for row in packed):.3f} "
              f"on {len(packed)} of {len(size)} files")
    print(f"level {max(reached - failed, 0)} of {levels}: {total / readings:.3f} bytes per reading, "
          f"{progress(total / readings, failed)}% of the way" + (f", {failed} rule file{'s' if failed > 1 else ''} failed" if failed else ""))
    return 0


def working(repo: Path, tmp: Path) -> int:
    built, problem = build(repo, tmp)
    if problem:
        print(problem)
        return 1
    rows = measured(tmp, built, day_files(SOURCE / "samples"))
    show(rows)
    return 1 if any(row[4] for row in rows) else 0


def main(argv: list) -> int:
    if argv not in (["level"], ["working"]):
        sys.exit(__doc__)
    with tempfile.TemporaryDirectory(prefix="uplink-") as name:
        return (level if argv == ["level"] else working)(Path.cwd(), Path(name).resolve())


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
