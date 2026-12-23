"""Copies of the working copy during a run, for problems with a `working` command.

If the state at the end of a run doesn't work, the newest copy that does is scored instead
(checks.score), and the copies show when each milestone was first reached. A thread of the
eval process copies the files every SNAPSHOT_SECS to runs/<id>/snapshots/<seconds since the
start>/, beside the working copy. The agent notices nothing: its files are only read, its git
isn't used, and its sandbox can't read your home folder outside the working copy.

Files unchanged since the copy before are hard links to it, and a copy with no change at all
is dropped. Modification times are kept, so `make` treats a copy like the original. Not
copied: .git, .bonsai, anything that isn't a file, folder or link, and files over MAX_FILE.
"""
from __future__ import annotations

import os
import shutil
import stat
import threading
import time
from pathlib import Path

FOLDER = "snapshots"
SNAPSHOT_SECS = 180
MAX_FILE = 64 * 2**20
SKIP = (".git", ".bonsai")      # at the top of the working copy


def _copy(src: Path, dest: Path, before: Path | None, top: bool = True) -> bool:
    """Copy a folder, linking files unchanged since `before`. Returns True if anything differs.
    What the agent moves, deletes or locks meanwhile is left out: the next copy has it."""
    dest.mkdir()
    try:
        entries = sorted(os.scandir(src), key=lambda e: e.name)
    except OSError:
        return True
    changed = False
    for e in entries:
        if top and e.name in SKIP:
            continue
        old = before / e.name if before else None
        new = dest / e.name
        try:
            info = e.stat(follow_symlinks=False)
            was = os.lstat(old) if old and os.path.lexists(old) else None
            if stat.S_ISLNK(info.st_mode):
                target = os.readlink(e.path)
                os.symlink(target, new)
                changed |= not (was and stat.S_ISLNK(was.st_mode) and os.readlink(old) == target)
            elif stat.S_ISDIR(info.st_mode):
                same_kind = was is not None and stat.S_ISDIR(was.st_mode)
                changed |= _copy(Path(e.path), new, old if same_kind else None, top=False) or not same_kind
            elif stat.S_ISREG(info.st_mode) and info.st_size <= MAX_FILE:
                if (was and stat.S_ISREG(was.st_mode) and was.st_size == info.st_size
                        and was.st_mtime_ns == info.st_mtime_ns and was.st_mode & 0o777 == info.st_mode & 0o777):
                    os.link(old, new)
                else:
                    shutil.copy2(e.path, new, follow_symlinks=False)
                    changed = True
        except OSError:
            changed = True
    if before is not None:
        changed |= bool(set(os.listdir(before)) - set(os.listdir(dest)))
    return changed


class Snapshots(threading.Thread):
    """`with Snapshots(rdir):` around the agent's work. `started`: when the run did, as
    time.monotonic() has it. A run that goes on after an interruption passes the start that
    leaves the pause out, and its copies go on from the earlier ones."""

    def __init__(self, rdir: Path, every: float = 0, started: float | None = None):
        super().__init__(name="snapshots", daemon=True)
        self.repo, self.folder, self.every = rdir / "repo", rdir / FOLDER, every or SNAPSHOT_SECS
        self.started = time.monotonic() if started is None else started
        self.last: Path | None = next(reversed(taken(rdir)), None)
        self.done = threading.Event()

    def __enter__(self) -> "Snapshots":
        self.folder.mkdir(exist_ok=True)
        self.start()
        return self

    def __exit__(self, *exc) -> None:
        self.done.set()
        self.join(timeout=60)

    def run(self) -> None:
        while True:
            try:
                self.take()
            except OSError:         # a full disk, say: never the run's problem
                pass
            if self.done.wait(self.every):
                return

    def take(self) -> None:
        if not self.repo.is_dir():
            return
        dest = self.folder / f"{int(time.monotonic() - self.started):06d}"
        part = self.folder / "part"         # renamed once complete
        remove(part)
        if _copy(self.repo, part, self.last) or self.last is None:
            part.rename(dest)
            self.last = dest
        else:
            remove(part)


def remove(folder: Path) -> None:
    from .clean import _remove_tree
    if folder.is_dir():
        _remove_tree(folder)


def taken(rdir: Path) -> list[Path]:
    """The copies of a run, oldest first."""
    folder = rdir / FOLDER
    return sorted(p for p in folder.iterdir() if p.name.isdigit()) if folder.is_dir() else []


def seconds(copy: Path) -> int:
    """How far into the run a copy was taken."""
    return int(copy.name)


def restore(copy: Path, dest: Path) -> None:
    """Put a copy's files at `dest` (replacing it), to run checks there: they may write."""
    remove(dest)
    shutil.copytree(copy, dest, symlinks=True)
