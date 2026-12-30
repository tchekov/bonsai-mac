"""The shelves of `bonsai garden` and `bonsai eval garden`: one per week or per day, the newest at the bottom.

In a terminal you walk through them with the arrow keys (View). Anywhere else, for example in a pipe, show() prints
them all, a week to a shelf.
"""
from __future__ import annotations

import math
import os
import re
import select
import shutil
import sys
import time
from dataclasses import dataclass, replace
from datetime import date, datetime, timedelta

from . import tasktree, ui

ROOM_FOR_NAME = 16      # a small tree gets so many columns if the text below it needs them
STATES = {"finished": "plan finished", "growing": "not finished", "stuck": "only blocked tasks left",
          "stump": "ended before a task was done"}
KEYS = {"\033[A": "up", "\033[B": "down", "\033[C": "right", "\033[D": "left", "\033[H": "first", "\033[F": "last",
        "\033[1~": "first", "\033[4~": "last", "\t": "switch", "q": "quit", "\033": "quit"}
_KEY = re.compile(r"\033(?:[\[O][0-9;]*[A-Za-z~])?|.", re.S)


@dataclass(frozen=True)
class Plant:
    when: datetime          # when its plan was made
    name: str
    model: str
    tree: tasktree.Tree
    done: int               # tasks
    tasks: int


# --------------------------------------------------------------------------- drawing

@dataclass(frozen=True)
class Look:
    """How the plants stand on their shelves: one shelf `by` "week" or "day", and trees `scale` times as large
    as in a small window."""
    by: str = "week"
    scale: float = 1.0

    def size(self, plant: Plant) -> tuple[int, int]:
        """Columns and rows of a tree. At scale 1: 10 x 4 for one session, 17 x 7 for 7, 26 x 11 for 49."""
        rows = round((3.8 + 1.28 * math.log2(plant.tree.sessions)) * self.scale)
        return round(rows * 2.4), rows

    def label(self, plant: Plant) -> str:
        return (f"{plant.when.day} " if self.by == "week" else "") + ui.safe(plant.name)

    def wide(self, plant: Plant) -> int:
        return max(self.size(plant)[0], min(len(self.label(plant)), ROOM_FOR_NAME))

    def fitting(self, plants: list[Plant], cols: int) -> int:
        """How many of them stand side by side in `cols`, with a free column before each: at least one."""
        used = 0
        for i, plant in enumerate(plants):
            used += 1 + self.wide(plant)
            if used > cols:
                return max(1, i)
        return len(plants)

    def height(self, plants: list[Plant]) -> int:
        """With the board and the names."""
        return max(self.size(p)[1] for p in plants) + 2

    def first_day(self, plant: Plant) -> date:
        day = plant.when.date()
        return day - timedelta(days=day.weekday()) if self.by == "week" else day

    def heading(self, plant: Plant) -> str:
        day = self.first_day(plant)
        return f"Week of {day.day} {day:%B %Y}" if self.by == "week" else f"{day:%A}, {day.day} {day:%B %Y}"

    def grouped(self, plants: list[Plant]) -> list[list[Plant]]:
        """A list for each week or day in which something was planted, in the order of `plants`."""
        out: list[list[Plant]] = []
        for plant in plants:
            if not out or self.first_day(plant) != self.first_day(out[-1][0]):
                out.append([])
            out[-1].append(plant)
        return out

    def shelf(self, plants: list[Plant], cols: int, high: int, chosen: Plant | None = None,
              art=tasktree.Tree.lines) -> list[str]:
        """`high` rows for the trees, the board and the names. The board is thicker under `chosen`."""
        rows, board, names, used = [""] * high, "", "", 0
        for plant in plants:
            (w, h), wide = self.size(plant), self.wide(plant)
            left = (wide - w) // 2
            rows = [f"{row} {' ' * left}{line}{' ' * (wide - w - left)}"
                    for row, line in zip(rows, [" " * w] * (high - h) + art(plant.tree, w, h))]
            label = ui.shorten(self.label(plant), wide)
            left, used = (wide - len(label)) // 2, used + 1 + wide
            text = ui.accent(label) if plant is chosen else ui.muted(label)
            names += f" {' ' * left}{text}{' ' * (wide - left - len(label))}"
            board += ui.faint("▀") + (ui.accent("█" * wide) if plant is chosen else ui.faint("▀" * wide))
        return [*(row.rstrip() for row in rows), board + ui.faint("▀" * (cols - used)), names.rstrip()]


def printed(plants: list[Plant], cols: int) -> list[str]:
    """All of them, by week. A week that is too wide goes on on another shelf."""
    out, look = [], Look()
    for week in look.grouped(plants):
        out += ["", f" {ui.bold(look.heading(week[0]))}"]
        while week:
            n = look.fitting(week, cols)
            out += look.shelf(week[:n], cols, look.height(week[:n]) - 2)
            week = week[n:]
    return out[1:]


# --------------------------------------------------------------------------- walking through it

def scale_for(cols: int, rows: int) -> float:
    """From about 110 x 45 on, a larger window shows larger trees and not more of them. But the largest tree takes at
    most half of the width, and two shelves always fit. Quarter steps, so that few sizes have to be drawn while
    you zoom."""
    most = min(math.sqrt(cols * rows / (110 * 45)), cols / 60, (rows / 2 - 6) / 12)
    return max(1.0, math.floor(most * 4) / 4)


class View:
    """What is on the screen follows from the chosen plant: its shelf is in view, scrolled as little as
    possible. Switching between weeks and days keeps it, and so does another size of the window."""

    def __init__(self, plants: list[Plant]) -> None:
        self.plants, self.look = plants, Look()
        self.chosen = plants[-1]
        self.top = 10 ** 6                          # the first line in view; lines() corrects it
        self.first: dict[date, int] = {}            # of a shelf that is too long: the first plant in view
        self.cols = 80
        self.drawn: dict[tuple, list[str]] = {}     # by tree and size: a large one takes 0.1 s, too long for every key
        self.missing = False                        # are there trees in view that lines() had no time for?

    def _on_screen(self, shelf: list[Plant]) -> list[Plant]:
        """The plants of a shelf that are in view, among them the chosen one if it stands there."""
        day, look = self.look.first_day(shelf[0]), self.look
        first = self.first.get(day, 0)
        if self.chosen in shelf:
            at = shelf.index(self.chosen)
            first = min(first, at)
            while first + look.fitting(shelf[first:], self.cols) <= at:
                first += 1
        while first and look.fitting(shelf[first - 1:], self.cols) == len(shelf) - first + 1:
            first -= 1                              # the window got wider: fill it
        self.first[day] = first
        return shelf[first:first + look.fitting(shelf[first:], self.cols)]

    def _middle(self, seen: list[Plant], plant: Plant) -> float:
        before = seen[:seen.index(plant)]
        return sum(1 + self.look.wide(p) for p in before) + self.look.wide(plant) / 2

    def press(self, key: str) -> None:
        shelves = self.look.grouped(self.plants)
        row = next(i for i, shelf in enumerate(shelves) if self.chosen in shelf)
        at = self.plants.index(self.chosen)
        if key in ("left", "right"):
            self.chosen = self.plants[max(0, min(len(self.plants) - 1, at + (1 if key == "right" else -1)))]
        elif key in ("first", "last"):
            self.chosen = self.plants[0 if key == "first" else -1]
        elif key == "switch":
            self.look, self.first = replace(self.look, by="day" if self.look.by == "week" else "week"), {}
        elif key in ("up", "down"):
            to = row + (1 if key == "down" else -1)
            if 0 <= to < len(shelves):
                x, seen = self._middle(self._on_screen(shelves[row]), self.chosen), self._on_screen(shelves[to])
                self.chosen = min(seen, key=lambda p: abs(self._middle(seen, p) - x))

    def lines(self, cols: int, rows: int, seconds: float = math.inf) -> list[str]:
        """The screen. It draws new trees for `seconds`, but at least one. The others stay empty and `missing` is
        set: the next call goes on, so a large window fills up tree by tree and keys work meanwhile."""
        end, had, self.missing = time.monotonic() + seconds, len(self.drawn), False

        def art(tree: tasktree.Tree, w: int, h: int) -> list[str]:
            if (tree, w, h) not in self.drawn:
                if len(self.drawn) > had and time.monotonic() > end:
                    self.missing = True
                    return [" " * w] * h
                self.drawn[tree, w, h] = tree.lines(w, h)
            return self.drawn[tree, w, h]
        self.cols, self.look = cols, replace(self.look, scale=scale_for(cols, rows))
        look = self.look
        shelves = look.grouped(self.plants)
        starts, total = [], 0
        for shelf in shelves:
            starts.append(total)
            total += look.height(shelf) + 2         # the heading, and a free line below
        row, room = next(i for i, shelf in enumerate(shelves) if self.chosen in shelf), max(1, rows - 3)
        low, high = starts[row], starts[row] + look.height(shelves[row]) + 1
        self.top = max(0, min(max(min(self.top, low), high - room), total - 1 - room))
        out = []
        for start, shelf in zip(starts, shelves):
            if start + look.height(shelf) + 2 <= self.top or start >= self.top + room:
                out += [""] * (look.height(shelf) + 2)
                continue
            seen = self._on_screen(shelf)
            left, right = shelf.index(seen[0]), len(shelf) - shelf.index(seen[-1]) - 1
            more = [f"← {left} more"] * bool(left) + [f"{right} more →"] * bool(right)
            out += [f" {ui.bold(look.heading(shelf[0]))}  {ui.muted(f' {ui.DOT} '.join(more))}".rstrip(),
                    *look.shelf(seen, cols, look.height(shelf) - 2, self.chosen, art), ""]
        out = out[self.top:self.top + room]
        return [*out, *[""] * (room - len(out)), "", *self._footer(cols)]

    def _footer(self, cols: int) -> list[str]:
        p, n = self.chosen, self.chosen.tree.sessions
        facts = [f"{n} session{'s' if n != 1 else ''}", f"{p.done} of {p.tasks} task{'s' if p.tasks != 1 else ''}",
                 STATES[p.tree.state], ui.safe(p.model), f"{p.when.day} {p.when:%B, %H:%M}"]
        name = ui.shorten(ui.safe(p.name), cols // 3)
        other = "days" if self.look.by == "week" else "weeks"
        keys = [("←→", "tree"), ("↑↓", "shelf"), ("Tab", other), ("q", "quit")]
        return [ui.clip(f" {ui.bold(name)}  {ui.muted(f' {ui.DOT} '.join(facts))}", cols),
                " " + ui.muted("   ").join(f"{ui.accent(key)} {ui.muted(what)}" for key, what in keys)]


def keys_in(text: str) -> list[str]:
    """What was pressed: a key held down sends several at once."""
    return [KEYS[k] for k in (m.group().replace("\033O", "\033[") for m in _KEY.finditer(text)) if k in KEYS]


def walk(view: View) -> None:
    """Until `q`, Esc or Ctrl-C. The terminal is as it was afterwards."""
    import termios
    import tty
    fd = sys.stdin.fileno()
    before = termios.tcgetattr(fd)
    screen = ui.Screen()
    screen.enter()
    try:
        tty.setcbreak(fd)
        while True:
            window = shutil.get_terminal_size()
            screen.draw(view.lines(window.columns - 1, window.lines, seconds=.05), whole=False)
            if not select.select([fd], [], [], 0 if view.missing else .5)[0]:      # draw the rest, or look at the size again
                continue
            got = os.read(fd, 1024).decode(errors="ignore")
            if got == "\033" and select.select([fd], [], [], .05)[0]:      # not Esc: the rest of an arrow key
                got += os.read(fd, 1024).decode(errors="ignore")
            if not got:                                     # the terminal is gone
                return
            for key in keys_in(got):
                if key == "quit":
                    return
                view.press(key)
    except KeyboardInterrupt:
        pass
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, before)
        screen.leave()


def show(plants: list[Plant]) -> None:
    if ui.TTY and sys.stdin.isatty():
        walk(View(plants))
        return
    ui.say("")
    for line in printed(plants, ui.width() - 2):
        ui.row(line)
    ui.say("")
