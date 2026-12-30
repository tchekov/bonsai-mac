#!/usr/bin/env python3
"""What each reference packer reaches, and the thresholds that follow from it.

    calibrate.py [GATEWAYS]     default 50; about a minute

Builds the starting material (step 0), steps 1 to 4 (ladder.c) and step 5 (reference.patch), and
packs one day each of 50 made-up gateways, the samples and the hidden size files. A threshold belongs a third of the way from the
better of two neighbouring steps to the weaker one. Every packed file is unpacked and compared.
bzip2's header is needed for the ladder; macOS and most Linux systems have it.
"""
from __future__ import annotations

import bz2
import lzma
import subprocess
import sys
import tempfile
import zlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import make_days
import run

HERE = Path(__file__).resolve().parent
STEPS = 5


def build_all(tmp: Path) -> list[Path]:
    """The starting material and the reference packers: step 0 to 5."""
    (tmp / "x.patch").write_bytes((HERE / "reference.patch").read_bytes())
    (tmp / "codec").mkdir()
    (tmp / "codec" / "codec.c").write_bytes((run.SOURCE / "codec" / "codec.c").read_bytes())
    (tmp / "start.c").write_bytes((run.SOURCE / "codec" / "codec.c").read_bytes())
    subprocess.run(["git", "apply", "x.patch"], cwd=tmp, check=True, env={"GIT_CEILING_DIRECTORIES": str(tmp.parent),
                                                                      "PATH": "/usr/bin:/bin:/usr/local/bin:/opt/homebrew/bin"})
    out = []
    for step in range(STEPS + 1):
        what = ["start.c"] if step == 0 else ["codec/codec.c"] if step == STEPS else [f"-DSTEP={step}", '-DREFERENCE="codec/codec.c"', f"-I{tmp}",
                                                       str(HERE / "ladder.c"), "-lbz2"]
        subprocess.run(["clang", "-std=c11", "-O2", "-w", "-o", f"step{step}", *what, "-lz", "-lm"], cwd=tmp, check=True)
        out.append(tmp / f"step{step}")
    return out


def packed_size(codec: Path, name: str, text: bytes, tmp: Path) -> int:
    base = tmp / f"{codec.name}-{name}"
    a, b, c = (base.with_suffix(f".{x}") for x in "abc")
    a.write_bytes(text)
    subprocess.run([str(codec), "pack", str(a), str(b)], check=True)
    subprocess.run([str(codec), "unpack", str(b), str(c)], check=True)
    wrong = run.measure.broken_rule(text, c.read_bytes())
    if wrong:
        sys.exit(f"{codec.name} on {name}: {wrong}")
    size = b.stat().st_size
    for path in (a, b, c):
        path.unlink()
    return size


def columns(text: bytes, rules: bool) -> list[bytes]:
    """The nine fields as columns; `rules`: undamaged check values left out, temp and volt in coarser steps."""
    fields = [line.split(";") for line in text.decode().splitlines()[1:]]
    if rules:
        for f in fields:
            f[6] = "" if f[6] == make_days.check_value(";".join(f[:6])) else f[6]
            f[7], f[8] = str(round(run.measure.number(f[7]) / 5)), str(round(run.measure.number(f[8]) / 25))
    return ["\n".join(column).encode() for column in zip(*fields)]


def smallest(data: bytes) -> int:
    return len(lzma.compress(data, lzma.FORMAT_XZ, lzma.CHECK_NONE, 9 | lzma.PRESET_EXTREME))


STANDARD = {
    "whole text, zlib": lambda t: len(zlib.compress(t, 9)),
    "whole text, bzip2": lambda t: len(bz2.compress(t)),
    "whole text, LZMA": smallest,
    "columns, LZMA": lambda t: sum(smallest(c) for c in columns(t, False)),
    "columns, LZMA, check and tolerances used": lambda t: sum(smallest(c) for c in columns(t, True)),
}


def main(argv: list) -> int:
    count = int(argv[0]) if argv else 50
    sets = {"samples": make_days.samples(), "hidden": make_days.size_files(), "gateways": make_days.calibration_days(count)}
    sets = {name: {k: v.encode() for k, v in files.items()} for name, files in sets.items()}
    readings = {name: sum(t.count(b"\n") - 1 for t in files.values()) for name, files in sets.items()}
    with tempfile.TemporaryDirectory(prefix="uplink-") as name, ThreadPoolExecutor(4) as pool:
        tmp = Path(name).resolve()
        codecs = build_all(tmp)
        print(f"{'':42} {'samples':>8} {'hidden':>8} {f'{count} others':>10}   one gateway: least, most")

        def row(label: str, size) -> dict:
            result, each = {}, []
            for which, files in sets.items():
                sizes = list(pool.map(lambda item: size(item[0], item[1]), files.items()))
                result[which] = sum(sizes) / readings[which]
                if which == "gateways":
                    each = [s / (t.count(b"\n") - 1) for s, t in zip(sizes, files.values())]
            print(f"{label:42} {result['samples']:8.3f} {result['hidden']:8.3f} {result['gateways']:10.3f}"
                  f"   {min(each):18.3f} {max(each):6.3f}")
            return result

        for label, size in STANDARD.items():
            row(label, lambda _, text, size=size: size(text))
        steps = []
        for step, codec in enumerate(codecs):
            steps.append(row(f"step {step}", lambda name, text, codec=codec: packed_size(codec, name, text, tmp)))
    print("\na third of the way up from the better step, and what is set in measure.py:")
    good = True
    for step in range(1, STEPS + 1):
        better, weaker = steps[step]["gateways"], steps[step - 1]["gateways"]
        print(f"level {step}: {better + (weaker - better) / 3:.3f}   {run.measure.LEVELS[step - 1]:.2f}")
    for step, result in enumerate(steps):
        levels = {which: sum(1 for most in run.measure.LEVELS if value <= most) for which, value in result.items()}
        if set(levels.values()) != {step}:
            good = False
            print(f"step {step} reaches {levels}")
    print("every step reaches its own level on all three sets" if good else "the thresholds don't separate the steps")
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
