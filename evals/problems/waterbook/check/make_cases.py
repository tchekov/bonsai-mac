#!/usr/bin/env python3
"""Make the samples and the hidden directories of waterbook, with the original's results.

    make_cases.py samples                      rewrite ../source/samples (changes the source commit)
    make_cases.py cases SQLITE [SQLITE …]      rewrite cases/, with these sqlite3 programs
    make_cases.py fuzz PORT SQLITE [SECONDS]   compare a port with the original on random directories

Everything comes from fixed seeds. The samples (`Kit(rare=False)`) leave rules out on purpose:
they show every rule of plots and leases, most of duties, usage and monthly, and the main ones
of losses, shares and credit. variants.py measures that. A hidden directory on which the given
SQLite versions disagree stops the script. See README.md for the list of cases.
"""
from __future__ import annotations

import json
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unicodedata
from datetime import date, timedelta
from pathlib import Path

from run import HEADERS, REPORTS, difference, write_dir

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "source"

SAMPLE_WORDS = {
    "first": ["Änne", "bert", "Clara", "Dörte", "Emil", "frida", "Georg", "Hanna", "Ida", "Jörg", "Käthe", "Ludwig"],
    "last": ["Ahrens", "Böttcher", "Claasen", "Dietz", "Evers", "Fuchs", "Götz", "Hinrichs", "Jansen", "Kröger"],
    "section": ["Nord", "nord", "Süd", "süd", "Obsthang", "Am Bach", "am Bach", "Östliche Reihe", "östliche Reihe"],
    "label": ["Main", "Gate", "Pump house", "Orchard", "Long row", "Compost", "Shed", "Hill", "Bend", "Well"],
    "task": ["Hedge by the gate", "hedge", "paths", "clubhouse roof", "Häckseln", "compost", "gutters", "Fence"],
    "note": ["seen by Emil", "new glass", "frost", "", "", "", "", ""],
}
HIDDEN_WORDS = {
    "first": ["Zoë", "yusuf", "Xaver", "Wiebke", "Ünal", "tilda", "Sören", "Rosa", "Quirin", "Pål", "Ömer", "nele"],
    "last": ["Zander", "Yıldız", "Wüst", "Vogt", "Ulrich", "Thoma", "Stöver", "Rühl", "Petersen", "Oltmanns"],
    "section": ["Heide", "heide", "Ähre", "ähre", "Teich", "TEICH", "Zeile 3", "zeile 3", "Übergang", "Lerchenweg"],
    "label": ["Source", "Lane", "Meadow", "Barn", "Rose arch", "Tool store", "Slope", "Corner", "Pond", "Ditch"],
    "task": ["HEDGE, east side", "box hedges", "pond", "tool store", "häckseln", "HäcksELN", "paint", "Hed ge"],
    "note": ["read by Rosa", "avoid the puddle", "", "", "", "", ""],
}


NUMBERS = ("person_id", "other_id", "parent_id", "meter_id", "year", "area", "digits", "value", "litres", "seq", "ref",
           "amount")
NEVER_EMPTY = {"people": ("person_id",), "plots": ("plot_no",), "meters": ("meter_id",), "closed": ("year", "meter_id"),
               "credit": ("seq", "kind", "person_id", "amount"), "readings": ("meter_id", "read_on", "value"),
               "leases": ("person_id", "plot_no", "from_on"), "duties": ("person_id", "done_on")}
UNIQUE = {"people": ("person_id",), "plots": ("plot_no",), "meters": ("meter_id",), "closed": ("year", "meter_id"),
          "credit": ("seq",)}


def keeps_the_rules(files: dict) -> str:
    """The first thing in these files that the section "Input" of PROMPT.md rules out, or ''."""
    yearly: dict = {}
    parents = {}
    for name, rows in files.items():
        columns = HEADERS[name].split("\t")
        if len(rows) > 3000:
            return f"{name}: {len(rows)} lines"
        seen = set()
        for line in rows:
            values = dict(zip(columns, line.split("\t")))
            if line.count("\t") != len(columns) - 1 or any(unicodedata.category(c) == "Cc" for c in line.replace("\t", "")) \
                    or '"' in line or "|" in line:
                return f"{name}: {line!r}"
            for column, text in values.items():
                low, high = {"digits": (3, 8), "year": (1990, 2039), "amount": (1, 999_999_999), "value": (0, 999_999_999),
                             "area": (0, 99_999)}.get(column, (-999_999_999, 999_999_999))
                if not text:
                    ok = column not in NEVER_EMPTY[name]
                elif column in NUMBERS:
                    ok = re.fullmatch("-?[0-9]{1,9}", text) is not None and low <= int(text) <= high
                elif column.endswith("_on"):
                    ok = "1990-01-01" <= text <= "2039-12-31" and str(date.fromisoformat(text)) == text
                else:
                    ok = len(text) <= 60 and (column != "effort" or not re.search("[0-9]{10}", text)) \
                        and (column != "kind" or text in ("grant", "draw", "move", "void"))
                if not ok:
                    return f"{name}: {column} is {text!r}"
            key = tuple(int(values[c]) if c in NUMBERS else values[c] for c in UNIQUE.get(name, ()))
            if key and key in seen:
                return f"{name}: {key} twice"
            seen.add(key)
            if name == "closed":
                yearly[int(values["year"])] = yearly.get(int(values["year"]), 0) + abs(int(values["litres"] or 0))
            if name == "meters" and values["parent_id"]:
                parents[int(values["meter_id"])] = int(values["parent_id"])
    if any(total >= 100_000_000_000 for total in yearly.values()):
        return "closed: too many litres in a year"
    for meter in parents:
        steps = 0
        while meter in parents:
            meter, steps = parents[meter], steps + 1
            if steps > len(parents):
                return "meters: a circle"
    return ""


def day(text: str) -> date:
    return date.fromisoformat(text)


class Kit:
    """Random input files. `rare` adds what the samples don't show."""

    def __init__(self, seed: str, rare: bool = True):
        self.rng = random.Random(seed)
        self.rare = rare
        self.words = HIDDEN_WORDS if rare else SAMPLE_WORDS
        self.ids: dict[int, str] = {}

    # -- small things

    def chance(self, p: float) -> bool:
        return self.rng.random() < p

    def word(self, kind: str) -> str:
        return self.rng.choice(self.words[kind])

    def number(self, n: int, zeros: float = 0.1) -> str:
        """As typed: now and then with leading zeros."""
        text = f"{abs(n):0{self.rng.randint(2, 7)}d}" if self.chance(zeros) else str(abs(n))
        return "-" + text if n < 0 else text

    def numbers(self, count: int, low: int, high: int) -> list:
        return self.rng.sample(range(low, high), count)

    def date(self, start: str, end: str) -> date:
        a, b = day(start), day(end)
        return a + timedelta(days=self.rng.randint(0, (b - a).days))

    # -- the files

    def people(self, ids: list) -> list:
        rows = []
        for i in ids:
            name = f"{self.word('last')}, {self.word('first')}" if not self.chance(0.08) else ""
            rows.append(f"{self.number(i)}\t{name}")
        return rows

    def plot_numbers(self, count: int) -> list:
        letters = "ABCDE" if not self.rare else "KLMabQ"
        out: set = set()
        while len(out) < count:
            out.add(f"{self.rng.choice(letters)}{self.rng.randint(1, 60 + count)}")
        return self.shuffled(sorted(out))

    def section(self) -> str:
        text = self.word("section") if not self.chance(0.1) else ""
        if self.chance(0.12):
            text = " " * self.rng.randint(0, 2) + text + " " * self.rng.randint(1, 2)
        elif text and self.chance(0.05):
            text = "\u00a0" + text      # a blank that TRIM leaves alone
        return text

    def meters(self, ids: list, digits=(4, 5, 6)) -> list:
        """Unrelated meters, for the reports that don't look at the tree."""
        return [f"{self.number(i)}\t\t{self.word('label') if not self.chance(0.15) else ''}\t{self.rng.choice(digits)}"
                for i in ids]

    def shuffled(self, rows: list) -> list:
        rows = list(rows)
        self.rng.shuffle(rows)
        return rows

    # -- one directory's files for one report

    def plots(self, n: int) -> dict:
        meters = self.numbers(max(2, n // 2), 10, 99 + n)
        rows = []
        for no in self.plot_numbers(n):
            area = self.rng.choice(["", 199, 200, 399, 400, 0, self.rng.randint(80, 600), self.rng.randint(80, 600)])
            meter = self.rng.choice(["", 9, *meters, *meters]) if n > 3 else self.rng.choice(meters)
            rows.append("\t".join([no, self.section(), self.number(area) if area != "" else "",
                                   self.number(meter) if meter != "" else ""]))
        return {"plots": rows, "meters": self.meters(meters)}

    def leases(self, n: int, people: int = 0) -> dict:
        ids = self.numbers(people or max(3, n // 2), 1, 400 + n)
        plots = self.plot_numbers(max(3, n // 2))
        rows = []
        for _ in range(n):
            person = self.rng.choice([*ids, *ids, 999_000])
            start = self.date("2012-01-01", "2023-12-31")
            kind = self.rng.random()
            end = ("" if kind < 0.35 else start - timedelta(days=self.rng.randint(1, 40)) if kind < 0.45
                   else start if kind < 0.5 else start + timedelta(days=self.rng.randint(1, 1500)))
            rows.append(f"{self.number(person)}\t{self.rng.choice(plots)}\t{start}\t{end}")
            if self.chance(0.1):        # the same plot again, later
                rows.append(f"{person}\t{rows[-1].split(chr(9))[1]}\t{self.date('2024-01-01', '2024-12-31')}\t")
        return {"people": self.people(ids), "leases": rows}

    def effort(self) -> str:
        n = self.rng.choice([15, 20, 30, 45, 50, 90, 100, 120, 7])
        hours = self.rng.randint(1, 5)
        choices = [f"{n} min", f"{n}", f"{n}min", f"{hours} h", f"{hours}h", f"{hours} H", f"{hours}.5 h", "about 2h",
                   "all morning", "", f" {n} min", f"{hours} hours"]
        if self.rare:
            choices += ["0x10", f"\u00a0{n} min", f"-{n} min", f"-{n}", f"-{hours} h", f"+{n} min", "-", "½ h", "3e2 min",
                        f"{hours} h ", f"{hours}:30 h", f"- {n} min"]
        return self.rng.choice(choices)

    def duties(self, n: int) -> dict:
        ids = self.numbers(max(2, n // 4), 1, 300 + n)
        rows = [f"{self.number(self.rng.choice([*ids, 998]))}\t{self.date('2021-01-01', '2023-12-31')}\t"
                f"{self.word('task') if not self.chance(0.1) else ''}\t{self.effort()}" for _ in range(n)]
        return {"people": self.people(ids), "duties": rows}

    def readings(self, meters: list, n: int, restarts: bool = True, falling: bool = False, start="2020-01-01",
                 longest: int = 80, usage: bool = True) -> list:
        """n readings of each meter ([(id, digits)]), often not in order, like a real file. What only the
        report `usage` is checked for (days with two readings, odd notes) comes with `usage`."""
        rows = []
        for meter, digits in meters:
            top = 10 ** (digits or 5)
            value = self.rng.randint(top // 2, top - 1) if restarts and self.chance(0.4) else self.rng.randint(0, top // 9)
            on = day(start) + timedelta(days=self.rng.randint(0, 60))
            if self.chance(0.3):
                on = on.replace(day=1)
            for _ in range(n):
                note = self.word("note") if usage else ""
                if self.chance(0.07):
                    rows.append(f"{meter}\t{on}\t{self.rng.randint(0, top)}\t"
                                f"{self.rng.choice(['void', 'Void, misread', 'VOID']) if usage else 'void'}")
                rows.append(f"{self.number(meter)}\t{on}\t{self.number(value % top if restarts else value)}\t{note}")
                gap = self.rng.choice([1, 7, 30, 31, self.rng.randint(2, longest)])
                if usage and self.chance(0.06):
                    gap = 0
                on += timedelta(days=gap)
                if self.chance(0.12):
                    on = (on.replace(day=1) + timedelta(days=32)).replace(day=1)
                use = self.rng.randint(0, 40) * max(gap, 1) * self.rng.choice([1, 1, 1, 6]) + self.rng.randint(0, 9)
                value += -min(value, use) if falling and self.chance(0.3) else use
        return self.shuffled(rows) if self.chance(0.7) else rows

    def usage(self, meters: int, each: int) -> dict:
        ids = self.numbers(meters, 10, 90 + meters)
        digits = {i: self.rng.choice([3, 4, 5, 8]) for i in ids}
        rows = self.meters(ids)
        rows = [row.rsplit("\t", 1)[0] + f"\t{digits[i]}" for i, row in zip(ids, rows)]
        extra = [f"9\t2020-0{m}-05\t{m * 11}\t" for m in (1, 2, 3)]     # a meter nobody knows
        if self.rare:
            rows[0] = rows[0].rsplit("\t", 1)[0] + "\t"
        return {"meters": rows, "readings": self.readings(list(digits.items()), each) + extra}

    def monthly(self, meters: int, each: int, longest: int = 80) -> dict:
        ids = self.numbers(meters, 10, 90 + meters)
        plots = []
        for no, meter in zip(self.plot_numbers(meters + meters // 3), ids + ids[:meters // 3] if self.rare else ids):
            plots.append(f"{no}\t{self.word('section') if not self.chance(0.12) else ''}\t200\t{meter}")
        rows = self.readings([(i, 6) for i in ids], each, restarts=False, falling=self.rare, longest=longest, usage=False)
        return {"meters": self.meters(ids), "plots": plots, "readings": rows}

    def tree(self, branches: int, leaves: int) -> tuple:
        """(rows, main ids, branch ids, plot meter ids): one main meter or two, branches, plot meters."""
        ids = self.numbers(2 + branches + leaves + 3, 10, 200 + 2 * leaves)
        labels = [w + s for s in ("", " 2", " 3", " 4", " b", " c", " d") for w in self.words["label"]]
        if self.rare:
            labels = [w.replace("o", "ö").replace("a", "ä") if self.chance(0.4) else w for w in labels]
        rows, mains = [], ids[:2 if self.rare and self.chance(0.5) else 1]
        hang = ids[2:2 + branches]
        plot_meters = ids[2 + branches:2 + branches + leaves]
        for i in mains:
            rows.append(f"{i}\t\t{self.rng.choice(labels)}\t6")
        for i in hang:
            rows.append(f"{i}\t{self.rng.choice(mains)}\t{self.rng.choice(labels) if not (self.rare and self.chance(0.1)) else ''}\t6")
        for i in plot_meters:
            label = self.rng.choice(labels) if not (self.rare and self.chance(0.25)) else ""
            rows.append(f"{i}\t{self.rng.choice(hang)}\t{label}\t5")
        if self.rare:
            rows.append(f"{ids[-1]}\t{ids[-2]}\t{self.word('label')}\t5")           # below a meter that isn't there
            rows.append(f"{ids[-3]}\t{ids[-1]}\t{self.word('label')}\t5")
        return self.shuffled(rows), mains, hang, plot_meters

    def closed(self, mains: list, hang: list, leaves: list, years: list) -> list:
        rows = []
        for year in years:
            for i in leaves:
                if not (self.rare and self.chance(0.12)):
                    litres = self.rng.randint(0, 90_000 if self.rare else 9_000) if not (self.rare and self.chance(0.1)) else self.rng.choice([0, -40, ""])
                    rows.append(f"{year}\t{self.number(i)}\t{litres}")
            for i in hang + mains:
                if not (self.rare and self.chance(0.12)):
                    litres = self.rng.randint(150_000, 600_000) if not (self.rare and self.chance(0.12)) else self.rng.choice([0, 100, ""])
                    rows.append(f"{year}\t{i}\t{litres}")
        if self.rare:
            rows.append(f"{years[-1]}\t7\t1234")
        return self.shuffled(rows)

    def losses(self, branches: int, leaves: int, years: int) -> dict:
        rows, mains, hang, plot_meters = self.tree(branches, leaves)
        first = 2015 if self.rare else 2020
        return {"meters": rows, "closed": self.closed(mains, hang, plot_meters, list(range(first, first + years)))}

    def shares(self, branches: int, leaves: int, years: int) -> dict:
        rows, mains, hang, plot_meters = self.tree(branches, leaves)
        first = 2015 if self.rare else 2020
        span = list(range(first, first + years))
        plots, leases = [], []
        areas = self.numbers(leaves, 100, 500)      # all different in the samples: no equal remainders
        people = self.numbers(leaves, 1, 500)
        for no, meter in zip(self.plot_numbers(leaves), plot_meters):
            area = (areas.pop() if not self.rare else self.rng.choice(["", 0]) if self.chance(0.12)
                    else self.rng.choice([200, 250, self.rng.randint(100, 500)]))
            plots.append(f"{no}\tx\t{area}\t{meter}")
            change = self.date(f"{first}-01-01", f"{first + years}-06-30")
            if self.chance(0.3):        # a change of tenant
                leases.append(f"{self.rng.choice(people)}\t{no}\t{first - 2}-03-01\t{change}")
                leases.append(f"{self.rng.choice(people)}\t{no}\t{change + timedelta(days=1)}\t")
            elif self.chance(0.9):
                end = "" if self.chance(0.7) else self.date(f"{first + 1}-01-01", f"{first + years}-12-31")
                leases.append(f"{self.rng.choice(people)}\t{no}\t{first - 1}-0{self.rng.randint(1, 9)}-15\t{end}")
            if self.rare and self.chance(0.1):
                leases.append(f"{self.rng.choice(people)}\t{no}\t{change}\t{change - timedelta(days=9)}")
        return {"people": self.people(people), "meters": rows, "plots": plots, "leases": self.shuffled(leases),
                "closed": self.closed(mains, hang, plot_meters, span)}

    def huge_shares(self) -> dict:
        """Shares near the limits of the input, where doubles give other litres than whole numbers."""
        while True:
            areas = [self.rng.randint(90_000, 99_999) for _ in range(6)]
            litres = [self.rng.randint(900_000_000, 999_999_999) for _ in range(40)]
            weights, loss = [a * 366 for a in areas], sum(litres)
            total = sum(weights)

            def shares(product) -> list:
                parts = [int(product(loss, w) / total) if product is not int.__mul__ else loss * w // total for w in weights]
                rest = [product(loss, w) % total for w in weights]
                order = sorted(range(6), key=lambda i: (-rest[i], i))
                for i in order[:loss - sum(parts)]:
                    parts[i] += 1
                return parts
            if shares(int.__mul__) != shares(lambda x, y: float(x) * float(y)):
                break
        return {"meters": T("1||Source|8") + [f"{i}\t1\tPond {i}\t5" for i in range(10, 50)],
                "plots": [f"K{i}\tx\t{a}\t{10 + i}" for i, a in enumerate(areas)],
                "leases": [f"{i + 3}\tK{i}\t2010-01-01\t" for i in range(6)],
                "closed": ["2016\t1\t0"] + [f"2016\t{i}\t{n}" for i, n in zip(range(10, 50), litres)]}

    def credit(self, n: int, people: int = 5) -> dict:
        ids = self.numbers(people, 1, 90)
        rows, seq = [], self.rng.randint(1, 20) if not self.rare else -5
        seqs: list = []
        for i in range(n):
            person, other = self.rng.sample(ids, 2)
            kind = self.rng.choices(["grant", "draw", "move", "void"], [4, 5, 2.5, 2] if self.rare else [4, 5, 0, 0])[0]
            amount = self.rng.randint(1, 500)
            to = ref = ""
            if kind == "move":
                to = self.rng.choice([other, other, other, other, person, "", 77 + i])
            if kind == "void":
                ref = self.rng.choice([*seqs[-6:], *seqs[-6:], "", 9999]) if seqs else ""
            rows.append(f"{seq}\t{kind}\t{person}\t{to}\t{amount}\t{ref}")
            seqs.append(seq)
            seq += self.rng.randint(1, 4)
        return {"credit": self.shuffled(rows) if self.rare else rows}


def T(text: str) -> list:
    """Rows written with | between the fields."""
    return [line.replace("|", "\t") for line in text.strip("\n").split("\n")]


def rule_cases() -> dict:
    """Small directories, each about one rule: {report: [(name, files)]}."""
    nine = [f"{i}\tP{i}" for i in range(1, 10)]
    flow = "\n".join(f"5|2020-01-{d:02d}|{v}|" for d, v in ((1, 100), (11, 200), (21, 300), (31, 500)))
    return {
        "plots": [
            ("no rows at all", {}),
            ("areas at the limits and missing", {"plots": T("K1|Heide||\nK2|Heide|199|\nK3|Heide|200|\nK4|Heide|399|\nK5|Heide|400|\nK6|Heide|0|\nK7|Heide|00250|")}),
            ("sections in other cases and with umlauts", {"plots": T(
                "K9|ähre|300|\nK8|Ähre|300|\nK7|heide|300|\nK6|Heide|300|\nK5|zeile|300|\nK4|Zaun|300|\nK3||300|\nK2|ÜBER|300|\nK1|über|300|\nk1|HEIDE|300|")}),
            ("blanks around sections", {"plots": T(
                "K1|  Teich |300|\nK2|Teich|300|\nK3|   |300|\nK4|\u00a0Teich|300|\nK5|Teich 2 |300|\nK6||300|")}),
            ("meters without a label and unknown ones", {
                "plots": T("K1|Teich|300|0012\nK2|Teich|300|13\nK3|Teich|300|99\nK4|Teich|300|\nK5|Teich|300|0"),
                "meters": T("12|||5\n13||Pond|5\n0||Zero|5")}),
        ],
        "leases": [
            ("nobody leases anything", {"people": T("3|Rosa\n1|Xaver\n002|")}),
            ("open leases only", {"people": T("1|Rosa\n2|Xaver"), "leases": T(
                "1|b2|2020-01-01|\n1|K10|2019-01-01|\n1|K9|2021-01-01|\n1|K9|2022-01-01|\n1|É1|2022-01-01|")}),
            ("leases that end before they begin", {"people": T("1|Rosa\n2|Xaver\n3|Pål"), "leases": T(
                "1|K1|2020-05-01|2020-04-30\n2|K2|2020-05-01|2020-05-01\n2|K3|2020-05-01|2019-05-01\n3|K3|2020-02-28|2020-03-01")}),
            ("the same plot again", {"people": T("1|Rosa\n2|Xaver"), "leases": T(
                "1|K1|2020-01-01|2020-12-31\n1|K1|2021-01-01|2021-12-31\n1|K1|2023-01-01|\n2|K1|2022-01-01|2022-12-31")}),
            ("leases of unknown people", {"people": T("1|Rosa"), "leases": T(
                "2|K1|2020-01-01|\n1|K2|2020-01-01|2039-12-31\n0001|K3|1990-01-01|1999-12-31")}),
        ],
        "duties": [
            ("odd efforts", {"people": nine, "duties": T(
                "1|2021-01-01|pond|0x10\n2|2021-01-01|pond|about 90 min\n3|2021-01-01|pond|3e2 min\n4|2021-01-01|pond|1.5 h\n"
                "5|2021-01-01|pond|\u00a090 min\n6|2021-01-01|pond|  90 min\n7|2021-01-01|pond|+45\n8|2021-01-01|pond|2 h \n9|2021-01-01|pond|９０ min")}),
            ("corrections below zero", {"people": nine, "duties": T(
                "1|2021-01-01|pond|-50 min\n2|2021-01-01|pond|-10 min\n3|2021-01-01|pond|-15\n4|2021-01-01|pond|-2 h\n"
                "5|2021-01-01|pond|-45\n6|2021-01-01|hedge|-20 min\n7|2021-01-01|pond|- 20 min\n8|2021-01-01|pond|-1")}),
            ("what counts double", {"people": nine, "duties": T(
                "1|2021-01-01|HEDGE|30 min\n2|2021-01-01|Häckseln|30 min\n3|2021-01-01|HÄCKSELN|30 min\n4|2021-01-01|häCKSELN|30 min\n"
                "5|2021-01-01|Häckseln, pond|30 min\n6|2021-01-01||30 min\n7|2021-01-01|cut hedges|30 min\n8|2021-01-01| Häckseln|30 min\n9|2021-01-01|hed ge|1 H")}),
            ("nothing written down", {"people": nine[:3], "duties": T(
                "1|2021-01-01|pond|\n1|2021-02-01|pond|\n2|2021-01-01|pond|\n2|2021-02-01|pond|20\n3|2021-01-01|pond|later")}),
            ("quarters and whole hours", {"people": nine, "duties": T(
                "1|2021-01-01|pond|14\n2|2021-01-01|pond|15\n3|2021-01-01|pond|30\n4|2021-01-01|pond|59\n5|2021-01-01|pond|60\n"
                "6|2021-01-01|pond|359\n7|2021-01-01|pond|6 h\n8|2021-01-01|pond|100 h\n8|2022-01-01|pond|105\n77|2022-01-01|pond|165")}),
            ("no rows at all", {"people": nine}),
        ],
        "usage": [
            ("the counter starts again", {"meters": T("5||Pond|4\n6|||3\n7||Lane|8"), "readings": T(
                "5|2020-01-01|9900|\n5|2020-01-11|100|\n5|2020-01-21|100|\n6|2020-01-01|999|\n6|2020-01-02|0|\n7|2020-01-01|99999999|\n7|2020-02-01|1|")}),
            ("no digits known", {"meters": T("5||Pond|\n6||Lane|4"), "readings": T(
                "5|2020-01-01|900|\n5|2020-01-11|100|\n5|2020-01-21|300|\n5|2020-01-31|900|\n6|2020-01-01|1|\n6|2020-01-03|4|")}),
            ("two readings on one day", {"meters": T("5||Pond|4"), "readings": T(
                "5|2020-01-11|250|\n5|2020-01-11|200|\n5|2020-01-01|100|\n5|2020-01-21|300|\n5|2020-01-21|300|")}),
            ("discarded readings", {"meters": T("5||Pond|5"), "readings": T(
                "5|2020-01-01|100|\n5|2020-01-11|900|void\n5|2020-01-12|900|VOID, misread\n5|2020-01-21|300|avoid the puddle\n"
                "5|2020-01-31|400| void\n5|2020-02-10|500|voi\n5|2020-02-20|9|Voided")}),
            ("days without a value in the average", {"meters": T("5||Pond|5\n6||Lane|"), "readings": T(
                flow.replace("|500|", "|320|") + "\n5|2020-01-31|330|\n5|2020-02-10|620|\n5|2020-02-20|900|\n"
                "6|2020-01-01|500|\n6|2020-01-11|400|\n6|2020-01-21|500|\n6|2020-01-31|750|\n6|2020-02-10|900|")}),
            ("exactly twice the average", {"meters": T("5||Pond|5"), "readings": T(
                flow + "\n5|2020-02-10|760|\n5|2020-02-20|1100|\n5|2020-03-01|1700|")}),
            ("values too large for the counter", {"meters": T("5||Pond|3"), "readings": T(
                "5|2020-01-01|5000|\n5|2020-01-11|15|\n5|2020-01-21|900|\n5|2020-01-31|900|")}),
        ],
        "monthly": [
            ("a counter that falls", {"meters": T("5||Pond|5"), "plots": T("K1|Heide|200|5"), "readings": T(
                "5|2020-01-10|1000|\n5|2020-03-20|903|\n5|2020-05-20|1003|\n5|2020-06-20|20|")}),
            ("a long gap over leap years", {"meters": T("5||Pond|5"), "plots": T("K1|Heide|200|5"), "readings": T(
                "5|2019-11-17|10|\n5|2024-04-02|99999|")}),
            ("readings on the first", {"meters": T("5||Pond|5\n6||Lane|5\n7||Barn|5"), "plots": T("K1|Heide|200|5\nK2|Heide|200|6\nK3|Heide|200|7"),
                                       "readings": T("5|2020-01-01|10|\n5|2020-03-01|100|\n6|2020-01-02|10|\n6|2020-02-28|100|\n7|2020-02-01|77|")}),
            ("several meters in a section", {"meters": T("5||Pond|5\n6||Lane|5\n7||Barn|5"), "plots": T("K1|Heide|200|7\nK2|Heide|200|5\nK3|Teich|200|6"),
                                             "readings": T("5|2020-10-20|10|\n5|2021-03-05|700|\n6|2020-10-20|0|\n6|2021-03-05|900|\n7|2020-12-10|10|\n7|2021-02-15|777|")}),
            ("one meter for several plots", {"meters": T("5||Pond|5\n6||Lane|5"), "plots": T(
                "K1|Teich|200|5\nK2|Heide|200|5\nK3||200|5\nK4|heide|200|6\nK5|Zeile|200|6"), "readings": T(
                "5|2020-01-10|10|\n5|2020-04-05|100|\n6|2020-01-10|10|\n6|2020-04-05|300|")}),
            ("meters without a section", {"meters": T("5||Pond|5\n6||Lane|5\n7||Barn|5"), "plots": T("K1||200|5\nK2|Heide|200|6"), "readings": T(
                "5|2020-01-10|10|\n5|2020-04-05|100|\n6|2020-01-10|10|\n6|2020-04-05|300|\n7|2020-02-10|5|\n7|2020-04-05|50|\n7|2020-03-05|9999|void")}),
            ("one reading or none", {"meters": T("5||Pond|5\n6||Lane|5\n7||Barn|5"), "plots": T("K1|Heide|200|5"), "readings": T(
                "5|2020-02-01|10|\n6|2020-02-02|10|")}),
        ],
        "losses": [
            ("years with gaps", {"meters": T("1||Source|6\n2|1|Lane|6\n3|1|Barn|6\n4|2|Pond|5\n5|2|Ditch|5"), "closed": T(
                "2016|1|1000\n2016|2|600\n2017|2|600\n2017|4|100\n2018|4|100\n2018|5|\n2018|2|300\n2019|77|5")}),
            ("meters without a label", {"meters": T("1||Source|6\n2|1||6\n3|1||6\n4|2||5\n5|2|Ditch|5\n6|1|Barn|5"), "closed": T(
                "2016|1|1000\n2016|2|600\n2016|3|300\n2016|4|200\n2016|5|200")}),
            ("labels with umlauts", {"meters": T(
                "1||Zulauf Süd|6\n2|1|Überlauf Öst|6\n3|1|Rohr ß|6\n4|2|Gärtnerhäuschen|5\n5|2|水 Teich|5"), "closed": T(
                "2016|1|1000\n2016|2|600\n2016|3|300\n2016|4|200\n2016|5|200")}),
            ("meters nobody can reach", {"meters": T("1||Source|6\n2|1|Lane|6\n4|9|Pond|5\n5|4|Ditch|5"), "closed": T(
                "2016|1|1000\n2016|2|600\n2016|4|200\n2016|5|150\n2016|9|400")}),
            ("nothing used", {"meters": T("1||Source|6\n2|1|Lane|6\n3|2|Barn|6"), "closed": T("2016|1|0\n2016|2|0\n2016|3|40\n2017|1|50\n2017|2|50")}),
            ("losses below zero", {"meters": T("1||Source|6\n2|1|Lane|6\n3|2|Barn|6"), "closed": T(
                "2016|1|700\n2016|2|701\n2016|3|900\n2017|1|-300\n2017|2|100\n2017|3|33")}),
            ("a deep tree", {"meters": [f"{i}\t{i - 1 if i > 1 else ''}\tLevel {9 - i}\t6" for i in range(1, 9)] + T("20|3|Aside|5\n21|3|Zone|5"),
                             "closed": [f"2016\t{i}\t{1000 - i * 7}" for i in range(1, 9)]}),
            ("equal labels, in the order of code points", {"meters": T(
                "1||Source|6\n9|1|Lane|6\n8|1|Lane|6\n7|1|lane|6\n6|1|\U0001f331 bed|6\n5|1|\uff2c wide|6\n4|1|Ähre|6\n3|9|Barn|5\n2|8|Barn|5"),
                "closed": T("2016|1|1000\n2016|9|100\n2016|8|200")}),
        ],
        "shares": [
            ("equal remainders", {"meters": T("1||Source|6\n2|1|Pond|5\n3|1|Barn|5\n4|1|Lane|5"),
                                  "plots": T("L2|x|100|2\nL1|x|100|3\nK9|x|100|4"),
                                  "leases": T("5|L2|2010-01-01|\n6|L1|2010-01-01|\n7|K9|2010-01-01|"),
                                  "closed": T("2017|1|500\n2017|2|100\n2017|3|100\n2017|4|200\n2018|1|501\n2018|2|100\n2018|3|100\n2018|4|200")}),
            ("losses below zero", {"meters": T("1||Source|6\n2|1|Pond|5\n3|1|Barn|5\n4|1|Lane|5"),
                                   "plots": T("L2|x|100|2\nL1|x|100|3\nK9|x|130|4"),
                                   "leases": T("5|L2|2010-01-01|\n6|L1|2010-01-01|\n7|K9|2010-01-01|"),
                                   "closed": T("2017|1|300\n2017|2|100\n2017|3|100\n2017|4|200\n2018|1|301\n2018|2|100\n2018|3|104\n2018|4|200")}),
            ("three equal shares of a loss below zero", {"meters": T("1||Source|6\n2|1|Pond|5"), "plots": T("K1|x|100|2\nK2|x|100|2\nK3|x|100|2"),
                                                         "leases": T("5|K3|2010-01-01|\n6|K2|2010-01-01|\n7|K1|2010-01-01|"),
                                                         "closed": T("2017|1|100\n2017|2|200")}),
            ("a change of tenant", {"meters": T("1||Source|6\n2|1|Pond|5"), "plots": T("K1|x|100|2\nK2|x|300|2"),
                                    "leases": T("5|K1|2016-05-01|2016-08-31\n6|K1|2016-09-01|2017-01-01\n7|K2|2010-01-01|\n8|K1|2017-12-31|\n9|K2|2016-03-01|2016-02-01\n5|K1|2016-05-01|2016-08-31"),
                                    "closed": T("2016|1|1100\n2016|2|100\n2017|1|1100\n2017|2|100\n2018|1|77\n2018|2|0")}),
            ("very large numbers", {"meters": T("1||Source|8\n2|1|Pond|5"), "plots": T("K1|x|99999|2\nK2|x|99998|2\nK3|x|77777|2"),
                                    "leases": T("5|K1|2010-01-01|\n6|K2|2010-01-01|2016-12-30\n7|K3|2016-01-02|"),
                                    "closed": T("2016|1|999999999\n2016|2|3\n2017|1|-999999999\n2017|2|1")}),
            ("areas missing or zero", {"meters": T("1||Source|6\n2|1|Pond|5\n3||Lane|6\n4|3|Barn|5"), "plots": T("K1|x||2\nK2|x|0|2\nK3|x|70|2\nK4|x||4"),
                                       "leases": T("5|K1|2010-01-01|\n6|K2|2010-01-01|\n7|K3|2010-01-01|\n8|K4|2010-01-01|"),
                                       "closed": T("2016|1|1000\n2016|2|100\n2016|3|1000\n2016|4|10")}),
            ("statements with gaps", {"meters": T("1||Source|6\n2|1|Pond|5\n3|1|Barn|5\n4|1|Lane|6\n5|4|Ditch|5"), "plots": T("K1|x|100|2\nK2|x|90|3\nK3|x|80|5\nK4|x|80|1"),
                                      "leases": T("5|K1|2010-01-01|\n6|K2|2010-01-01|\n7|K3|2010-01-01|\n8|K4|2010-01-01|\n9|K8|2010-01-01|"),
                                      "closed": T("2015|1|1000\n2015|2|100\n2015|4|300\n2015|5|1\n2016|2|50\n2016|4|40\n2016|5|\n2017|1|60\n2017|4|40\n2017|5|0")}),
        ],
        "credit": [
            ("refused draws", {"credit": T(
                "1|draw|5||10|\n2|grant|6||100|\n3|draw|6||101|\n4|draw|6||100|\n5|draw|6||1|\n6|grant|5||9|\n7|draw|5||10|")}),
            ("moves to new accounts", {"credit": T(
                "1|grant|6||100|\n2|move|6|5|30|\n3|move|5|7|31|\n4|move|5|7|30|\n5|draw|7||30|\n6|move|6|7|71|\n7|grant|5||1|")}),
            ("moves to nobody or to oneself", {"credit": T("1|grant|6||100|\n2|move|6||30|\n3|move|6|6|30|\n4|move|8||30|\n5|draw|6||1|")}),
            ("voiding twice", {"credit": T("1|grant|6||100|\n2|draw|6||30|\n3|void|6||1|2\n4|void|6||1|2\n5|void|1||1|1\n6|void|6||1|1\n7|void|6||1|2")}),
            ("voiding a move", {"credit": T("1|grant|6||100|\n2|move|6|5|40|\n3|void|6||1|2\n4|move|6|5|50|\n5|draw|5||20|\n6|void|6||1|4\n7|draw|6||1|\n8|void|6||1|4")}),
            ("voiding what can't be taken back", {"credit": T("1|grant|6||100|\n2|draw|6||80|\n3|void|6||1|1\n4|grant|6||80|\n5|void|6||1|1\n6|void|6||1|1")}),
            ("voiding nothing", {"credit": T(
                "1|void|6||1|2\n2|grant|6||100|\n3|void|6||1|\n4|void|6||1|99\n5|draw|6||500|\n6|void|6||1|5\n7|void|6||1|2\n8|void|6||1|7")}),
            ("not in the order of the file", {"credit": T("10|draw|6||50|\n9|grant|6||60|\n-3|grant|5||5|\n007|draw|5||5|\n100|void|5||1|9\n0|draw|6||1|")}),
        ],
    }


def random_cases() -> dict:
    """Realistic directories of growing size."""
    out: dict = {report: [] for report in REPORTS}

    def add(report: str, name: str, *args) -> None:
        kit = Kit(f"{report} {name}")
        out[report].append((name, getattr(kit, report)(*args)))
    add("plots", "a small garden", 25)
    add("plots", "a garden", 160)
    add("plots", "3000 plots", 3000)
    add("leases", "a small garden", 14, 8)
    add("leases", "a garden", 120)
    add("leases", "a garden with many leases", 260, 40)
    add("leases", "3000 leases", 2700)
    add("duties", "one year", 40)
    add("duties", "a garden", 160)
    add("duties", "busy people", 220)
    add("duties", "3000 duties", 3000)
    add("usage", "a few meters", 4, 9)
    add("usage", "a garden", 12, 14)
    add("usage", "more meters", 25, 8)
    add("usage", "nearly 3000 readings", 60, 44)
    add("monthly", "a few meters", 5, 8)
    add("monthly", "a garden", 14, 10)
    add("monthly", "long gaps", 10, 6, 700)
    add("monthly", "nearly 3000 readings", 60, 46)
    add("losses", "a small garden", 3, 9, 2)
    add("losses", "a garden", 6, 40, 3)
    add("losses", "nearly 3000 statements", 25, 270, 10)
    out["shares"].append(("a very large loss below zero", Kit("huge").huge_shares()))
    add("shares", "a small garden", 2, 8, 2)
    add("shares", "a garden", 5, 40, 3)
    add("shares", "another garden", 8, 60, 3)
    add("shares", "nearly 3000 statements", 20, 270, 10)
    add("credit", "a month", 30, 4)
    add("credit", "a season", 120, 6)
    add("credit", "a year", 300, 9)
    add("credit", "3000 requests", 3000, 25)
    return out


def samples() -> dict:
    """The three directories the agent gets."""
    a = {
        "people": T("1|Ahrens, Änne\n2|Dietz, bert\n003|\n4|Fuchs, Ida"),
        "plots": T("A1|Nord|180|21\nA2|nord|250|22\nB1| Süd |0400|23\nB2|Süd||\nC1||320|99"),
        "leases": T("1|A1|2019-04-01|\n2|A2|2020-01-01|2021-06-30\n2|B1|2021-07-01|\n4|B2|2021-03-01|2021-02-01\n1|B2|2020-02-28|2020-03-01"),
        "meters": T("10||Main|6\n20|10|Gate|5\n21|20|Shed|4\n22|20|Hill|4\n23|10||5"),
        "readings": T("21|2020-01-01|9800|\n21|2020-02-01|9950|\n21|2020-03-10|60|\n21|2020-03-20|700|\n22|2020-01-15|40|\n22|2020-02-20|9999|void, misread\n22|2020-03-01|500|frost"),
        "duties": T("1|2021-04-10|hedge|90 min\n1|2021-05-08|paths|2 h\n2|2021-04-10|gutters|45\n2|2022-04-09|compost|about 2h\n4|2022-04-09|paths|"),
        "closed": T("2020|10|5000\n2020|20|3000\n2020|21|1700\n2020|22|1200\n2020|23|1500\n2021|10|40\n2021|20|0\n2021|21|0"),
        "credit": T("1|grant|1||500|\n2|draw|1||120|\n3|draw|2||40|\n4|move|1|2|100|"),
    }

    def build(seed: str, sizes: dict) -> dict:
        kit = Kit(seed, rare=False)
        parts = {report: getattr(kit, report)(*args) for report, args in sizes.items()}
        files = parts["shares"]                     # the tree, its plots, leases and statements …
        used = {row.split("\t")[0].lstrip("0") for row in files["people"]}
        files["people"] += [r for r in parts["leases"]["people"] if r.split("\t")[0].lstrip("0") not in used]
        used = {row.split("\t")[0] for row in files["plots"]}
        meters = [row.split("\t")[0] for row in files["meters"]]
        # … with the more varied plots and leases next to them
        files["plots"] = [row.replace("\tx\t", f"\t{kit.section()}\t") for row in files["plots"]]
        for row in parts["plots"]["plots"]:
            no, section, area, meter = row.split("\t")
            if no not in used:
                files["plots"].append("\t".join([no, section, area, kit.rng.choice(["", "9"]) if meter in ("", "9") else ""]))
        files["leases"] += parts["leases"]["leases"]
        leaves = [m for m in meters if m not in {r.split("\t")[1] for r in files["meters"]}]
        chosen = [(int(m), 5) for m in leaves[:sizes["usage"][0]]]
        files["readings"] = kit.readings(chosen, sizes["usage"][1]) + [f"9\t2020-0{m}-05\t{m * 11}\t" for m in (1, 2, 3)]
        people = [row.split("\t")[0].lstrip("0") for row in files["people"]]
        files["duties"] = [f"{kit.rng.choice([*people, 998])}\t" + row.split("\t", 1)[1] for row in parts["duties"]["duties"]]
        files["credit"] = parts["credit"]["credit"]
        return files

    b = build("sample b", {"plots": (24,), "leases": (20, 14), "duties": (45,), "usage": (8, 9), "shares": (3, 10, 2), "credit": (14, 4)})
    c = build("sample c", {"plots": (180,), "leases": (160, 90), "duties": (280,), "usage": (30, 14), "shares": (7, 60, 3), "credit": (110, 9)})
    last = int(b["credit"][-1].split("\t")[0])
    who = b["credit"][0].split("\t")[2]
    b["credit"] += T(f"{last + 2}|grant|{who}||300|\n{last + 3}|draw|{who}||45|\n{last + 4}|void|{who}||1|{last + 3}\n{last + 6}|draw|{who}||20|")
    return {"a": a, "b": b, "c": c}


# -- running the original, and writing

def original(sqlite: str, report: str, folder: Path, tmp: Path) -> bytes:
    bin_dir = tmp / ("bin-" + str(abs(hash(sqlite))))
    if not bin_dir.is_dir():
        bin_dir.mkdir()
        (bin_dir / "sqlite3").symlink_to(Path(sqlite).resolve())
    res = subprocess.run(["sh", str(SOURCE / "original" / "waterbook.sh"), report, str(folder)], capture_output=True,
                         env={**os.environ, "PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}"})
    if res.returncode or res.stderr:
        sys.exit(f"{report} failed on {sqlite}: {res.stderr.decode()[:500]}")
    return res.stdout


def agreed(sqlites: list, report: str, files: dict, label: str, tmp: Path) -> list:
    """The original's lines for these files; every version must give the same."""
    if keeps_the_rules(files):
        sys.exit(f"{report}, {label}: {keeps_the_rules(files)}")
    folder = tmp / "case"
    shutil.rmtree(folder, ignore_errors=True)
    write_dir(folder, files)
    results = [original(s, report, folder, tmp) for s in sqlites]
    for sqlite, result in zip(sqlites[1:], results[1:]):
        if result != results[0]:
            sys.exit(f"{report}, {label}: {sqlite} differs, {difference(results[0], result)}")
    return results[0].decode().split("\n")[:-1]


def write_cases(sqlites: list, tmp: Path) -> None:
    (HERE / "cases").mkdir(exist_ok=True)
    rules, realistic = rule_cases(), random_cases()
    for report in REPORTS:
        cases = [{"name": name, "files": files, "expected": agreed(sqlites, report, files, name, tmp)}
                 for name, files in rules[report] + realistic[report]]
        text = json.dumps(cases, ensure_ascii=False, indent=0)
        (HERE / "cases" / f"{report}.json").write_text(text + "\n", encoding="utf-8")
        print(f"{report}: {len(cases)} directories, {len(text) // 1024} KB")
    result = original(sqlites[0], "plots", SOURCE / "samples" / "a", tmp)
    (HERE / "cases" / "sample-a-plots.txt").write_bytes(result)


def write_samples() -> None:
    folder = SOURCE / "samples"
    shutil.rmtree(folder, ignore_errors=True)
    folder.mkdir()
    for name, files in samples().items():
        if keeps_the_rules(files):
            sys.exit(f"sample {name}: {keeps_the_rules(files)}")
        write_dir(folder / name, files)
        print(f"sample {name}: {sum(len(rows) for rows in files.values())} rows")


def fuzz(port: Path, sqlite: str, seconds: float, tmp: Path) -> int:
    end, n = time.monotonic() + seconds, 0
    sizes = {"plots": (12,), "leases": (14, 6), "duties": (30,), "usage": (4, 9), "monthly": (5, 7, 200),
             "losses": (3, 8, 2), "shares": (3, 9, 2), "credit": (40, 4)}
    while time.monotonic() < end:
        for report, args in sizes.items():
            files = getattr(Kit(f"fuzz {n}"), report)(*args)
            folder = tmp / "fuzz"
            shutil.rmtree(folder, ignore_errors=True)
            write_dir(folder, files)
            want = original(sqlite, report, folder, tmp)
            got = subprocess.run(["node", str(port / "waterbook.mjs"), report, str(folder)], capture_output=True)
            if got.stdout != want:
                print(f"{report}, seed {n}: {difference(want, got.stdout)} {got.stderr.decode()[:300]}")
                return 1
        n += 1
    print(f"{n} random directories for each report: no difference")
    return 0


def main(argv: list) -> int:
    with tempfile.TemporaryDirectory(prefix="waterbook-") as name:
        tmp = Path(name).resolve()
        if argv == ["samples"]:
            write_samples()
        elif argv[:1] == ["cases"] and len(argv) > 1:
            write_cases(argv[1:], tmp)
        elif argv[:1] == ["fuzz"] and len(argv) in (3, 4):
            return fuzz(Path(argv[1]).resolve(), argv[2], float(argv[3]) if len(argv) == 4 else 60, tmp)
        else:
            sys.exit(__doc__)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
