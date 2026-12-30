"""`bonsai eval garden`: the recorded runs as trees, on the shelves of `bonsai garden` (bonsai/garden.py)."""
from __future__ import annotations

import json
from pathlib import Path

from bonsai import garden as notes
from bonsai import gardenview, tasktree, ui

from .collection import read_runs


def plants(root: Path) -> list[gardenview.Plant]:
    """The runs that had a plan, oldest first. One that was interrupted before its first task was done is left
    out, as in your own garden: in December those were 18 of 19 runs without a finished task."""
    found = []
    for rdir, info in read_runs(root):
        m = info.get("metrics") or {}
        done, _, tasks = str(m.get("tasks_done") or "").partition("/")
        if not m.get("sessions") or not tasks or info["status"] == "running" or done == "0" and info["status"] == "interrupted":
            continue
        try:
            state = json.loads((rdir / "plan" / "state.json").read_text())
            tree = tasktree.of_plan(state, [{}] * m["sessions"], info["model"])
        except (OSError, ValueError, AttributeError):
            continue
        found.append(notes.plant(notes.local_time(info["started"]), info["problem"], info["model"], tree, int(done), int(tasks)))
    return found[::-1]


def garden(root: Path) -> int:
    found = plants(root)
    if found:
        gardenview.show(found)
    else:
        ui.info("nothing grows here yet: a run gets its tree when it ends")
    return 0
