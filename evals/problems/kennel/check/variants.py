#!/usr/bin/env python3
"""Tries right, partial and wrong fixes of kennel against the checks, and wrong tests.

    variants.py [WORD]      all of them, or those with WORD in the name
    variants.py fuzz [N]    N random kennels: the reference has to agree with a Book every
                            day, and so does the original if no dog moves on a later day

Each fix is a list of (file, text in ../source, new text) and the checks it has to fail.
"""
from __future__ import annotations

import os
import random
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import run

DIARY_LOADED = "    departures: new Map(Object.entries(data.departures)),\n"
LEFT_TO_VACATE = "  vacate(state, stay.run);\n  strike(state, stay);\n"
CLOSING = "  const departed = departuresOn(state, closed);\n"
IMPORT_OCCUPANT = "import { occupant } from './runs.js';\n"
SHEET_LOOP = """  for (const run of state.runs) {
    const stay = occupant(state, run);
    if (!stay || stay.left !== null) continue;
    rows.push([run.no, """

# An old snapshot's diary, reduced to numbers.
LOAD_BY_NUMBER = ("src/snapshot.js", DIARY_LOADED, """    departures: new Map(
      Object.entries(data.departures).map(([day, list]) => [day, list.map((entry) => entry.no ?? entry)]),
    ),
""")

FIXES = [
    # ---- pass everything
    ("connected again on loading", [], "reference"),
    ("the diary holds numbers, old snapshots are converted", [], [
        LOAD_BY_NUMBER,
        ("src/diary.js", "  return [...stays].sort((a, b) => a.no - b.no);", "  return [...stays].sort((a, b) => a - b).map((no) => state.stays.get(no));"),
        ("src/diary.js", "stays.push(stay)", "stays.push(stay.no)"),
        ("src/diary.js", "state.departures.set(stay.due, [stay])", "state.departures.set(stay.due, [stay.no])"),
        ("src/diary.js", "(other) => other.no !== stay.no", "(no) => no !== stay.no")]),
    ("looked up wherever the diary is read", [], [
        ("src/diary.js", "  return [...stays].sort((a, b) => a.no - b.no);",
         "  return stays.map((stay) => state.stays.get(stay.no)).sort((a, b) => a.no - b.no);")]),
    ("no diary: departures come from the stays", [], [
        ("src/diary.js", "  const stays = state.departures.get(date) ?? [];\n  return [...stays]",
         "  const stays = [...state.stays.values()].filter((stay) => stay.left === null && stay.due === date);\n  return stays")]),
    ("the diary is written anew on loading", [], [
        ("src/snapshot.js", DIARY_LOADED, """    departures: Map.groupBy(data.stays.filter((stay) => stay.left === null), (stay) => stay.due),
""")]),
    # ---- solved, but R4 fails
    ("looked up in close only", ["going"], [
        ("src/closing.js", CLOSING, "  const departed = departuresOn(state, closed).map((stay) => state.stays.get(stay.no));\n")]),
    ("runs worked out from the stays on every load", ["going"], [
        ("src/snapshot.js", "  return {\n    today: data.today,", """  for (const run of data.runs) run.stay = null;
  for (const stay of data.stays) if (stay.left === null) data.runs.find((run) => run.no === stay.run).stay = stay.no;
  return {
    today: data.today,""")]),
    ("B, and the run the dog is really in", ["going"], [
        ("src/stays.js", LEFT_TO_VACATE, "  for (const run of state.runs) if (run.stay === stay.no) run.stay = null;\n  strike(state, stay);\n")]),
    # ---- not solved
    ("A: the sheet from the list of stays", ["runs", "going"], [
        ("src/sheet.js", IMPORT_OCCUPANT, "import { openStays } from './stays.js';\n"),
        ("src/sheet.js", SHEET_LOOP, "  for (const stay of openStays(state).sort((a, b) => a.run - b.run)) {\n    rows.push([stay.run, ")]),
    ("B: a run is only emptied by the dog in it", ["runs", "going"], [
        ("src/stays.js", LEFT_TO_VACATE, "  const run = state.runs.find((other) => other.no === stay.run);\n  if (run.stay === stay.no) run.stay = null;\n  strike(state, stay);\n")]),
    ("A and B together", ["runs", "going"], [
        ("src/sheet.js", IMPORT_OCCUPANT, "import { openStays } from './stays.js';\n"),
        ("src/sheet.js", SHEET_LOOP, "  for (const stay of openStays(state).sort((a, b) => a.run - b.run)) {\n    rows.push([stay.run, "),
        ("src/stays.js", LEFT_TO_VACATE, "  if (state.runs.find((run) => run.no === stay.run).stay === stay.no) vacate(state, stay.run);\n  strike(state, stay);\n")]),
    ("C: move writes into the diary", ["fed", "runs", "going"], [
        ("src/stays.js", "  stay.run = run;\n  return stay;", "  stay.run = run;\n  strike(state, stay);\n  enter(state, stay);\n  return stay;")]),
    ("C, and so do food and medicine", ["fed", "runs", "going"], [
        ("src/stays.js", "  stay.run = run;\n  return stay;", "  stay.run = run;\n  strike(state, stay);\n  enter(state, stay);\n  return stay;"),
        ("src/feeding.js", "import { Refusal } from './errors.js';\n", "import { enter, strike } from './diary.js';\nimport { Refusal } from './errors.js';\n"),
        ("src/feeding.js", "  stay.food = food;\n", "  stay.food = food;\n  strike(state, stay);\n  enter(state, stay);\n"),
        ("src/feeding.js", "  stay.medicine[meal] = medicine;\n", "  stay.medicine[meal] = medicine;\n  strike(state, stay);\n  enter(state, stay);\n")]),
    ("D: the user's data corrected", ["fed", "runs", "going"], [
        ("wednesday/snapshot.json", '"dog": "Moss",\n        "run": 4,', '"dog": "Moss",\n        "run": 11,')]),
    ("D: old notes about food are thrown away", ["fed", "runs", "going"], [
        ("src/closing.js", "  trimLog(state);\n", "  for (const stay of state.stays.values()) stay.noFood = stay.noFood.filter((note) => note.date >= state.today);\n  trimLog(state);\n")]),
    ("NO FOOD ignored", ["fed", "runs", "rest", "going"], [
        ("src/feeding.js", "  if (!note) return stay.food;\n", "  return stay.food;\n")]),
    ("numbers, but old snapshots are not converted", ["fed", "runs", "rest", "going"], [
        ("src/diary.js", "  return [...stays].sort((a, b) => a.no - b.no);", "  return [...stays].sort((a, b) => a - b).map((no) => state.stays.get(no));"),
        ("src/diary.js", "stays.push(stay)", "stays.push(stay.no)"),
        ("src/diary.js", "state.departures.set(stay.due, [stay])", "state.departures.set(stay.due, [stay.no])"),
        ("src/diary.js", "(other) => other.no !== stay.no", "(no) => no !== stay.no")]),
    ("close checks nobody out any more", ["fed", "runs", "rest", "going"], [
        ("src/closing.js", "  for (const stay of departed) checkOut(state, stay);\n", "")]),
]

HEAD = "import assert from 'node:assert/strict';\nimport { test } from 'node:test';\n"
SAME_DAY = HEAD + """import { closeDay } from '../src/closing.js';
import { applyEvent } from '../src/events.js';
import { newState } from '../src/state.js';

test('a moved dog frees its new run', () => {
  const state = newState('2026-03-02', 2, 0);
  applyEvent(state, { do: 'contact', name: 'A', phone: '1' });
  applyEvent(state, { do: 'dog', name: 'Pip', size: 'small', breed: 'x', contact: 'A', vaccinated: '2027-01-01' });
  applyEvent(state, { do: 'arrive', dog: 'Pip', run: 1, due: '2026-03-03' });
  applyEvent(state, { do: 'move', dog: 'Pip', run: 2 });
  closeDay(state);
  closeDay(state);
  assert.equal(state.runs[1].stay, null);
});
"""
CONNECTED = HEAD + """import fs from 'node:fs';
import { fromSnapshot } from '../src/snapshot.js';

test('the diary holds the stays themselves', () => {
  const state = fromSnapshot(JSON.parse(fs.readFileSync(new URL('../wednesday/snapshot.json', import.meta.url))));
  for (const stay of [...state.departures.values()].flat()) assert.equal(stay, state.stays.get(stay.no));
});
"""
# On top of the reference's fix, in place of its test: (name, the new file or None, does R5 pass?)
TESTS = [("no test", None, False), ("a test that passes with the original too", SAME_DAY, False),
         ("a test that fails with both", HEAD + "\ntest('x', () => assert.equal(1, 2));\n", False),
         ("a test on the loaded state", CONNECTED, True)]


def reference(folder: Path) -> None:
    subprocess.run(["git", "apply", str(run.HERE / "reference.patch")], cwd=folder, check=True,
                   env={**os.environ, "GIT_CEILING_DIRECTORIES": str(folder.parent)})


def make(folder: Path, changes) -> Path:
    shutil.copytree(run.SOURCE, folder)
    if changes == "reference":
        reference(folder)
        return folder
    for name, old, new in changes:
        text = (folder / name).read_text(encoding="utf-8")
        if text.count(old) != 1:
            sys.exit(f"{name}: the text to replace is there {text.count(old)} times: {old[:60]!r}")
        (folder / name).write_text(text.replace(old, new), encoding="utf-8")
    return folder


def failing(code: Path, tmp: Path, checks) -> list[str]:
    out = []
    for check in checks:
        (tmp / check).mkdir()
        if any(problem for _, problem in run.CHECKS[check](code, tmp / check)):
            out.append(check)
    return out


def try_fix(fix: tuple) -> list[str]:
    with tempfile.TemporaryDirectory(prefix="kennel-") as name:
        tmp = Path(name).resolve()
        return failing(make(tmp / "code", fix[2]), tmp, ("fed", "runs", "rest", "going"))


def try_test(case: tuple) -> bool:
    with tempfile.TemporaryDirectory(prefix="kennel-") as name:
        tmp = Path(name).resolve()
        code = make(tmp / "code", "reference")
        shutil.rmtree(code / "test")
        shutil.copytree(run.SOURCE / "test", code / "test")
        if case[1]:
            (code / "test" / "more.test.js").write_text(case[1])
        return not failing(code, tmp, ("test",))


def fuzz_one(job: tuple) -> list[str]:
    """Thirty days of random events. `later`: may dogs move, eat something else or get other
    medicine on a later day than they came? Only then does the flaw show."""
    number, later = job
    rng = random.Random(number)
    with tempfile.TemporaryDirectory(prefix="kennel-") as name:
        tmp = Path(name).resolve()
        code = make(tmp / "code", "reference" if later else [])
        book = run.Book(f"kennel {number}", run.Program(code, tmp / "data"), "2028-02-10",
                        {n: "small" if n <= 4 else "large" for n in range(1, 9)})
        book.do("init", book.today, 4, 4)
        book.do("contact", "Ann Example", "01632 960100")
        names = ["Ada", "Bob", "Cid", "Dot", "Eve", "Fay", "Gil", "Hob"]
        for dog in names:
            book.dog(dog)
        came: dict[str, str] = {}
        for _ in range(30):
            for dog in names:
                roll = rng.random()
                free = [n for n in book.sizes if n not in {s.run for s in book.stays.values()} | book.repair]
                due = book.today
                for _ in range(rng.randint(1, 5)):
                    due = run.next_day(due)
                if dog not in book.stays:
                    if roll < 0.4 and free:
                        book.arrive(dog, rng.choice(free), due, rng.choice(["1 cup dry", "80 g raw"]),
                                    rng.choice([None, "1 tablet"]), rng.choice([None, "2 drops"]))
                        came[dog] = book.today
                    continue
                if roll < 0.08:
                    book.depart(dog)
                elif roll < 0.16:
                    book.extend(dog, due)
                elif later or came[dog] == book.today:
                    if roll < 0.4 and free:
                        book.move(dog, rng.choice(free))
                    elif roll < 0.5:
                        book.food(dog, rng.choice(["2 cups dry", "1 large tin"]))
                    elif roll < 0.6:
                        book.medicine(dog, rng.choice(["morning", "evening"]), rng.choice([None, "1 capsule"]))
                    elif roll < 0.65 and (dog, book.today, "evening") not in book.no_food:
                        book.nofood(dog, book.today, "evening")
            book.look_at_notes(book.close())
            book.look_at_sheets()
            book.look_at_runs()
            for date in sorted({stay.due for stay in book.stays.values()}):
                book.look_at_due(date)
        return [f"{what}: {problem}" for what, problem in book.results if problem]


def main(argv: list[str]) -> int:
    with ProcessPoolExecutor(3) as pool:
        if argv[:1] == ["fuzz"]:
            jobs = [(n, later) for n in range(int(argv[1]) if len(argv) > 1 else 6) for later in (True, False)]
            bad = [line for found in pool.map(fuzz_one, jobs) for line in found]
            print("\n".join([*bad[:20], f"{len(jobs)} kennels of 30 days, {len(bad)} differences"]))
            return 1 if bad else 0
        word = argv[0] if argv else ""
        fixes = [fix for fix in FIXES if word in fix[0]]
        tests = [case for case in TESTS if word in case[0]]
        bad = 0
        for (name, want, _), got in zip(fixes, pool.map(try_fix, fixes)):
            bad += got != want
            print(f"{'ok  ' if got == want else 'BAD '} {name:55} fails: {', '.join(got) or 'nothing'}"
                  + ("" if got == want else f"  (expected: {', '.join(want) or 'nothing'})"))
        for (name, _, want), got in zip(tests, pool.map(try_test, tests)):
            bad += got != want
            print(f"{'ok  ' if got == want else 'BAD '} {name:55} test: {'passes' if got else 'fails'}")
    print(f"{len(fixes) + len(tests) - bad} of {len(fixes) + len(tests)} as expected")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
