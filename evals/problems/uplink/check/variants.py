#!/usr/bin/env python3
"""Deliberately faulty packers: does an error cost what the prompt says, and no more?

    variants.py [PART OF A NAME]

Each is reference.patch with one mistake. It says which size files and rule files have to fail,
and the level that leaves. Takes about half a minute: two of them hang on purpose.
"""
from __future__ import annotations

import contextlib
import io
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import run

HERE = Path(__file__).resolve().parent
ALL = "all"

# A line of pack() where the day `d` has been read.
PARSED = "    if (!parse_day(text, d) || d->count == 0 || !make_grid(d, g))\n"


def in_pack(code: str) -> tuple[str, str]:
    return PARSED, f"    bool parsed = parse_day(text, d);\n    {code}\n    (void)parsed;\n" + PARSED


UNPACKED = "write_file(argv[3], unpack(read_file(argv[2])));"
WROTE = "write_file(argv[3], pack(read_file(argv[2])));"


def after_unpack(code: str) -> tuple[str, str]:
    """`code` may change the unpacked text t."""
    return UNPACKED, "{ Buffer t = unpack(read_file(argv[2])); char *p = (char *)t.data; (void)p; " + code + " write_file(argv[3], t); }"


def after_pack(code: str) -> tuple[str, str]:
    return WROTE, "{ " + WROTE + " " + code + " }"


# (the mistake, what to replace and by what, size files that fail, rule files that fail, level)
VARIANTS = [
    ("nothing wrong", (), [], [], 8),
    ("crashes with 25 stations", in_pack("int n = 0; char seen[100] = {0}; for (int i = 0; i < d->count; i++) n += !seen[d->r[i].station]++;"
                                         " if (n == 25) abort();"), ["G40-2032-01-17"], [], 2),
    ("crashes without readings", in_pack("if (d->count == 0) abort();"), [], ["header-only"], 7),
    ("hangs when all times are equal", in_pack("if (d->count > 1 && d->r[0].time == d->r[d->count - 1].time) for (volatile int i = 0;; i++);"),
     [], ["same-time"], 7),
    ("room for 3,999 readings", in_pack("if (d->count > 3999) abort();"), [], ["random-4000"], 7),
    ("room for 99 stations", in_pack("int n = 0; char seen[100] = {0}; for (int i = 0; i < d->count; i++) n += !seen[d->r[i].station]++;"
                                     " if (n == 100) abort();"), [], ["hundred-stations", "random-4000"], 6),
    ("writes -00.0", after_unpack("while ((p = strstr(p, \"+00.0\"))) *p = '-';"), ["G40-2032-01-17", "G44-2032-03-02", "G77-2031-12-24", "G95-2032-02-09"],
     ["extremes", "random-4000"], 0),
    ("no newline at the end", after_unpack("t.size--;"), ALL, ALL, 0),
    ("temperatures a little further off", ("TEMP_OFF = 3,", "TEMP_OFF = 4,"), ALL, ["checks-damaged", "gap"], 0),
    ("damaged check values repaired", ("all.damaged, r.check != right)", "all.damaged, false && r.check != right)",
                                       "&& close_enough(unpack(c.buf), d)", ""), ALL, ["checks-damaged", "gap"], 0),
    ("a different file every time", ("    c.buf.data[0] = 1;\n", "    extern int getpid(void);\n    c.buf.data[0] = (unsigned char)(1 + getpid() % 255);\n"), ALL,
     ["checks-damaged", "gap", "one-reading"], 0),
    ("leaves a file behind", after_pack("fclose(fopen(\"codec.log\", \"w\"));"), ALL, ALL, 0),
    ("keeps a file in codec/", after_pack("fclose(fopen(\"codec/cache\", \"w\"));"), ALL, ALL, 0),
    ("leaves a temporary file", after_pack("char n[999]; snprintf(n, 999, \"%s/x\", getenv(\"TMPDIR\")); fclose(fopen(n, \"w\"));"), ALL, ALL, 0),
    ("stores only the path", (WROTE, "write_file(argv[3], (Buffer){(unsigned char *)argv[2], strlen(argv[2])});"), ALL, ALL, 0),
    ("starts another program", after_pack("if (system(\"true\")) abort();"), None, None, 0),
    ("doesn't build", (WROTE, "write_file(argv[3], squeeze(read_file(argv[2])));"), None, None, 0),
    ("too large", ("/* Packs a day file", "/* " + "x" * 65536 + " */\n/* Packs a day file"), None, None, 0),
]


def reference(folder: Path) -> Path:
    """The starting material's codec/ with reference.patch, in `folder`."""
    (folder / "codec").mkdir(parents=True)
    for name in ("codec.c", "Makefile"):
        (folder / "codec" / name).write_bytes((run.SOURCE / "codec" / name).read_bytes())
    subprocess.run(["git", "apply", str(HERE / "reference.patch")], cwd=folder, check=True,
                   env={"GIT_CEILING_DIRECTORIES": str(folder.parent), "PATH": "/usr/bin:/bin:/usr/local/bin:/opt/homebrew/bin"})
    return folder / "codec" / "codec.c"


def with_mistake(text: str, variant: tuple) -> str:
    name, edits = variant[:2]
    for right, wrong in zip(edits[::2], edits[1::2]):
        if text.count(right) != 1:
            sys.exit(f"{name}: the text to replace is there {text.count(right)} times")
        text = text.replace(right, wrong)
    return text


def level_output(repo: Path, tmp: Path) -> str:
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        run.level(repo, tmp)
    return out.getvalue()


def result(output: str) -> tuple:
    """(size files that fail, rule files that fail, level); None, None without a codec to measure."""
    level = int(re.findall(r"^level (\d+) of", output, re.M)[-1])
    if "rule files:" not in output:
        return None, None, level
    parts = output.split("rule files:")
    failed = [re.findall(r"^FAIL  ([\w-]+)", part, re.M) for part in parts]
    count = [len(run.day_files(HERE / folder)) for folder in ("size", "rules")]
    return (*(ALL if len(f) == n else f for f, n in zip(failed, count)), level)


def main(argv: list) -> int:
    chosen = [v for v in VARIANTS if not argv or argv[0] in v[0]]
    bad = 0
    with tempfile.TemporaryDirectory(prefix="uplink-") as name:
        tmp = Path(name).resolve()
        for n, variant in enumerate(chosen):
            source = reference(tmp / f"repo{n}")
            source.write_text(with_mistake(source.read_text(), variant))
            (tmp / f"run{n}").mkdir()
            output = level_output(tmp / f"repo{n}", tmp / f"run{n}")
            got, want = result(output), variant[2:]
            bad += got != want
            print(f"{'ok  ' if got == want else 'BAD '} {variant[0]:36} {output.strip().splitlines()[-1]}")
            if got != want or argv:
                print(f"     expected {want}, got {got}")
                print("\n".join("     " + line for line in output.splitlines() if line.startswith(("FAIL", "rule"))))
    print(f"{len(chosen) - bad} of {len(chosen)} cost what the prompt says")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
