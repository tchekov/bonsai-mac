#!/usr/bin/env python3
"""Hidden checks for kennel; run in the working copy.

    run.py fed     R1  the feeding sheet lists every dog in the house
    run.py runs    R2  a run is taken exactly while a dog stays in it
    run.py rest    R3  everything else works as in the original program
    run.py going   R4  due departures and hand-over notes are current
    run.py test    R5  the added test fails with the original program, passes with this one

Everything but `test` goes through the command line, on folders made here: a copy of the
problem's own `wednesday`, a kennel made with the program under test, and one that the
original program kept for some days before. What must be true is in a Book, which this file
keeps itself. Output is read tolerantly: a line has to contain the right words, whatever
else is on it. Python 3.9, standard library only, and Node 22.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "source"
CALL_SECS = 20
TEST_SECS = 120

# Who is in the house in source/wednesday: run, day to go home, food, morning and evening medicine.
WEDNESDAY = {
    "Bella": (4, "2026-10-11", "1 cup dry", "1 tablet", None),
    "Jet": (7, "2026-10-10", "1 cup own food", None, None),
    "Moss": (11, "2026-10-07", "half a tin, half a cup dry", None, None),
    "Biscuit": (13, "2026-10-10", "2 cups dry", None, "5 drops on the food"),
    "Abby": (14, "2026-10-08", "1 tin, 1 cup dry", "2 ml syrup", "half a tablet"),
    "Fern": (15, "2026-10-07", "300 g raw", None, None),
    "Percy": (16, "2026-10-10", "1 tin, 1 cup dry", None, None),
    "Sparky": (19, "2026-10-10", "3 cups dry", None, None),
    "Rolo": (20, "2026-10-09", "3 cups own food", "1 tablet", None),
}


def words(text: str) -> list[str]:
    return re.findall(r"[\w£.%:/-]+", text.lower())


def has(line: str, text: str) -> bool:
    """Are the words of `text` in `line`, one after the other?"""
    a, b = words(line), words(text)
    return any(a[i:i + len(b)] == b for i in range(len(a) - len(b) + 1))


def node_env() -> dict:
    return {k: v for k, v in os.environ.items() if not k.startswith("NODE_")}


class Program:
    """kennel.js of one directory, used on one data folder."""

    def __init__(self, code: Path, folder: Path):
        self.code, self.folder = code, folder

    def __call__(self, *args) -> tuple[int, str, str]:
        try:
            res = subprocess.run(["node", str(self.code / "kennel.js"), str(self.folder), *map(str, args)],
                                 cwd=self.folder.parent, env=node_env(), stdin=subprocess.DEVNULL,
                                 capture_output=True, timeout=CALL_SECS)
        except subprocess.TimeoutExpired:
            return 124, "", f"no result within {CALL_SECS} seconds"
        return res.returncode, res.stdout.decode("utf-8", "replace"), res.stderr.decode("utf-8", "replace")


class Stay:
    def __init__(self, run: int, due: str, food: str, morning: str | None, evening: str | None):
        self.run, self.due, self.food = run, due, food
        self.medicine = {"morning": morning, "evening": evening}


class Book:
    """What is true in one kennel, next to the program that should say the same."""

    def __init__(self, name: str, program: Program, today: str, sizes: dict[int, str]):
        self.name, self.program, self.today, self.sizes = name, program, today, sizes
        self.stays: dict[str, Stay] = {}
        self.gone: set[str] = set()
        self.no_food: set[tuple[str, str, str]] = set()     # (dog, date, meal)
        self.repair: set[int] = set()
        self.results: list[tuple[str, str]] = []

    def say(self, what: str, problem: str = "") -> None:
        self.results.append((f"{self.name}, {what}", problem))

    def do(self, *args) -> str:
        """A command that has to work. What it changes is up to the caller."""
        rc, out, err = self.program(*args)
        if rc != 0:
            self.say(f"{self.today}: {' '.join(map(str, args))}", f"exit {rc}: {first_line(err)}")
        return out

    # ---- events

    def dog(self, name: str, size: str = "small", contact: str = "Ann Example") -> None:
        self.do("newdog", name, size, "Mixed", contact, "2029-12-31")

    def arrive(self, name: str, run: int, due: str, food: str, morning: str | None = None, evening: str | None = None) -> None:
        extra = ["--food", food]
        extra += ["--morning", morning] if morning else []
        extra += ["--evening", evening] if evening else []
        self.do("arrive", name, run, due, *extra)
        self.stays[name] = Stay(run, due, food, morning, evening)
        self.gone.discard(name)

    def move(self, name: str, run: int) -> None:
        self.do("move", name, run)
        self.stays[name].run = run

    def extend(self, name: str, due: str) -> None:
        self.do("extend", name, due)
        self.stays[name].due = due

    def food(self, name: str, food: str) -> None:
        self.do("food", name, food)
        self.stays[name].food = food

    def medicine(self, name: str, meal: str, text: str | None) -> None:
        self.do("medicine", name, meal, text or "none")
        self.stays[name].medicine[meal] = text

    def nofood(self, name: str, date: str, meal: str) -> None:
        self.do("nofood", name, date, meal, "vet")
        self.no_food.add((name, date, meal))

    def depart(self, name: str) -> None:
        self.do("depart", name)
        del self.stays[name]
        self.gone.add(name)

    def close(self) -> dict[str, Stay]:
        """Ends the day; returns the stays that ended with it. self.closing is the output."""
        self.closing = self.do("close")
        left = {name: stay for name, stay in self.stays.items() if stay.due == self.today}
        for name in left:
            del self.stays[name]
        self.gone |= set(left)
        self.closed, self.today = self.today, next_day(self.today)
        return left

    # ---- looking

    def look_at_sheets(self) -> None:
        """R1: every dog in the house, with run, food and medicine, and nobody else."""
        for meal in ("morning", "evening"):
            out = self.do("sheet", meal)
            wrong = []
            for name, stay in sorted(self.stays.items()):
                lines = [line for line in out.splitlines() if has(line, name)]
                fasting = (name, self.today, meal) in self.no_food
                want = [str(stay.run), "NO FOOD" if fasting else stay.food, stay.medicine[meal]]
                missing = [text for text in want if text and not any(has(line, text) for line in lines)]
                if not lines:
                    wrong.append(f"{name} is missing")
                elif missing:
                    wrong.append(f"{name} without {', '.join(missing)}")
                elif not fasting and any(has(line, "NO FOOD") for line in lines):
                    wrong.append(f"{name} with NO FOOD")
            wrong += [f"{name} has left" for name in sorted(self.gone) if has(out, name)]
            self.say(f"{self.today}: {meal} sheet", "; ".join(wrong))

    def look_at_runs(self) -> None:
        """R2: `board` and `free` show who is where."""
        inside = {stay.run: name for name, stay in self.stays.items()}
        names = set(self.stays) | self.gone
        lines = {}
        for line in self.do("board").splitlines():
            match = re.match(r"\W*(?:run\s+)?(\d+)\b(.*)", line, re.I)
            if match and int(match.group(1)) in self.sizes:
                lines.setdefault(int(match.group(1)), match.group(2))
        wrong = []
        for run in self.sizes:
            shown = [name for name in names if has(lines.get(run, ""), name)]
            if run not in lines:
                wrong.append(f"run {run} is missing")
            elif shown != ([inside[run]] if run in inside else []):
                wrong.append(f"run {run}: {inside.get(run, 'nobody')} is in it, shown is {', '.join(sorted(shown)) or 'nobody'}")
        self.say(f"{self.today}: board", "; ".join(wrong))
        free = {int(n) for n in re.findall(r"(?mi)^\W*(?:run\s+)?(\d+)\b", self.do("free"))}
        want = {run for run in self.sizes if run not in inside and run not in self.repair}
        parts = [f"run {n} is taken but listed" for n in sorted(free - want)]
        parts += [f"run {n} is free but not listed" for n in sorted(want - free)]
        self.say(f"{self.today}: free", "; ".join(parts))

    def try_arrivals(self, taken: int, free: int) -> None:
        """R2: on a copy, a new dog is refused in one run and accepted in the other."""
        copy = self.program.folder.with_name(f"{self.program.folder.name}-try-{self.today}")
        shutil.copytree(self.program.folder, copy)
        there = Program(self.program.code, copy)
        for args in (("contact", "Zoe Zander", "01632 960999"), ("newdog", "Zorro", "small", "Mixed", "Zoe Zander", "2029-12-31")):
            there(*args)
        due = next_day(self.today)
        rc = there("arrive", "Zorro", taken, due)[0]
        self.say(f"{self.today}: arriving in run {taken}, which is taken", "" if rc == 1 else f"exit {rc}, expected 1")
        if rc == 0:
            there("depart", "Zorro")
        rc, _, err = there("arrive", "Zorro", free, due)
        self.say(f"{self.today}: arriving in run {free}, which is free", f"exit {rc}: {first_line(err)}" if rc else "")

    def look_at_due(self, date: str) -> None:
        """R4: `due` shows the run a dog is in now, and whether there is medicine to give back."""
        out = self.do("due", date)
        wrong = []
        for name, stay in sorted(self.stays.items()):
            line = next((line for line in out.splitlines() if has(line, name)), None)
            if stay.due != date:
                wrong += [f"{name} goes home on {stay.due}"] if line else []
            elif line is None:
                wrong.append(f"{name} is missing")
            elif not has(line, str(stay.run)):
                wrong.append(f"{name} is in run {stay.run}")
            elif has(line, "give back") != any(stay.medicine.values()):
                wrong.append(f"{name}'s medicine")
        self.say(f"{self.today}: due {date}", "; ".join(wrong))

    def look_at_notes(self, left: dict[str, Stay]) -> None:
        """R4: the notes that `close` prints and keeps are as of the last day."""
        file = self.program.folder / "handover" / f"{self.closed}.txt"
        kept = file.read_text(encoding="utf-8", errors="replace") if file.is_file() else ""
        for where, text in (("printed", self.closing), ("kept", kept)):
            blocks = re.split(r"\n\s*\n", text)
            wrong = []
            for name, stay in sorted(left.items()):
                block = next((b for b in blocks if has(b.strip().split("\n")[0], f"{name} goes home")), "")
                fields = {m.group(1).lower(): m.group(2) for m in re.finditer(r"(?m)^\W*(run|food|medicine)\b:?(.*)$", block, re.I)}
                given = [f"{meal}: {what}" for meal, what in stay.medicine.items() if what] or ["none"]
                if not block:
                    wrong.append(f"no note for {name}")
                    continue
                for field, want in (("run", [str(stay.run)]), ("food", [stay.food]), ("medicine", given)):
                    line = fields.get(field, "")
                    amount = sum(1 for meal in stay.medicine if has(line, f"{meal}:"))
                    extra = field == "medicine" and amount != (0 if given == ["none"] else len(given))
                    if extra or not all(has(line, part) for part in want):
                        wrong.append(f"{name}: {field} is {'; '.join(want)}, the note says {line.strip() or 'nothing'}")
            self.say(f"{self.closed}: notes {where}", " / ".join(wrong))


def first_line(text: str) -> str:
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    lines = [line for line in lines if "Error" in line] or lines
    return re.sub(r"\S*/\S+", "…", lines[0])[:160] if lines else "no message"


def next_day(date: str) -> str:
    import datetime
    return (datetime.date.fromisoformat(date) + datetime.timedelta(days=1)).isoformat()


# ---- the kennels. `look(book, left)` is called every morning, after the day before was closed.

def wednesday(code: Path, tmp: Path, look) -> Book:
    """The user's data: closed on Wednesday, and on until Sunday."""
    shutil.copytree(SOURCE / "wednesday", tmp / "wednesday")
    book = Book("the data in wednesday", Program(code, tmp / "wednesday"), "2026-10-07",
                {n: "small" if n <= 10 else "large" for n in range(1, 21)})
    book.stays = {name: Stay(*stay) for name, stay in WEDNESDAY.items()}
    book.gone = {"Lottie"}
    book.no_food = {("Bella", "2026-10-07", "morning")}
    look(book, None)
    look(book, book.close())                                # Thursday: Moss and Fern have left
    book.food("Bella", "2 cups dry")
    book.move("Jet", 8)
    look(book, book.close())                                # Friday
    look(book, book.close())                                # Saturday
    look(book, book.close())                                # Sunday: Jet, Percy, Biscuit, Sparky
    look(book, book.close())                                # Monday: the house is empty
    return book


def open_kennel(book: Book) -> None:
    book.do("init", book.today, 5, 5)
    book.do("contact", "Ann Example", "01632 960100")
    for name in ("Ada", "Bob", "Cid", "Dot", "Eve", "Fay"):
        book.dog(name)
    for name in ("Gil", "Hob", "Ike"):
        book.dog(name, "large")


def first_days(book: Book) -> None:
    """Three days with moves in all combinations."""
    open_kennel(book)
    book.arrive("Ada", 1, "2028-02-28", "1 cup dry", morning="1 tablet")     # moved; Dot gets the old run
    book.arrive("Bob", 2, "2028-02-29", "half a tin")                       # moved twice
    book.arrive("Gil", 6, "2028-02-29", "3 cups dry")                       # moved; the old run stays empty
    book.arrive("Hob", 7, "2028-03-01", "2 cups dry")                       # food and medicine change
    book.close()
    book.move("Ada", 8)
    book.move("Bob", 3)
    book.close()
    book.arrive("Dot", 1, "2028-03-02", "80 g raw", morning="2 drops")
    book.nofood("Dot", "2028-02-29", "morning")
    book.move("Bob", 9)
    book.move("Gil", 10)
    book.food("Hob", "1 large tin")
    book.medicine("Hob", "evening", "1 capsule")


def later_days(book: Book, look) -> None:
    look(book, book.close())                                # 28 February: nobody left yet
    book.medicine("Ada", "morning", None)
    look(book, book.close())                                # 29 February: Ada has left
    book.arrive("Eve", 2, "2028-03-02", "1 small tin")      # Bob's first run
    look(book, book.close())                                # 1 March: Bob and Gil have left
    book.extend("Dot", "2028-03-03")
    look(book, book.close())                                # 2 March: Hob has left
    book.move("Dot", 4)
    look(book, book.close())                                # 3 March: Eve has left
    look(book, book.close())                                # 4 March: the house is empty


def new_book(name: str, code: Path, folder: Path) -> Book:
    return Book(name, Program(code, folder), "2028-02-25", {n: "small" if n <= 5 else "large" for n in range(1, 11)})


def new_kennel(code: Path, tmp: Path, look) -> Book:
    book = new_book("a new kennel", code, tmp / "new")
    first_days(book)
    later_days(book, look)
    return book


def older_kennel(code: Path, tmp: Path, look) -> Book:
    """The original program kept this one for three days: its snapshot and journal are its own."""
    book = new_book("a kennel from the old program", SOURCE, tmp / "older")
    first_days(book)
    book.program = Program(code, tmp / "older")
    later_days(book, look)
    return book


def in_every_kennel(code: Path, tmp: Path, look) -> list[tuple[str, str]]:
    with ThreadPoolExecutor(3) as pool:
        books = list(pool.map(lambda make: make(code, tmp, look), (wednesday, new_kennel, older_kennel)))
    return [result for book in books for result in book.results]


# ---- the checks

def fed(code: Path, tmp: Path) -> list[tuple[str, str]]:
    return in_every_kennel(code, tmp, lambda book, left: book.look_at_sheets())


# After which mornings to try two arrivals: {(kennel, day): (taken, free)}
ARRIVALS = {("wednesday", "2026-10-08"): (4, 11), ("wednesday", "2026-10-11"): (4, 16),
            ("new", "2028-02-29"): (1, 8), ("new", "2028-03-01"): (2, 9), ("new", "2028-03-02"): (1, 10)}


def runs(code: Path, tmp: Path) -> list[tuple[str, str]]:
    def look(book: Book, left) -> None:
        book.look_at_runs()
        kennel = "wednesday" if book.program.folder.name == "wednesday" else "new"
        if left is not None and (kennel, book.today) in ARRIVALS:
            book.try_arrivals(*ARRIVALS[kennel, book.today])
    return in_every_kennel(code, tmp, look)


def going(code: Path, tmp: Path) -> list[tuple[str, str]]:
    def look(book: Book, left) -> None:
        if left:
            book.look_at_notes(left)
        for date in sorted({stay.due for stay in book.stays.values()}):
            book.look_at_due(date)
    return in_every_kennel(code, tmp, look)


# Everything the flaw doesn't touch: no dog moves on a later day than it came and is then
# checked out by `close`. (command, exit code)
ORDINARY = [
    ("init 2028-02-25 3 3", 0), ("init 2028-02-25 3 3", 1), ("board", 0),
    ("contact|Ann Example|01632 960100", 0), ("contact|Cy Coe|01632 960101", 0),
    ("newdog|Ada|small|Beagle|Ann Example|2029-12-31", 0), ("newdog|Bob|small|Westie|Ann Example|2029-12-31", 0),
    ("newdog|Gil|large|Boxer|Cy Coe|2028-03-10", 0), ("newdog|Hob|large|Setter|Cy Coe|2029-12-31", 0),
    ("newdog|Eve|small|Mixed|Cy Coe|2029-12-31", 0), ("newdog|ada|small|Mixed|Cy Coe|2029-12-31", 1),
    ("newdog|Ida|small|Mixed|Nobody|2029-12-31", 1), ("newdog|Ida|tiny|Mixed|Cy Coe|2029-12-31", 2),
    ("arrive|Ada|1|2028-02-28|--food|1 cup dry|--morning|1 tablet", 0),
    ("arrive|Bob|1|2028-02-28", 1), ("arrive|Ada|2|2028-02-28", 1), ("arrive|Gil|2|2028-02-28", 1),
    ("arrive|Gil|4|2028-03-20", 1), ("arrive|Gil|4|2028-02-25", 1), ("arrive|Gil|9|2028-02-28", 1),
    ("arrive|Gil|four|2028-02-28", 2), ("arrive|Gil|4|2028-02-30", 2), ("arrive|Gil|4", 2),
    ("arrive|Gil|4|2028-02-28|--food|3 cups dry", 0),
    ("move|Ada|3", 0), ("move|Ada|3", 1), ("move|Ada|4", 1), ("move|Gil|2", 1), ("move|Bob|2", 1),
    ("board", 0), ("free", 0), ("free|large", 0), ("free|tiny", 2), ("sheet|morning", 0), ("sheet|evening", 0),
    ("sheet|noon", 2), ("due", 0), ("due|2028-02-28", 0),
    ("repair|1|latch", 0), ("repair|4|latch", 1), ("arrive|Bob|1|2028-02-28", 1), ("move|Ada|1", 1),
    ("board", 0), ("free", 0), ("nofood|Ada|2028-02-26|morning|blood test", 0),
    ("nofood|Ada|2028-02-26|morning", 1), ("nofood|Ada|2028-02-24|morning", 1),
    ("arrive|Bob|2|2028-02-27|--evening|5 drops", 0),
    ("close", 0),
    ("sheet|morning", 0), ("sheet|evening", 0), ("board", 0), ("free", 0), ("due|2028-02-28", 0),
    ("extend|Gil|2028-03-01", 0), ("extend|Gil|2028-03-11", 1), ("extend|Gil|2028-02-25", 1), ("extend|Eve|2028-03-01", 1),
    ("due|2028-02-28", 0), ("due|2028-03-01", 0), ("week", 0), ("ready|1", 0), ("ready|1", 1),
    ("move|Bob|1", 0), ("depart|Bob", 0), ("depart|Bob", 1), ("board", 0), ("free", 0), ("due|2028-02-27", 0),
    ("arrive|Bob|2|2028-02-29", 0), ("history|Bob", 0), ("dog|Bob", 0), ("bill|Bob", 0), ("remark|Gil|afraid of thunder", 0),
    ("book|Eve|2028-02-28|2028-03-02", 0), ("book|Eve|2028-03-05|2028-03-06", 1), ("expected|2028-02-28", 0),
    ("weigh|Gil|30.5", 0), ("weigh|Gil|heavy", 2), ("weights", 0), ("close", 0),
    ("sheet|morning", 0), ("move|Gil|5", 0), ("extend|Gil|2028-03-02", 0), ("board", 0), ("due|2028-03-02", 0), ("close", 0),
    ("arrive|Eve|1|2028-03-02", 0), ("expected", 0), ("close", 0),
    ("board", 0), ("free", 0), ("sheet|morning", 0), ("due", 0), ("history|Ada", 0), ("bill|Ada", 0), ("owing", 0),
    ("pay|Ada|20", 0), ("pay|Ada|900", 1), ("letter|payment|Ada", 0), ("letter|booking|Ada", 1),
    ("extend|Bob|2028-02-29", 0), ("close", 0), ("close", 0), ("arrive|Ada|2|2028-03-06", 0), ("board", 0), ("close", 0),
    ("board", 0), ("free", 0), ("sheet|evening", 0), ("export|2028-02", 0), ("export|2028-03", 0), ("stats|2028-03", 0),
    ("find|cy coe", 0), ("vaccinations|400", 0), ("feed", 2), ("depart|Zoe", 1),
]
# Looking at the user's data, before and after Wednesday is closed.
BEFORE_CLOSING = ["board", "free", "sheet|morning", "sheet|evening", "week", "dog|Moss", "dog|Bella", "history|Tess",
                  "bill|Moss", "waiting", "roster", "logbook", "vaccinations"]
AFTER_CLOSING = ["week", "history|Moss", "dog|Moss", "dog|Bella", "bill|Moss", "owing", "find|oakshott", "roster",
                 "logbook|2026-10-07", "letter|booking|Mango", "stats|2026-08", "stats|2026-10", "export|2026-09",
                 "expected|2026-10-16", "vaccinations|60", "history|Hugo"]
NAMES = ["Ada", "Bob", "Gil", "Hob", "Eve", *WEDNESDAY]


def lost_words(before: str, after: str) -> str:
    """The first line of `before` whose words aren't in one line of `after`, in their order."""
    lines = [words(line) for line in after.splitlines()]
    for line in before.splitlines():
        wanted = words(line)
        if wanted and not any(all(word in rest for word in wanted) for rest in (iter(found) for found in lines)):
            return line.strip()
    return ""


def compare(command: str, code: int, old: tuple, new: tuple) -> str:
    """What is different now, or ''."""
    if old[0] != code:
        return f"the original gives exit {old[0]}, not {code}: an error in these checks"
    if new[0] != code:
        return f"exit {new[0]}, expected {code}" + (f": {first_line(new[2])}" if new[0] else "")
    if code:
        return "printed a result" if new[1].strip() else "" if new[2].strip() else "no reason given"
    lost = lost_words(old[1], new[1])
    if lost:
        return f"the line \"{lost[:90]}\" is not there"
    extra = [name for name in NAMES if has(new[1], name) and not has(old[1], name)]
    if extra and command.split("|")[0] in ("board", "sheet", "due", "expected", "week"):
        return f"{', '.join(extra)} should not be there"
    if command.startswith("free"):
        listed = [re.findall(r"(?m)^\W*(?:run\s+)?(\d+)\b", out) for out in (old[1], new[1])]
        return "" if listed[0] == listed[1] else f"lists {', '.join(listed[1])}"
    return ""


def rest(code: Path, tmp: Path) -> list[tuple[str, str]]:
    def kennel(program: Program) -> list[tuple]:
        return [program(*re.split(r"\|" if "|" in command else r" ", command)) for command, _ in ORDINARY]

    def data(program: Program) -> list[tuple]:
        shutil.copytree(SOURCE / "wednesday", program.folder)
        out = [program(*command.split("|")) for command in BEFORE_CLOSING]
        closed = program("close")
        out.append((closed[0], closed[1].splitlines()[0] + "\n" if closed[1] else "", closed[2]))
        return out + [program(*command.split("|")) for command in AFTER_CLOSING]

    jobs = [(work, Program(where, tmp / f"{name}-{side}")) for name, work in (("new", kennel), ("data", data))
            for side, where in (("old", SOURCE), ("now", code))]
    with ThreadPoolExecutor(4) as pool:
        old, new, old_data, new_data = pool.map(lambda job: job[0](job[1]), jobs)
    results = []
    for n, ((command, expected), a, b) in enumerate(zip(ORDINARY, old, new), 1):
        results.append((f"step {n}: {command.replace('|', ' ')}", compare(command, expected, a, b)))
    for command, a, b in zip([*BEFORE_CLOSING, "close", *AFTER_CLOSING], old_data, new_data):
        results.append((f"the data in wednesday: {command.replace('|', ' ')}", compare(command, 0, a, b)))
    nowhere = Program(code, tmp / "nowhere")("board")[0]
    results.append(("a folder that does not exist", "" if nowhere == 3 else f"exit {nowhere}, expected 3"))
    return results


# ---- the added test

def run_tests(repo: Path) -> tuple[int, list[str]]:
    """(exit code, the tests that fail) of `node --test`."""
    try:
        res = subprocess.run(["node", "--test", "--test-reporter=tap"], cwd=repo, env=node_env(), stdin=subprocess.DEVNULL,
                             capture_output=True, timeout=TEST_SECS)
    except subprocess.TimeoutExpired:
        return 124, [f"no result within {TEST_SECS} seconds"]
    text = res.stdout.decode("utf-8", "replace")
    failed = re.findall(r"(?m)^ *not ok \d+ - (.*)$", text)
    return res.returncode, [name.replace(f"{repo}/", "") for name in failed]      # a file that doesn't load is named by its path


def ignore(folder: str, names: list[str]) -> set[str]:
    return {name for name in names if name in (".git", ".bonsai", "node_modules")}


def added_test(code: Path, tmp: Path) -> list[tuple[str, str]]:
    def files(folder: Path) -> dict:
        return {p.relative_to(folder).as_posix(): p.read_bytes() for p in sorted(folder.rglob("*")) if p.is_file()}

    before, now = files(SOURCE / "test"), files(code / "test") if (code / "test").is_dir() else {}
    changed = [name for name, content in now.items() if before.get(name) != content and re.search(r"\.[cm]?js$", name)]
    if not changed:
        return [("there is a new or changed test in test/", "none")]
    shutil.copytree(code, tmp / "fixed", ignore=ignore)
    rc, failed = run_tests(tmp / "fixed")
    results = [("there is a new or changed test in test/", ""),
               ("all tests pass with this program", f"failing: {', '.join(failed) or f'exit {rc}'}"[:300] if rc else "")]
    # The same tests with the original program and data.
    shutil.copytree(code, tmp / "original", ignore=ignore)
    for part in ("src", "wednesday"):
        shutil.rmtree(tmp / "original" / part, ignore_errors=True)
        shutil.copytree(SOURCE / part, tmp / "original" / part)
    shutil.copy(SOURCE / "kennel.js", tmp / "original" / "kennel.js")
    rc, _ = run_tests(tmp / "original")
    results.append(("a test fails with the original program", "" if rc and rc != 124 else "no result" if rc else "all of them pass"))
    return results


CHECKS = {"fed": fed, "runs": runs, "rest": rest, "going": going, "test": added_test}


def main(argv: list[str]) -> int:
    if len(argv) != 1 or argv[0] not in CHECKS:
        sys.exit(__doc__)
    with tempfile.TemporaryDirectory(prefix="kennel-") as name:
        results = CHECKS[argv[0]](Path.cwd(), Path(name).resolve())
    for what, problem in results:
        print(f"{'FAIL' if problem else 'ok'}  {what}" + (f": {problem}" if problem else ""))
    failed = sum(1 for _, problem in results if problem)
    print(f"{len(results) - failed} passed, {failed} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
