"""Run the checks of a finished run again: when a problem's checks were fixed, or when bonsai was
stopped before they were through."""
from __future__ import annotations

from pathlib import Path

from bonsai import ui
from bonsai.config import Settings
from . import interrupted, suitereport
from .collection import EvalError, effective_info, has_process, read_info, run_dirs, unchecked
from .report import finalize


def recheck(root: Path, rdir: Path, settings: Settings, unsafe: bool = False) -> int:
    """`bonsai eval check <run>`: its checks, on what the agent left, and its report. The result
    is what the checks say; that they fail is no error."""
    if effective_info(rdir).get("status") == "running" or has_process(rdir, read_info(rdir)):
        raise EvalError(f"{rdir.name} is still going on")
    if not (rdir / "repo" / ".git").is_dir():
        raise EvalError(f"the working copy of {rdir.name} is gone, so its checks can't run again")
    interrupted.close(rdir)
    finalize(rdir, root, unsafe)
    suitereport.update(root, settings, read_info(rdir))
    return 0


def check_ended(root: Path, settings: Settings, unsafe: bool = False) -> None:
    """Before `bonsai eval run` starts something: the checks of every run that ended without them,
    because bonsai was stopped or the Mac restarted while they ran."""
    for rdir in run_dirs(root):
        try:
            info = effective_info(rdir)
            if (info.get("status") not in ("complete", "timeout", "stopped", "failed") or info.get("stale")
                    or not unchecked(rdir, info) or has_process(rdir, info)):
                continue
            ui.info(f"{rdir.name} ended without its checks: they run now")
            finalize(rdir, root, unsafe)
            suitereport.update(root, settings, info)
        except (OSError, ValueError, EvalError) as exc:
            ui.warn(f"{rdir.name}: {exc}")
