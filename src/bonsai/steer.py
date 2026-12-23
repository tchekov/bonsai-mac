"""`bonsai steer`: tell the agent of a running Pi session something, from any terminal.

Pi runs task and eval sessions in RPC mode (harness.py), which takes a
`steer` command while the agent works: Pi delivers the message after the tool
calls of the current step, before the model's next request. `bonsai steer`
puts the message into an inbox for the project; the runner (session.run_session)
takes it from there within a fraction of a second and hands it to Pi. A message
that arrives between sessions goes to the next one.

The inbox lives in bonsai's state folder, not in the project, so the agent
can't steer itself.
"""
from __future__ import annotations

import hashlib
import os
import time
from pathlib import Path

from . import config as cfg

MAX_CHARS = 4000     # a steering message is a nudge, not a new task description


def inbox(project: Path) -> Path:
    real = os.path.realpath(project)
    return cfg.state_dir() / "steer" / hashlib.sha256(real.encode()).hexdigest()[:16]


def send(project: Path, message: str) -> None:
    """Queue `message` for the agent working in `project`."""
    put(inbox(project), message)


def put(folder: Path, message: str) -> None:
    """One file per message, named by its time, which appears in one step: in a file for all of them, a
    message written just as the runner emptied it got lost."""
    folder.mkdir(parents=True, exist_ok=True, mode=0o700)
    name = f"{time.time_ns()}-{os.getpid()}"
    draft = folder / f"{name}.draft"
    fd = os.open(draft, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8", errors="replace") as fh:
        fh.write(message[:MAX_CHARS])
    os.replace(draft, folder / f"{name}.txt")


def take(folder: Path) -> list[str]:
    """The messages waiting in an inbox, oldest first; they are removed."""
    out = []
    for path in sorted(folder.glob("*.txt")):
        try:
            text = path.read_text(encoding="utf-8", errors="replace").strip()
            path.unlink()
        except OSError:
            continue
        if text:
            out.append(text)
    return out


def clear(project: Path) -> None:
    """Drop messages nobody took (the run that was meant to read them is over)."""
    take(inbox(project))
