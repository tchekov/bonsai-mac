#!/usr/bin/env python3
"""Deliberately wrong ports: do the hidden checks notice each mistake, and only where it is?

    variants.py [PART OF A NAME]

Every variant is reference.patch with one mistake, most of them from the table in README.md.
For each, all eight milestones run. It has to cost its own and no other. The last column says
whether the samples show the mistake: an agent that compares both programs on them sees it.
"""
from __future__ import annotations

import contextlib
import io
import subprocess
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import run

HERE = Path(__file__).resolve().parent
SAMPLES = HERE.parent / "source" / "samples"

# (milestone, the mistake, file, right, wrong)
VARIANTS = [
    ("plots", "a missing area is small", "reports/plots.mjs", "area !== null && area < 200", "area < 200"),
    ("plots", "Ä and ä sorted alike", "reports/plots.mjs", "[fold(section), plot]", "[section?.toLowerCase() ?? null, plot]"),
    ("plots", "sections sorted with case", "reports/plots.mjs", "[fold(section), plot]", "[section, plot]"),
    ("plots", "trim() also takes other blanks", "reports/plots.mjs", "text?.replace(/^ +| +$/g, '') || null", "text?.trim() || null"),
    ("plots", "an unknown meter gets a number", "reports/plots.mjs", "meter && (meter.label ?? `#${meter.meter_id}`)",
     "p.meter_id === null ? null : meter?.label ?? `#${p.meter_id}`"),
    ("plots", "a missing directory before an unknown report", "waterbook.mjs", "|| !REPORTS.includes(report)) {", ") {"),
    ("plots", "a missing file is a wrong call", "waterbook.mjs", "fail(1, `waterbook", "fail(2, `waterbook"),
    ("leases", "no days is 0", "reports/leases.mjs", "const days = sum(valid", "const days = 0 + sum(valid"),
    ("leases", "leases counted, not plots", "reports/leases.mjs", "new Set(valid.map((l) => l.plot_no)).size", "valid.length"),
    ("leases", "a lease that ends before it begins", "reports/leases.mjs", "l.to_on === null || l.to_on >= l.from_on", "true"),
    ("leases", "current plots in the order of the file", "reports/leases.mjs", "sortBy([...current], (plot) => [plot])", "[...current]"),
    ("leases", "the last day not counted", "reports/leases.mjs", "l.to_on) + 1)", "l.to_on))"),
    ("duties", "parseInt for the effort", "reports/duties.mjs", "Number(effort.match(/^ *([+-]?[0-9]+)/)?.[1] ?? 0)", "(parseInt(effort) || 0)"),
    ("duties", "no number is NaN", "reports/duties.mjs", "?.[1] ?? 0)", "?.[1])"),
    ("duties", "quarters rounded down", "reports/duties.mjs", "divide(total, 15)", "total === null ? null : Math.floor(total / 15)"),
    ("duties", "halves rounded up", "reports/duties.mjs",
     "const tenths = Math.round((Math.abs(quarters) * 10) / 4);\n+    const hours = `${quarters < 0 ? '-' : ''}${Math.trunc(tenths / 10)}.${tenths % 10}`;",
     "const hours = (Math.round((quarters * 10) / 4) / 10).toFixed(1);"),
    ("duties", "whole hours without a decimal", "reports/duties.mjs", "}.${tenths % 10}`;", "}${tenths % 10 ? `.${tenths % 10}` : ''}`;"),
    ("duties", "HÄCKSELN counts double", "reports/duties.mjs", "fold(task) === 'häckseln'", "task?.toLowerCase() === 'häckseln'"),
    ("duties", "nothing written down is 0", "reports/duties.mjs", "if (effort === null) return null;", "if (effort === null) return 0;"),
    ("duties", "an hour and a half read as such", "reports/duties.mjs", "([+-]?[0-9]+)/)", "([+-]?[0-9]+(?:[.][0-9]+)?)/)"),
    ("duties", "less than nothing missing", "reports/duties.mjs", "Math.max(360 - quarters * 15, 0)", "360 - quarters * 15"),
    ("usage", "days without a value count as 0 in the average", "reports/usage.mjs", ".filter((v) => v !== null)", ".map((v) => v ?? 0)"),
    ("usage", "division by zero days", "reports/usage.mjs", "divide(litres, days)", "litres === null ? null : Math.trunc(litres / days)"),
    ("usage", "five digits when none are known", "reports/usage.mjs", "digits === null ? null : litres + 10 ** digits", "litres + 10 ** (digits ?? 5)"),
    ("usage", "at least twice the average", "reports/usage.mjs", "perDay > 2 * average", "perDay >= 2 * average"),
    ("usage", "readings of a day in another order", "common.mjs", "[r.meter_id, r.read_on, r.line]", "[r.meter_id, r.read_on, r.value]"),
    ("usage", "void anywhere in the note", "common.mjs", "fold(r.note)?.startsWith('void')", "fold(r.note)?.includes('void')"),
    ("usage", "void only in lower case", "common.mjs", "fold(r.note)?.startsWith('void')", "r.note?.startsWith('void')"),
    ("usage", "litres per day rounded down", "reports/usage.mjs", "divide(litres, days)", "days === 0 || litres === null ? null : Math.floor(litres / days)"),
    ("monthly", "estimates rounded down", "reports/monthly.mjs", "divide((to.value - from.value) * passed, days)", "Math.floor(((to.value - from.value) * passed) / days)"),
    ("monthly", "a falling counter started again", "reports/monthly.mjs", "divide((to.value - from.value) * passed, days)",
     "divide((to.value - from.value + (to.value < from.value ? 100000 : 0)) * passed, days)"),
    ("monthly", "each meter has its own running total", "reports/monthly.mjs",
     "for (const { used } of month) if (used !== null) total = (total ?? 0) + used;\n+      for (const row of month) row.total = total;",
     "for (const row of month) { if (row.used !== null) total = (total ?? 0) + row.used; row.total = total; }"),
    ("monthly", "the total runs on over the year", "reports/monthly.mjs", "[r.section, r.first.slice(0, 4)]", "[r.section]"),
    ("monthly", "a last reading on the first forgotten", "reports/monthly.mjs", "} else if (from.read_on.endsWith('-01')) {", "} else if (false) {"),
    ("monthly", "the first plot's section", "reports/monthly.mjs", "(known === undefined || compare(section, known) < 0)", "known === undefined"),
    ("monthly", "no use yet is 0", "reports/monthly.mjs", "let total = null;", "let total = 0;"),
    ("losses", "padded by characters", "reports/losses.mjs", "Buffer.byteLength(title)", "title.length"),
    ("losses", "null in the label", "reports/losses.mjs", "meter.label === null ? '' : '  '.repeat(depth) + meter.label", "'  '.repeat(depth) + meter.label"),
    ("losses", "loss of nothing divided", "reports/losses.mjs", "divide(loss === null ? null : loss * 1000, own)", "loss === null ? null : Math.trunc((loss * 1000) / own)"),
    ("losses", "meters nobody can reach", "reports/losses.mjs", "const stack = (children.get(null) ?? [])",
     "const stack = data.meters.filter((m) => !data.meters.some((p) => p.meter_id === m.parent_id))"),
    ("losses", "labels sorted by UTF-16 units", "reports/losses.mjs", "sortBy(data.meters, (m) => [m.label, m.meter_id])",
     "[...data.meters].sort((a, b) => (a.label === b.label ? a.meter_id - b.meter_id : a.label === null ? -1 : b.label === null ? 1 : a.label < b.label ? -1 : 1))"),
    ("losses", "thousandths rounded down", "reports/losses.mjs", "divide(loss === null ? null : loss * 1000, own)", "loss === null || own === 0 ? null : Math.floor((loss * 1000) / own)"),
    ("shares", "numbers beyond 2^53", "reports/shares.mjs", "h.litres = (loss * h.weight) / total;",
     "h.litres = BigInt(Math.trunc((Number(loss) * Number(h.weight)) / Number(total)));\n+    if (h.weight > 0n) { h.rest = BigInt(Math.abs((Number(loss) * Number(h.weight)) % Number(total))); continue; }"),
    ("shares", "remainders with their sign", "reports/shares.mjs", "h.rest = abs((loss * h.weight) % total);", "h.rest = (loss * h.weight) % total;"),
    ("shares", "left-over litres always added", "reports/shares.mjs", "const step = left < 0n ? -1n : 1n;", "const step = 1n; if (left < 0n) left = -left;"),
    ("shares", "equal remainders to the first in the file", "reports/shares.mjs", "of [...held].sort(", "of [...held].sort((a, b) => a.line - b.line).sort("),
    ("shares", "children without plots left out of the loss", "reports/shares.mjs", "const of = statement(data);",
     "const metered = new Set(data.plots.map((p) => p.meter_id));\n+  const of = statement({ ...data, meters: data.meters.filter((m) => metered.has(m.meter_id) || m.parent_id === null || data.meters.some((k) => k.parent_id === m.meter_id && metered.has(k.meter_id) && m.parent_id === null)) });"),
    ("shares", "every year has 365 days", "reports/shares.mjs", "const days = daysBetween(from, to) + 1;", "const days = Math.min(365, daysBetween(from, to) + 1);"),
    ("shares", "leases over the year's end not cut", "reports/shares.mjs", "lease.from_on > `${year}-01-01` ? lease.from_on : `${year}-01-01`", "lease.from_on"),
    ("credit", "a refused request opens no account", "reports/credit.mjs", "account.refused += 1;", "account.refused += 1; if (!journal.some((e) => e.person === person)) accounts.delete(person);"),
    ("credit", "the order of the file", "reports/credit.mjs", "sortBy(data.credit, (c) => [c.seq])", "data.credit"),
    ("credit", "the mirror entry gets a balance", "reports/credit.mjs", "accept(r.seq, r.kind, r.other_id, r.amount);\n+        accounts.get(r.other_id).balance += r.amount;",
     "post(r.seq, r.kind, r.other_id, r.amount);"),
    ("credit", "an entry is voided once", "reports/credit.mjs", "entry.voided = true;", "if (entry.voided) continue; entry.voided = true;"),
    ("credit", "a void takes back only the first entry", "reports/credit.mjs", "[...(bySeq.get(r.ref) ?? [])]", "(bySeq.get(r.ref) ?? []).slice(0, 1)"),
    ("credit", "a refused void leaves the entry alone", "reports/credit.mjs", "entry.voided = true;\n+        post(entry.seq, 'void', entry.person, -entry.amount);",
     "if (post(entry.seq, 'void', entry.person, -entry.amount)) entry.voided = true;"),
    ("credit", "moves to nobody are refused", "reports/credit.mjs", "r.other_id !== null && r.other_id !== r.person_id", "r.other_id !== r.person_id"),
    ("credit", "check numbers as doubles", "reports/credit.mjs", "code = (code * 36599634n + BigInt(amount)) % 999999937n;",
     "code = BigInt((Number(code) * 36599634 + amount) % 999999937);"),
]


def port_from(patch: str, folder: Path) -> Path:
    (folder / "x.patch").write_text(patch)
    subprocess.run(["git", "apply", "x.patch"], cwd=folder, check=True, env={"GIT_CEILING_DIRECTORIES": str(folder.parent), "PATH": "/usr/bin:/bin:/usr/local/bin:/opt/homebrew/bin"})
    return folder / "port"


def with_mistake(variant: tuple) -> str:
    """reference.patch with the mistake in it. The hunk's line count has to stay right."""
    _, name, file, right, wrong = variant
    patch = (HERE / "reference.patch").read_text()
    start = patch.index(f"+++ b/port/{file}\n")
    end = patch.find("\ndiff --git", start)
    part = patch[start:end if end >= 0 else None]
    if part.count(right) != 1:
        sys.exit(f"{name}: the text to replace is there {part.count(right)} times")
    part = part.replace(right, wrong)
    lines = sum(1 for line in part.split("\n")[2:] if line.startswith("+"))
    head = part.split("\n")[1]
    part = part.replace(head, f"@@ -0,0 +1,{lines} @@", 1)
    return patch[:start] + part + (patch[end:] if end >= 0 else "")


def try_one(variant: tuple) -> tuple:
    """(milestones it fails, whether the samples show it)."""
    with tempfile.TemporaryDirectory(prefix="waterbook-") as name:
        tmp = Path(name).resolve()
        for part in ("right", "wrong"):
            (tmp / part).mkdir()
        right = port_from((HERE / "reference.patch").read_text(), tmp / "right")
        wrong = port_from(with_mistake(variant), tmp / "wrong")
        failed = []
        for report in run.REPORTS:
            (tmp / report).mkdir()
            with contextlib.redirect_stdout(io.StringIO()):
                if run.run_report(report, tmp / "wrong", tmp / report):
                    failed.append(report)
        outputs = [[subprocess.run(["node", str(port / "waterbook.mjs"), report, str(sample)], capture_output=True).stdout
                    for report in run.REPORTS for sample in sorted(SAMPLES.iterdir())] for port in (right, wrong)]
        return failed, outputs[0] != outputs[1]


def main(argv: list) -> int:
    chosen = [v for v in VARIANTS if not argv or argv[0] in v[1]]
    with_mistakes = [with_mistake(v) for v in chosen]       # a typo here stops everything at once
    bad, seen = 0, {}
    with ProcessPoolExecutor(4) as pool:
        for variant, (failed, visible) in zip(chosen, pool.map(try_one, chosen)):
            ok = failed == [variant[0]]
            bad += not ok
            seen.setdefault(variant[0], []).append(visible)
            print(f"{'ok  ' if ok else 'BAD '} {variant[0]:8} {variant[1]:50} fails: {', '.join(failed) or 'nothing':20}"
                  f" {'shown by the samples' if visible else 'not in the samples'}")
    print(f"{len(with_mistakes) - bad} of {len(with_mistakes)} variants fail their own milestone and no other")
    print("shown by the samples: " + ", ".join(f"{k} {sum(v)}/{len(v)}" for k, v in seen.items()))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
