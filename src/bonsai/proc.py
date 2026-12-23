"""Small helpers about processes on this machine."""
from __future__ import annotations

import os
import re
import subprocess
from functools import lru_cache
from pathlib import Path

from . import config as cfg


@lru_cache(maxsize=1)
def booted_at() -> float:
    """When this machine started (seconds since the epoch), 0 if unknown."""
    try:
        if cfg.is_mac():        # { sec = 1797900000, usec = 123456 } Tue Dec 22 …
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


def keep_awake() -> subprocess.Popen | None:
    """Prevent idle sleep while this process runs (macOS). Terminate the result when done."""
    if not cfg.is_mac():
        return None
    try:
        return subprocess.Popen(["caffeinate", "-i", "-m", "-w", str(os.getpid())],
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except OSError:
        return None
