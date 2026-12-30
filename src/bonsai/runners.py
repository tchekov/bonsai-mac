"""Which bonsai runs are going on right now, on this machine.

Every `bonsai task` loop and every single-session eval run keeps a small file in
~/.local/state/bonsai/runners/<pid>.json while it runs. Whatever could cut a run off
(restarting the model server, another run on a different profile) asks here first, and
`bonsai watch` and `bonsai status` find the running task from any folder. Entries whose
process is gone are dropped when read. The file also says what the logs can't, for the live view
of `bonsai watch`: the run's limits and what the model does right now.
"""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

from . import config as cfg
from . import ui
from .plan import Plan
from .proc import pid_alive


def runners_dir() -> Path:
    return cfg.state_dir() / "runners"


_mine: dict = {}        # what this process noted about its own run


def register(project: Path, local: bool, profile: str = "", kind: str = "task", **facts) -> dict:
    """Note this process as running sessions in `project`.

    kind "task": a `bonsai task` loop, which holds the plan lock; "single": a single-session
    eval run, which has no plan; "bench": a benchmark in a suite, which has no session. `local`: it
    uses the local model server. `facts`: "minutes" (the run's limit), "used" (seconds of them, before
    this process), "ends_at" (the context that ends a session), "tool_limit" and "model"."""
    info = {"project": str(project), "pid": os.getpid(), "local": local, "profile": profile,
            "kind": kind, "started": time.strftime("%Y-%m-%dT%H:%M:%S"), **facts}
    _mine.clear()
    _mine.update(info)
    _write()
    return info


def _write() -> None:
    """Whole or not at all: others read it at any moment."""
    runners_dir().mkdir(parents=True, exist_ok=True)
    path = runners_dir() / f"{os.getpid()}.json"
    part = path.with_suffix(".part")
    part.write_text(json.dumps(_mine) + "\n")
    part.replace(path)


def note(**facts) -> None:
    """Add to what register() noted, if this process has a run and something changed."""
    if _mine and any(_mine.get(key) != value for key, value in facts.items()):
        _mine.update(facts)
        try:
            _write()
        except OSError:         # a full disk must not end the run
            pass


def text_file(pid: int = 0) -> Path | None:
    """Where the run of process `pid` keeps the answer that the model is writing (livetext.py); by
    default this process's, None if it has no run."""
    if not pid and not _mine:
        return None
    return runners_dir() / f"{pid or os.getpid()}.text"


def _drop(pid: int) -> None:
    for path in (runners_dir() / f"{pid}.json", text_file(pid)):
        try:
            path.unlink()
        except OSError:
            pass


def unregister() -> None:
    _mine.clear()
    _drop(os.getpid())


def _live(include_self: bool) -> list[dict]:
    found = []
    for path in sorted(runners_dir().glob("*.json")) if runners_dir().is_dir() else []:
        try:
            info = json.loads(path.read_text())
            pid = int(info["pid"])
            project = Path(info["project"])
            noted = path.stat().st_mtime
        except (OSError, ValueError, KeyError, TypeError):
            continue
        if pid == os.getpid() and not include_self:
            continue
        alive = Plan(project).lock_owner() == pid if info.get("kind", "task") == "task" else pid_alive(pid, noted)
        if alive:
            found.append(info)
            continue
        _drop(pid)          # its process is gone
    return found


def running_tasks() -> list[dict]:
    """The runs going on now in other processes (stale entries are dropped)."""
    return _live(include_self=False)


def live_projects() -> set[Path]:
    """The working copies that have a run going on right now, in any process."""
    return {Path(r["project"]).resolve() for r in _live(include_self=True)}


def local_runs() -> list[dict]:
    """The runs of other processes that use the local model server."""
    return [r for r in running_tasks() if r.get("local", True)]


def active_project() -> Path | None:
    """Project of the newest `bonsai task` loop on this machine, this process's included."""
    loops = [r for r in _live(include_self=True) if r.get("kind", "task") == "task"]
    newest = max(loops, key=lambda r: str(r.get("started", "")), default=None)
    return Path(newest["project"]) if newest else None


def resolve_task_dir(directory: str | None) -> Path:
    """--dir if given; else this directory if a run is active here; else the active run; else here."""
    if directory:
        return Path(directory).expanduser()
    here = Path.cwd()
    if Plan(here).exists() and Plan(here).lock_owner():
        return here
    return active_project() or here


def local_model_free(target, exclusive: bool, assume_yes: bool = False) -> bool:
    """Can this run use the local model server? Two runs that need different profiles load
    them in turn, and each load ends the other's request ("upstream command exited
    prematurely"). With the same profile both only get slower, so that is asked (`assume_yes`:
    -y); with `exclusive` (eval runs: they measure the model alone) it isn't possible either."""
    if target.profile is None:
        return True
    others = local_runs()
    if not others:
        return True
    other = others[0]
    theirs = other.get("profile") or ""
    if not exclusive and theirs == target.profile.tag:
        ui.warn(f"another run uses the same model: {ui.home_path(other['project'])}. Together, each is slower")
        if ui.confirm("Start this one anyway?", default=False, assume_yes=assume_yes):
            return True
        ui.info("not started" + ("" if sys.stdin.isatty() else " (`-y` starts it without asking)"))
        return False
    ui.fail(f"another run uses the local model: {ui.home_path(other['project'])} "
            f"({theirs or 'a local profile'}, pid {other['pid']})")
    if theirs and theirs != target.profile.tag:
        ui.hint(f"with {target.profile.tag} as well, the server would load the two models in turn and each load "
                "would cut off the other run's session")
    else:
        ui.hint("an eval run measures the model alone; sharing it would skew time and speed")
    ui.hint(f"wait for it to end, or stop it (Ctrl-C in its terminal, or `kill {other['pid']}`)")
    return False
