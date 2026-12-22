#!/usr/bin/env python3
"""Makes source/current.db and source/archive.db: python3 make_data.py [FOLDER]

It lives through 2012 to 11 January 2026: members enter sightings, the nightly job copies
what the original tools/archive.sh would copy, reviewers correct entries later. A sighting
reaches the archive only if it was entered before the night after its day. The rows are the
same every time; the bytes of the files depend on the SQLite version.
"""
from __future__ import annotations

import random
import sqlite3
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

SOURCE = Path(__file__).resolve().parent.parent / "source"
FIRST, SPLIT, LAST = date(2012, 1, 1), date(2021, 1, 1), date(2026, 1, 11)
PER_YEAR = {2012: 640, 2013: 860, 2014: 1080, 2015: 1240, 2016: 1390, 2017: 1530, 2018: 1660, 2019: 1790, 2020: 1974,
            2021: 3720, 2022: 3890, 2023: 3810, 2024: 4060, 2025: 4180, 2026: 4300}
# How much is seen in each month
MONTHS = (1.0, 0.95, 1.15, 1.3, 1.35, 0.9, 0.7, 0.85, 1.15, 1.25, 1.0, 0.8)

EVENING = ("Ruth A.", "Ines B.", "Henrik V.", "Marta K.", "Olav S.", "Priya N.", "Colm D.", "Greta L.", "Yusuf T.",
           "Agnes W.", "Pavel R.", "Lotte H.", "Bram E.", "Noor F.", "Edda M.", "Samuel O.", "Wilma P.", "Karin J.")
NOTEBOOK = {"Gustav Z.": 2012, "Hedda C.": 2016, "Aart Q.": 2020}      # since
PLACES = ("North hide", "South hide", "Mill pond", "Reed bed", "Causeway", "Long meadow", "Alder wood", "Old sluice",
          "Gravel island", "Sheep pasture", "Willow bank", "Harbour wall", "Sewage works", "Railway bridge")
# name, weight, usual size of a group, months it is there, what it is taken for
SPECIES = (
    ("Mallard", 9, 14, "all", "Gadwall"), ("Gadwall", 4, 8, "all", "Mallard"), ("Teal", 6, 22, "winter", "Garganey"),
    ("Garganey", 1, 2, "spring", "Teal"), ("Wigeon", 4, 35, "winter", "Teal"), ("Shoveler", 4, 9, "winter", "Mallard"),
    ("Tufted duck", 6, 18, "all", "Scaup"), ("Scaup", 0.5, 2, "winter", "Tufted duck"),
    ("Goldeneye", 3, 5, "winter", "Tufted duck"), ("Greylag goose", 6, 40, "all", "Bean goose"),
    ("Bean goose", 1, 25, "winter", "Greylag goose"), ("Mute swan", 5, 4, "all", "Whooper swan"),
    ("Whooper swan", 1.5, 9, "winter", "Mute swan"), ("Great crested grebe", 5, 4, "all", "Little grebe"),
    ("Little grebe", 4, 2, "all", "Great crested grebe"), ("Cormorant", 6, 7, "all", "Great crested grebe"),
    ("Grey heron", 7, 2, "all", "Bittern"), ("Bittern", 1, 1, "winter", "Grey heron"),
    ("Great white egret", 4, 3, "all", "Little egret"), ("Little egret", 2, 2, "summer", "Great white egret"),
    ("White stork", 2, 2, "summer", "Great white egret"), ("Marsh harrier", 4, 1, "summer", "Hen harrier"),
    ("Hen harrier", 1, 1, "winter", "Marsh harrier"), ("Common buzzard", 6, 2, "all", "Red kite"),
    ("Red kite", 3, 1, "summer", "Common buzzard"), ("Kestrel", 5, 1, "all", "Sparrowhawk"),
    ("Sparrowhawk", 3, 1, "all", "Kestrel"), ("White-tailed eagle", 1, 1, "all", "Common buzzard"),
    ("Water rail", 2, 1, "all", "Moorhen"), ("Moorhen", 5, 3, "all", "Coot"), ("Coot", 7, 25, "all", "Moorhen"),
    ("Lapwing", 6, 45, "all", "Golden plover"), ("Golden plover", 2, 60, "autumn", "Lapwing"),
    ("Common snipe", 4, 5, "autumn", "Jack snipe"), ("Jack snipe", 0.5, 1, "winter", "Common snipe"),
    ("Common sandpiper", 3, 2, "summer", "Green sandpiper"), ("Green sandpiper", 3, 2, "autumn", "Common sandpiper"),
    ("Wood sandpiper", 2, 4, "spring", "Green sandpiper"), ("Redshank", 3, 5, "summer", "Spotted redshank"),
    ("Spotted redshank", 1, 2, "autumn", "Redshank"), ("Greenshank", 2, 2, "autumn", "Redshank"),
    ("Ruff", 2, 8, "spring", "Redshank"), ("Black-headed gull", 6, 60, "all", "Common gull"),
    ("Common gull", 3, 15, "winter", "Black-headed gull"), ("Common tern", 4, 8, "summer", "Black tern"),
    ("Black tern", 1, 5, "spring", "Common tern"), ("Kingfisher", 5, 1, "all", "Bluethroat"),
    ("Cuckoo", 2, 1, "spring", "Sparrowhawk"), ("Swift", 3, 25, "summer", "Sand martin"),
    ("Sand martin", 3, 20, "summer", "Swift"), ("Bluethroat", 2, 1, "spring", "Reed bunting"),
    ("Reed warbler", 4, 4, "summer", "Sedge warbler"), ("Sedge warbler", 3, 2, "summer", "Reed warbler"),
    ("Bearded reedling", 2, 6, "autumn", "Reed bunting"), ("Reed bunting", 4, 4, "all", "Bearded reedling"),
    ("Penduline tit", 1, 2, "spring", "Bearded reedling"), ("Yellow wagtail", 3, 6, "summer", "Grey wagtail"),
    ("Grey wagtail", 1, 1, "autumn", "Yellow wagtail"), ("Starling", 4, 150, "all", "Blackbird"),
    ("Osprey", 1, 1, "autumn", "Common buzzard"), ("Crane", 2, 30, "autumn", "White stork"))
SEASON = {"all": range(1, 13), "winter": (10, 11, 12, 1, 2, 3), "summer": (4, 5, 6, 7, 8, 9), "spring": (4, 5, 6),
          "autumn": (8, 9, 10, 11)}
REMARKS = ("two pairs, one of them with young", "flew off towards the harbour", "on the ice near the outflow",
           "photo on the website", "together with the ringed birds from last week", "heard only, close to the path",
           "one of them with a colour ring on the left leg", "far out, count is approximate", "resting on the shingle",
           "feeding along the edge of the reeds", "in the evening light, seen well for ten minutes",
           "mostly females and young birds", "disturbed by a dog and gone afterwards", "first of the year",
           "carrying nest material", "on the usual post", "seen from the hide with several others",
           "in the flooded part of the field", "very calm, no wind, good view", "came in from the north before the rain")
# (day, how many): deleted again later, as the log says; their ids are gone
REMOVED = {date(2022, 5, 14): 6, date(2025, 9, 5): 4}


def month_end(day: date) -> date:
    return (day.replace(day=28) + timedelta(days=4)).replace(day=1) - timedelta(days=1)


def stamp(day: date, rng: random.Random, start: int = 17 * 60, end: int = 22 * 60 + 40) -> str:
    minute = rng.randint(start, end)
    return f"{day} {minute // 60:02d}:{minute % 60:02d}"


def night_after(seen: str) -> str:
    """When the nightly job looks at this day: the next morning at 2:30."""
    return f"{date.fromisoformat(seen) + timedelta(days=1)} 02:30"


def entries(rng: random.Random) -> list[tuple]:
    """(entered_at, seen_on, observer, place, species, count, remark, real), in the order of entry.
    `real` is False for the entries that were removed again."""
    found = []
    day = FIRST
    while day <= LAST:
        share = MONTHS[day.month - 1] / sum(MONTHS) / month_end(day).day * (1.8 if day.weekday() >= 5 else 0.68)
        mean = PER_YEAR[day.year] * share
        for _ in range(max(0, round(rng.gauss(mean, mean ** 0.5)))):
            species = rng.choices(SPECIES, [s[1] if day.month in SEASON[s[3]] else 0.02 for s in SPECIES])[0]
            books = [name for name, since in NOTEBOOK.items() if since <= day.year]
            if rng.random() < 0.0142 * len(books):
                observer = rng.choice(books)
                entered = month_end(day)
                if entered > LAST:
                    continue                # still in the notebook
            else:
                observer = rng.choice(EVENING)
                entered = day + timedelta(days=0 if rng.random() > 0.003 else rng.randint(1, 4))
                if entered > LAST:
                    continue
            count = max(1, round(rng.lognormvariate(0, 0.7) * species[2]))
            remark = rng.choice(REMARKS) if rng.random() < 0.38 else None
            found.append((stamp(entered, rng), str(day), observer, rng.choice(PLACES), species[0], count, remark, True))
        for _ in range(REMOVED.get(day, 0)):
            found.append((stamp(day, rng), str(day), "", "", "", 0, None, False))
        day += timedelta(days=1)
    return sorted(found, key=lambda e: e[0])


def corrected(row: tuple, rng: random.Random) -> tuple | None:
    """The row after a reviewer has corrected it, or None if that would be after the last day."""
    number, seen, entered, observer, place, species, count, remark, _ = row
    when = datetime.fromisoformat(entered).date() + timedelta(days=rng.randint(4, 60))
    if when > LAST:
        return None
    if rng.random() < 0.55:
        species = next(s[4] for s in SPECIES if s[0] == species)
    else:
        count = rng.choice([c for c in (count * 10, count + 1, count + 2, max(1, count // 2), max(1, count - 1))
                            if c != count])
    return number, seen, entered, observer, place, species, count, remark, stamp(when, rng, 9 * 60)


def make(folder: Path) -> None:
    rng = random.Random(20260112)
    archive, current = [], []
    for number, (entered, seen, observer, place, species, count, remark, real) in enumerate(entries(rng), 1):
        row = (number, seen, entered, observer, place, species, count, remark, None)
        if not real:
            continue
        if entered < str(SPLIT):            # the old system, taken over as it was
            archive.append(row)
            continue
        if entered < night_after(seen):
            archive.append(row)
        current.append((corrected(row, rng) if rng.random() < 0.0165 else None) or row)
    for name, rows in (("current.db", current), ("archive.db", archive)):
        path = folder / name
        path.unlink(missing_ok=True)
        db = sqlite3.connect(path)
        db.executescript((SOURCE / "schema.sql").read_text())
        db.executemany("INSERT INTO sightings VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", rows)
        db.commit()
        db.execute("VACUUM")
        db.close()


if __name__ == "__main__":
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else SOURCE
    target.mkdir(parents=True, exist_ok=True)
    make(target)
