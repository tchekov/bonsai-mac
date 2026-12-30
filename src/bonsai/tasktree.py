"""The tree of a task: it gets a shoot in every session and blossoms when the plan is done.

The live view shows it while it has room (taskview.py), and `bonsai status --tree` instead of bonsai's own
tree. Everything that decides how it looks is in the plan and its logs, so it is the same tree in both, and
in a run that goes on the next day. treeart.py draws it.
"""
from __future__ import annotations

import zlib
from dataclasses import dataclass
from functools import lru_cache

from . import treeart, ui
from .plan import Plan

SMALL = 29, 10          # columns and rows: as large as bonsai's own tree
MEDIUM = 56, 22         # in the live view
MOST = 99               # sessions; the longest run so far had 49

SPECIES = {"bonsai": "pine", "qwen-35b": "cherry", "glimmer": "fir"}
OTHERS = "willow", "windswept", "squares", "spiral"     # for cloud models


@dataclass(frozen=True)
class Tree:
    species: str
    sessions: int
    seed: str
    state: str          # as in treeart.draw

    def lines(self, cols: int, rows: int) -> list[str]:
        """`rows` lines, each `cols` wide."""
        return list(_lines(self, cols, rows, ui.COLOR))


@lru_cache(maxsize=4)       # the live view asks ten times a second
def _lines(tree: Tree, cols: int, rows: int, colour: bool) -> tuple[str, ...]:
    out = []
    for cells in treeart.draw(tree.species, tree.sessions, cols, rows, tree.seed, tree.state):
        line, last = "", (0, 0)
        for char, front, back in cells:
            if not colour:                      # two colours in a cell are one full block
                char = "█" if back else char
            elif (front, back) != last:
                line += "\033[0" + (f";38;5;{front}" if front else "") + (f";48;5;{back}" if back else "") + "m"
                last = front, back
            line += char
        out.append(line + ("\033[0m" if last != (0, 0) else ""))
    return tuple(out)


def species(model: str) -> str:
    """Every local model has its own; a cloud model gets one of the others, and always the same."""
    return SPECIES.get(model) or OTHERS[zlib.crc32(model.encode()) % len(OTHERS)]


def first_model(records: list[dict], model: str) -> str:
    """The model of a plan's first session, before that `model`."""
    return next((r["model"] for r in records if isinstance(r.get("model"), str)), model)


def of_plan(state: dict, records: list[dict], model: str, working: bool = False) -> Tree:
    """The tree of a plan, from its state.json and its sessions' records. first_model decides what grows.
    `working`: one more session goes on right now."""
    status = Plan.overall_status(state)
    stuck = status == "blocked" and not any(t.waits_for_answer for t in Plan.tasks(state))
    return Tree(species(first_model(records, model)), max(1, min(MOST, len(records) + working)), str(state.get("created")),
                "finished" if status == "done" else "stuck" if stuck else "growing")


def largest(cols: int, rows: int) -> tuple[int, int] | None:
    """The size of the largest tree in `cols` x `rows`, or None if not even a small one fits. A tree needs
    about 2.5 columns per row."""
    rows = min(rows, int(cols / 2.5))
    cols = min(cols, int(rows * 2.9))
    return (cols, rows) if cols >= SMALL[0] and rows >= SMALL[1] else None
