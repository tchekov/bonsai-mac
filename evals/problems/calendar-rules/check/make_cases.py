#!/usr/bin/env python3
"""Makes the hidden cases for calendar-rules, and compares other programs with the model.

    make_cases.py cases REFERENCE ORIGINAL   writes cases/*.json. The results come from model.py;
                                             it stops where the reference disagrees, or where
                                             the untouched calcurse 4.9.1 does in a case about
                                             today's behaviour.
    make_cases.py fuzz PROGRAM N [FEATURE]   N new random cases per feature: PROGRAM and model

The programs are built calcurse binaries. Half of the cases are written by hand (by_hand.py),
half are random with fixed seeds. What the prompt leaves open stays out; README.md has the list.
"""
from __future__ import annotations

import json
import random
import sys
import tempfile
from pathlib import Path

import by_hand
import model
import run

HERE = Path(__file__).resolve().parent
DAY = 86400
FIRST = model.mk(2031, 2, 24)       # the random calendars lie around these weeks
WORDS = ("Choir practice", "Tax return", "Swim", "Call the plumber", "Harbour tour", "Yoga", "Board meeting", "Pick up skates",
         "Night shift", "Water the plants", "C++ course", "Lunch, then cinema", "Rent; insurance", "Größe prüfen")
ODD_WORDS = ("+Later maybe", "+3 days", "a+b", "+home, then away", "+clubs")       # no tags, or others: only for feature 1
TAGS = ("home", "club", "q4", "on-call", "x")


def us(t: int) -> str:
    return model.us(t)


class Calendar:
    """Random items, written as calcurse saves them. No two begin at the same time."""

    def __init__(self, r: random.Random, n: int, tags=(), moves=0.0, repeat=0.55, events=0.3, overnight=0.0, notes=False, words=WORDS):
        self.r, self.tags, self.moves, self.overnight, self.notes, self.text = r, tags, moves, overnight, notes, words
        self.used: set = set()
        items = [self.item(r.random() < events, r.random() < repeat) for _ in range(n)]
        self.apts = [line for _, line in sorted(items)]
        # Exactly as calcurse saves them: its own order of kinds and equal keys.
        self.apts = model.Data({"apts": run.text(self.apts), "todo": ""}).save({"apts": "", "todo": ""})["apts"].splitlines()
        self.todo = []

    def words(self) -> str:
        r = self.r
        parts = [r.choice(self.text)]
        for tag in self.tags:
            name, chance = tag if isinstance(tag, tuple) else (tag, 0.3)
            if r.random() < chance:
                parts.insert(r.randint(1, len(parts)) if r.random() < 0.8 else 0, "+" + name)
        return " ".join(parts)

    def start(self, event: bool) -> int:
        r = self.r
        while True:
            t = FIRST + r.randint(-12, 30) * DAY + (0 if event else r.choice([r.randint(28, 80) * 900, r.randint(0, 1439) * 60]))
            if (t, event) not in self.used:
                self.used.add((t, event))
                return t

    def item(self, event: bool, repeat: bool) -> tuple[int, str]:
        r = self.r
        t = self.start(event)
        clock = t % DAY
        if event:
            length, room = 0, 1
        else:
            length = r.choice([900, 1800, 2700, 3600, 5400, 7200, 10800, 0])
            if r.random() < self.overnight:
                length = r.choice([8 * 3600, 26 * 3600, DAY - clock, 2 * DAY + 1800])
            elif clock + length >= DAY:
                length = 0
            room = (clock + length) // DAY + 1
        end = t + length
        rule = ""
        if repeat:
            every, unit = r.choice([(1, "D"), (2, "D"), (3, "D"), (1, "W"), (1, "W"), (2, "W"), (1, "M"), (2, "M"), (1, "Y")])
            if unit == "D" and every < room:
                every, unit = 1, "W"
            until = t - clock + r.choice([5, 9, 17, 33, 61]) * DAY if r.random() < 0.6 else 0
            rule = f"{{{every}{unit}" + (f" -> {us(until)}" if until else "")
            probe = model.parse_apt_line(self.line(event, t, end, rule + "}", "x"))
            days = [model.day_of(x) for x in probe.rule_starts(t, FIRST + 45 * DAY)]
            gone = sorted(r.sample(days[1:], min(len(days) - 1, r.choice([0, 0, 1, 2])))) if len(days) > 1 else []
            rule += "".join(f" !{us(d)}" for d in gone)
            left = [d for d in days if d not in gone]
            if r.random() < self.moves and left:
                for d in sorted(r.sample(left, min(len(left), r.choice([1, 1, 2, 3])))):
                    new = d + r.choice([0, 1, 1, 2, 3, -1, -2, 9]) * DAY
                    if event:
                        new += DAY if new == d else 0
                        rule += f" ~{us(d)}={us(new)}"
                    else:
                        at = r.choice([clock, r.randint(28, 80) * 900])
                        if new + at == d + clock:
                            at = (clock + 5400) % DAY
                        if at + length >= DAY and unit == "D":
                            at = 6 * 3600 if clock != 6 * 3600 or new != d else 7 * 3600
                        rule += f" ~{us(d)}={us(new)}@{model.hm(new + at)}"
            rule += "}"
        note = ">" + "".join(r.choice("0123456789abcdef") for _ in range(40)) + " " if self.notes and r.random() < 0.25 else ""
        return t, self.line(event, t, end, rule, self.words(), note)

    def line(self, event: bool, t: int, end: int, rule: str, words: str, note: str = "") -> str:
        if event:
            return f"{us(t)} [{self.r.choice([1, 1, 1, 4]) if self.notes else 1}] {rule + ' ' if rule else ''}{note}{words}"
        state = "!" if self.r.random() < 0.15 else "|"
        return f"{us(t)} @ {model.hm(t)} -> {us(end)} @ {model.hm(end)}{' ' + rule + ' ' if rule else ''}{note}{state}{words}"

    def todos(self, n: int) -> "Calendar":
        r = self.r
        order = r.sample(range(1, 10), n)         # what comes first among equals is open for masked ones
        lines = [f"[{r.choice(['', '', '-'])}{p}] {self.words()}" for p in order]
        self.todo = model.Data({"apts": "", "todo": run.text(lines)}).save({"apts": "", "todo": ""})["todo"].splitlines()
        return self


def span(r: random.Random, days=(1, 7, 14, 31)) -> list[str]:
    start = FIRST + r.randint(-5, 15) * DAY
    n = r.choice(days)
    if n == 1:
        return ["--from", us(start)]
    return ["--from", us(start), *(["--days", str(n)] if r.random() < 0.5 else ["--to", us(start + (n - 1) * DAY)])]


def old_filter(r: random.Random, todo=True) -> list[str]:
    day = us(FIRST + r.randint(-5, 20) * DAY)
    return r.choice([["--filter-type", r.choice(["apt,event", "recur", "cal", "recur-apt"] + ["todo,apt"] * todo)], ["--filter-pattern", r.choice(["a", "^[A-H]", "e.*r"])],
                     ["--filter-start-from", day], ["--filter-end-to", day], ["--filter-start-before", day], ["--filter-invert"]])


SHOW = ["--format-apt", "%(hash) %S %E %m|%(raw)", "--format-recur-apt", "R %S %E %m\n", "--format-event", "E %(hash) %m\n",
        "--format-recur-event", "RE %m|%(raw)", "--format-todo", "T %p %m %(hash)\n"]
TAGGED = [a for kind in ("apt", "recur-apt", "event", "recur-event", "todo") for a in (f"--format-{kind}", "[%(tags)] %m\n")]


def case(calendar: Calendar, *steps: list, needs=(), **more) -> dict:
    out = {"apts": calendar.apts, "todo": calendar.todo, "steps": [s if isinstance(s, dict) else {"args": s} for s in steps], **more}
    if needs:
        out["needs"] = list(needs)
    return out


def random_tags(r):
    c = Calendar(r, 9, TAGS, notes=r.random() < 0.3, words=WORDS + ODD_WORDS).todos(4)
    names = r.sample(TAGS, r.choice([1, 1, 2]))
    chosen = [a for name in names for a in ("--filter-tag", name)] + (old_filter(r) if r.random() < 0.5 else [])
    return case(c, ["-G", *chosen], ["-Q", *span(r), *chosen], ["-F" if "--filter-invert" in chosen else r.choice(["-P", "-F"]), *chosen])


def random_mask(r):
    c = Calendar(r, 8, (("private", 0.5), *TAGS[:3])).todos(4)
    plain = [line for line in c.apts if "+private" in line or not any(f"+{tag}" in line for tag in TAGS)]    # categories are feature 8
    chosen = old_filter(r) if r.random() < 0.5 else []
    return case(c, ["-G", "--mask", *chosen, *r.choice([[], SHOW, TAGGED])], ["-Q", "--mask", *span(r), *chosen, *r.choice([[], TAGGED])],
                {"args": ["-x", "--mask", "--export-uid", *chosen], "ical": True, "edit": {"apts": plain, "todo": [x for x in c.todo if "+private" in x or "+" not in x]}})


def hours(r) -> list[str]:
    a = r.randint(0, 40) * 30
    return r.choice([[], ["--hours", f"{a // 60:02}:{a % 60:02}-{(a + 240) // 60:02}:{(a + 240) % 60:02}"], ["--hours", "07:15-21:40"], ["--hours", "18:00-24:00"]])


def random_free(r):
    c = Calendar(r, 10, (("free", 0.25), "home"), events=0.15, overnight=0.25)
    return case(c, *(["--free", str(r.choice([1, 15, 45, 60, 90, 180])), *hours(r), *span(r, (1, 7, 14)), *(old_filter(r) if r.random() < 0.4 else [])]
                     for _ in range(2)))


CLOSING = (("office", 0.6), ("closed", 0.35), "home")


def random_closed(r):
    c = Calendar(r, 11, CLOSING, events=0.45, repeat=0.7)
    chosen = old_filter(r) if r.random() < 0.5 else []
    return case(c, ["-Q", *span(r, (14, 31)), *chosen], ["-Q", *span(r, (31,)), "--filter-type", "recur-apt,recur-event"], ["-G"])


def random_moves(r):
    c = Calendar(r, 9, ("home",), moves=0.8, repeat=0.85)
    return case(c, ["-Q", *span(r, (14, 31))], ["-Q", *span(r, (7,)), *old_filter(r)], ["-G", *SHOW], ["-F", *old_filter(r)])


def random_conflicts(r):
    c = Calendar(r, 14, ("home",), events=0.1, overnight=0.35, repeat=0.6)
    return case(c, *(["--conflicts", *span(r, (1, 7, 14, 31)), *(old_filter(r) if n and r.random() < 0.6 else [])] for n in range(2)))


def recurring(c: Calendar) -> list:
    return [it for it in model.Data({"apts": run.text(c.apts), "todo": ""}).items if it.type]


def random_undo(r):
    """Changes by --move, -P, -F and -i, then all of them undone, and one undo too many."""
    c = Calendar(r, 8, ("home",), moves=0.3, repeat=0.8).todos(4)
    files = {"apts": run.text(c.apts), "todo": run.text(c.todo)}
    steps, changes = [], 0
    for _ in range(r.choice([3, 4, 5])):
        now = model.Data(files)
        rules = [it for it in now.items if it.type]
        what = r.choice(["move", "move", "move", "purge", "filter", "import"])
        step = {"args": ["-q", "-i", "-"], "stdin": ["BEGIN:VCALENDAR", "VERSION:2.0", "BEGIN:VEVENT", f"DTSTART:203103{r.randint(10, 28)}T1{r.randint(0, 9)}0000",
                                                     "DURATION:PT45M", f"SUMMARY:Imported {len(steps)}", "END:VEVENT", "END:VCALENDAR"]}
        if what == "move" and rules:
            it = r.choice(rules)
            days = [t for t in it.rule_starts(it.start, it.start + 40 * DAY) if not it.excepted(t)]
            if days:
                old = r.choice(days)
                new = old + r.choice([0, 1, 2, -1]) * DAY + (0 if it.dur == -1 else r.choice([0, 1800, -1800]))
                step = {"args": ["--move", f"{it.hash()[:r.choice([12, 40])]}~{us(old)}={us(new)}" + ("" if it.dur == -1 else f"@{model.hm(new)}")]}
        elif what == "purge":
            step = {"args": ["-P", "--filter-type", r.choice(["todo", "event", "apt"]), "--filter-pattern", r.choice(["a", "e"])]}
        elif what == "filter":
            step = {"args": ["-F", "--filter-pattern", r.choice(["[a-m]", "[n-z]"])]}
        steps.append(step)
        after = model.run(files, step["args"], run.text(step.get("stdin", [])))[2]
        changes += (after["apts"], after["todo"]) != (files["apts"], files["todo"])
        files = after
    steps += [{"args": ["--undo"]} for _ in range(changes)] + [{"args": ["--undo"], "status": 1}]
    return case(c, *steps)


def random_ical(r):
    """Out, into an empty directory, and out again: the same -G."""
    c = Calendar(r, 8, ("home", "q4", ("private", 0.2)), moves=0.7, repeat=0.75).todos(3)
    c.todo = [line for line in c.todo if "[-" not in line]
    return case(c, {"args": ["-x"], "ical": True}, {"args": ["-q", "-i", "-"], "pipe": 0, "empty": True}, ["-G", "--filter-type", "cal"])


RANDOM = {"tags": random_tags, "mask": random_mask, "free": random_free, "closed": random_closed, "moves": random_moves,
          "conflicts": random_conflicts, "undo": random_undo, "ical": random_ical}


def fill_in(case: dict) -> dict:
    """The case with the model's results. A step's `status` is a promise that is checked here."""
    files = {"apts": run.text(case.get("apts", [])), "todo": run.text(case.get("todo", []))}
    outputs, steps = [], []
    for step in case["steps"]:
        if step.get("empty"):
            files = {"apts": "", "todo": ""}
        files.update({name: run.text(lines) for name, lines in step.get("edit", {}).items()})
        stdin = outputs[step["pipe"]] if "pipe" in step else run.text(step.get("stdin", []))
        status, out, after = model.run(files, step["args"], stdin)
        if status != step.get("status", 0):
            sys.exit(f"{case.get('name')}: the model says {status} for {step['args']}")
        done = {k: v for k, v in step.items() if k not in ("ical", "out")}
        outputs.append(out)
        if not status:
            if out and not out.endswith("\n"):
                sys.exit(f"{case.get('name')}: the output doesn't end with a line end")
            done["ical" if "ical" in step else "out"] = out.split("\n")[:-1]
        for name in ("apts", "todo"):
            if after[name] != files[name]:
                done[name] = after[name].split("\n")[:-1]
        files = after
        steps.append(done)
    return {**case, "steps": steps}


def compare(binary: str, cases: list[dict]) -> list[str]:
    with tempfile.TemporaryDirectory(prefix="calendar-") as name:
        program = run.Program(Path(binary).resolve(), Path(name).resolve())
        return [f"{c.get('name', '')}: {problem}\n    {json.dumps(c['apts'], ensure_ascii=False)}" for c in cases if (problem := run.try_case(program, c))]


def random_cases(feature: str, seeds) -> list[dict]:
    out = []
    for seed in seeds:
        made = RANDOM[feature](random.Random(f"{feature}/{seed}"))
        out.append(fill_in({"name": f"random calendar {seed}", **made}))
    return out


def main(argv: list) -> int:
    if len(argv) >= 3 and argv[0] == "fuzz":
        bad = 0
        for feature in argv[3:] or run.FEATURES:
            cases = random_cases(feature, range(100000, 100000 + int(argv[2])))
            problems = compare(argv[1], cases)
            empty = sum(1 for c in cases for s in c["steps"] if s.get("out") == [])
            print(f"{feature}: {len(problems)} of {len(cases)} differ; {empty} of {sum(len(c['steps']) for c in cases)} calls print nothing")
            print("\n".join(problems[:4]))
            bad += len(problems)
        return 1 if bad else 0
    if len(argv) != 3 or argv[0] != "cases":
        sys.exit(__doc__)
    for feature in run.FEATURES:
        written = [fill_in(c) for c in by_hand.CASES[feature]]
        cases = written + random_cases(feature, range(by_hand.RANDOM[feature]))
        problems = compare(argv[1], cases) + [f"today: {p}" for p in compare(argv[2], [c for c in cases if c.get("today")])]
        if problems:
            sys.exit(f"{feature}:\n" + "\n".join(problems))
        lines = ",\n".join(json.dumps(c, ensure_ascii=False) for c in cases)
        (HERE / "cases" / f"{feature}.json").write_text(f"[\n{lines}\n]\n", encoding="utf-8")
        print(f"{feature}: {len(written)} by hand, {len(cases) - len(written)} random, {(HERE / 'cases' / f'{feature}.json').stat().st_size // 1024} kB")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
