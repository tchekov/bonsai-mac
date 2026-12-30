"""`bonsai garden`: every task you gave bonsai, as the tree it grew. gardenview.py draws the shelves.

A finished task leaves no trace outside its project, so bonsai has to note it: one line in garden.jsonl when a
run of `bonsai task` ends. It does that only once you have said yes, in `bonsai setup` or here. `bonsai eval garden`
(bonsai_evals/cli.py) shows the recorded eval runs on the same shelves, and needs no notes.
"""
from __future__ import annotations

import json
import os
import sys
from dataclasses import replace
from datetime import datetime
from pathlib import Path

from . import config as cfg
from . import gardenview, tasktree, ui
from .config import Settings
from .gardenview import Plant
from .plan import Plan, PlanError
from .summary import read_records


# --------------------------------------------------------------------------- the notes

def path() -> Path:
    return cfg.state_dir() / "garden.jsonl"


def note(plan: Plan, model: str, interrupted: bool) -> None:
    """A run of `plan` has ended. A later line about the same plan replaces an earlier one, so nothing is
    rewritten and two runs can't lose each other's notes. A run that you ended before its first task was done
    isn't noted."""
    try:
        state = plan.load()
        records = read_records(plan.logs)
        done, total = Plan.counts(state)
        if not records or interrupted and not done:
            return
        tree = tasktree.of_plan(state, records, model)
        line = {"plan": tree.seed, "project": plan.project.name, "model": tasktree.first_model(records, model),
                "sessions": tree.sessions, "done": done, "tasks": total, "state": tree.state}
        path().parent.mkdir(parents=True, exist_ok=True)
        with path().open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(line, ensure_ascii=False) + "\n")
    except (OSError, PlanError):        # a full disk must not make a finished run fail
        pass


def noted() -> list[Plant]:
    """The plants of your own tasks, oldest first. A line that bonsai can't read is passed over."""
    try:
        lines = path().read_text(encoding="utf-8").splitlines()
    except OSError:
        return []
    found = {}
    for line in lines:
        try:
            d = json.loads(line)
            tree = tasktree.Tree(tasktree.species(d["model"]), int(d["sessions"]), d["plan"], d["state"])
            found[d["project"], d["plan"]] = plant(local_time(d["plan"]), str(d["project"]), d["model"], tree,
                                                   int(d["done"]), int(d["tasks"]))
        except (ValueError, KeyError, TypeError, AttributeError):
            continue
    return sorted(found.values(), key=lambda p: p.when)


def plant(when: datetime, name: str, model: str, tree: tasktree.Tree, done: int, tasks: int) -> Plant:
    """A tree stands in the garden as its last run left it, or as a stump if no task was ever done."""
    if tree.state not in ("growing", "finished", "stuck"):
        raise ValueError(f"no such state: {tree.state}")
    tree = replace(tree, sessions=max(1, min(tasktree.MOST, tree.sessions)), state=tree.state if done else "stump")
    return Plant(when, name, model, tree, done, tasks)


def local_time(stamp: str) -> datetime:
    """A plan's `created`, in the time of this Mac and without a zone, as run.json has it."""
    when = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
    return when.astimezone().replace(tzinfo=None) if when.tzinfo else when


# --------------------------------------------------------------------------- the command

def explain() -> None:
    ui.info("bonsai can keep a garden: `bonsai garden` shows each of your tasks as the tree it grew.")
    ui.hint("For that it notes the date, the folder's name, the model, the number of sessions and tasks, and whether "
            f"it finished, in {ui.home_path(path())}. The notes stay on this Mac.")


def offer(settings: Settings, assume_yes: bool) -> None:
    """For `bonsai setup`: ask once. Only a yes that someone typed turns it on, so `-y` doesn't."""
    if "garden" in cfg.read_config():
        return
    if assume_yes or not sys.stdin.isatty():
        ui.info("garden of your tasks: off " + ui.muted("(what it is: `bonsai garden`)"))
        return
    explain()
    settings.change(garden=ui.confirm("Keep a garden?", default=False))
    ui.ok(f"garden: {'on' if settings.garden else 'off'} " + ui.muted("(to change it: `bonsai garden "
                                                                      f"--{'off' if settings.garden else 'on'}`)"))


def turn_on(settings: Settings) -> int:
    settings.change(garden=True)
    ui.ok("the garden is on: your next task gets a tree in it when its run ends")
    return 0


def turn_off(settings: Settings) -> int:
    settings.change(garden=False)
    ui.ok("the garden is off: bonsai notes nothing about your tasks any more")
    plants = noted()
    if not plants:
        return 0
    many = f"{len(plants)} tree{'s' if len(plants) != 1 else ''}"
    if sys.stdin.isatty() and ui.confirm(f"Delete the notes about the {many} in it too?", default=False):
        try:
            os.remove(path())
        except OSError as exc:
            ui.fail(f"cannot delete {ui.home_path(path())}: {exc.strerror}")
            return 1
        ui.ok("deleted")
    else:
        ui.hint(f"the notes about the {many} stay in {ui.home_path(path())}")
    return 0


def garden(settings: Settings) -> int:
    plants = noted()
    if plants:
        gardenview.show(plants)
    if settings.garden:
        if not plants:
            ui.info("nothing grows here yet: a task gets its tree when its run ends")
        return 0
    if plants:
        ui.hint("the garden is off, so new tasks don't get a tree: `bonsai garden --on`")
        return 0
    explain()
    if sys.stdin.isatty() and ui.confirm("Keep a garden?", default=False):
        return turn_on(settings)
    ui.hint("to turn it on: `bonsai garden --on`")
    return 0
