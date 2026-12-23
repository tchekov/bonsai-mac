"""Small helpers about processes on this machine."""
from __future__ import annotations

import os
import re
import shutil
import signal
import subprocess
import time
from functools import lru_cache
from pathlib import Path

from .machine import is_mac


@lru_cache(maxsize=1)
def booted_at() -> float:
    """When this machine started (seconds since the epoch), 0 if unknown."""
    try:
        if is_mac():        # { sec = 1797900000, usec = 123456 } Tue Dec 22 …
            out = subprocess.run(["sysctl", "-n", "kern.boottime"], capture_output=True, text=True, timeout=5).stdout
            return float(re.search(r"sec = (\d+)", out)[1])
        return float(re.search(r"^btime (\d+)", Path("/proc/stat").read_text(), re.M)[1])
    except (OSError, subprocess.SubprocessError, TypeError, ValueError):
        return 0.0


def pid_alive(pid: int, noted: float = 0) -> bool:
    """Is a process with this pid running (perhaps another user's)? `noted`: when the pid was
    written down. After a restart another program can have it, so an older note is dead."""
    if pid <= 0 or (noted and noted + 60 < booted_at()):    # 60 s: the clock may have been set
        return False
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def _lsof(*args: str) -> list[tuple[int, str]]:
    """(pid, name) of each open file lsof lists; [] without lsof, or when it finds nothing."""
    exe = shutil.which("lsof") or "/usr/sbin/lsof"      # a short PATH may leave out /usr/sbin
    try:
        out = subprocess.run([exe, "-nP", "-a", *args, "-Fpn"], capture_output=True, text=True,
                             errors="replace", timeout=20).stdout
    except (OSError, subprocess.SubprocessError):
        return []
    found, pid = [], 0
    for line in out.splitlines():
        if line[:1] == "p" and line[1:].isdigit():
            pid = int(line[1:])
        elif line[:1] == "n" and pid:
            found.append((pid, line[1:]))
    return found


def listening(*ports: int) -> list[int]:
    """The pids of processes that listen on one of these TCP ports."""
    return sorted({pid for pid, _ in _lsof(f"-iTCP:{','.join(map(str, ports))}", "-sTCP:LISTEN")}) if ports else []


def listeners(ports: tuple[int, ...], folders: list[Path]) -> list[int]:
    """The pids of processes that listen on one of these ports and work in one of the folders
    (their current directory). Another program on such a port isn't listed."""
    pids = listening(*ports)
    if not pids:
        return []
    inside = [Path(os.path.realpath(f)) for f in folders]
    found = {pid for pid, cwd in _lsof("-p", ",".join(map(str, pids)), "-d", "cwd")
             if any(f == Path(cwd) or f in Path(cwd).parents for f in inside)}
    return sorted(found - {os.getpid()})


def stop_listeners(ports: tuple[int, ...], folders: list[Path], wait: float = 3) -> int:
    """Stop what `listeners` finds, with SIGKILL where SIGTERM doesn't do in `wait` seconds.
    Returns how many there were."""
    first = left = listeners(ports, folders)
    for sig in (signal.SIGTERM, signal.SIGKILL):
        for pid in left:
            try:
                os.kill(pid, sig)
            except OSError:
                pass
        end = time.monotonic() + wait
        while left and time.monotonic() < end:
            time.sleep(0.1)
            left = listeners(ports, folders)
        if not left:
            break
    return len(first)


def keep_awake() -> subprocess.Popen | None:
    """Prevent idle sleep while this process runs (macOS), until `allow_sleep`."""
    if not is_mac():
        return None
    try:
        return subprocess.Popen(["caffeinate", "-i", "-m", "-w", str(os.getpid())],
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except OSError:
        return None


def allow_sleep(caffeinate: subprocess.Popen | None) -> None:
    """Undo `keep_awake`. Waited for, or Python warns about a process that's still running."""
    if caffeinate:
        caffeinate.terminate()
        caffeinate.wait()
