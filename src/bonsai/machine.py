"""The Mac bonsai runs on: chip, macOS, memory, load and power, from the system's own tools."""
from __future__ import annotations

import os
import platform
import plistlib
import re
import subprocess
import sys
import time
from dataclasses import dataclass


def is_mac() -> bool:
    return sys.platform == "darwin"


def machine_tag(chip: str | None = None, mem: float | None = None) -> str:
    """'m1pro-16g': chip and memory, short enough for run names, so runs from different
    Macs can sit side by side in one evals/ folder. Without arguments: this machine."""
    if chip is None:
        chip, mem = machine_summary()
    name = re.sub(r"[^a-z0-9]", "", re.sub(r"(?i)^apple\s+", "", chip or "").lower())[:12] or "unknown"
    return f"{name}-{round(mem)}g" if mem else name


def machine_tag_of(machine: str) -> str:
    """The tag for a run.json `machine` value like 'Apple M1 Pro · 16 GB' (older runs)."""
    m = re.match(r"(.*?)\s*·\s*([\d.]+)\s*GB", machine or "")
    return machine_tag(m.group(1), float(m.group(2))) if m else machine_tag(machine or "unknown", None)


def macos_version() -> str:
    return platform.mac_ver()[0] if is_mac() else ""


def machine_summary() -> tuple[str, float | None]:
    """('Apple M1 Pro', 16.0) on a Mac; best effort elsewhere."""
    chip, mem = platform.machine(), None
    if is_mac():
        try:
            chip = subprocess.run(["sysctl", "-n", "machdep.cpu.brand_string"], capture_output=True,
                                  text=True, timeout=3).stdout.strip() or chip
            mem = int(subprocess.run(["sysctl", "-n", "hw.memsize"], capture_output=True, text=True,
                                     timeout=3).stdout.strip()) / 2**30
        except (OSError, ValueError, subprocess.SubprocessError):
            pass
    else:
        try:
            with open("/proc/meminfo") as fh:
                mem = int(fh.readline().split()[1]) / 2**20
        except (OSError, ValueError, IndexError):
            pass
    return chip, mem


# --------------------------------------------------------------------------
# Memory (macOS)

@dataclass
class Memory:
    wired: int = 0
    free: int = 0          # free + inactive + speculative + purgeable: what apps can still get
    compressed: int = 0    # RAM the compressor occupies
    swap_used: int = 0
    total: int = 0
    pressure: str = ""     # "normal" | "warn" | "critical" | ""
    stored: int = 0        # memory held compressed, in RAM or in swap, before compression
    pageins: int = 0       # bytes read back from disk into memory since boot (vm_stat's Pageins): grows
                           # when evicted file pages, such as model weights not wired (cpu_moe), are needed

    @property
    def level(self) -> str:
        """"" | "low" | "critical": when to tell the user."""
        room = (self.total - self.wired) / 2**30 if self.total else float("inf")
        if room <= CRITICAL_ROOM_GB or self.pressure == "critical":
            return "critical"
        return "low" if room <= LOW_ROOM_GB else ""


# Memory that isn't wired, in GB, from which down bonsai warns. Everything else can be compressed or
# swapped out; wired memory can't. On 16 GB the model still ran at its normal speed with 14.35 GB wired,
# and about 30% slower at 15.06 (docs/measurements.md). Critical comes before rules.MemoryGuard ends a
# session at 15 GB, while there is still something to do. macOS's own "warn" comes much earlier, when
# compressed memory takes up more than half of what isn't wired: 623 of 917 recorded sessions had it, at
# a similar speed to the others.
LOW_ROOM_GB = 2.0
CRITICAL_ROOM_GB = 1.5


_libsystem = None


def _system():
    """macOS's own library, for what none of its programs says quickly."""
    global _libsystem
    if _libsystem is None:
        import ctypes
        lib = ctypes.CDLL("/usr/lib/libSystem.B.dylib", use_errno=True)
        lib.mach_host_self.restype = ctypes.c_uint
        lib.this_host = ctypes.c_uint(lib.mach_host_self())     # asked once: macOS counts every call
        _libsystem = lib
    return _libsystem


def process_footprint(pid: int) -> int:
    """A process's physical footprint in bytes, as Activity Monitor's Memory column and
    `top`'s MEM show it: its own resident and compressed (or swapped) pages. RSS leaves the
    compressed ones out, so a process whose memory went to swap looks small there.
    0 if unknown (not macOS, another user's process, gone)."""
    if not is_mac() or pid <= 0:
        return 0
    import ctypes
    try:
        buf = ctypes.create_string_buffer(512)   # struct rusage_info_v0 and later
        if _system().proc_pid_rusage(ctypes.c_int(pid), ctypes.c_int(0), buf) != 0:
            return 0
    except (OSError, AttributeError):
        return 0
    # ri_uuid[16], then uint64: user_time, system_time, pkg_idle_wkups, interrupt_wkups,
    # pageins, wired_size, resident_size, phys_footprint
    return int.from_bytes(buf.raw[72:80], "little")


def memory() -> Memory | None:
    if not is_mac():
        return None
    try:
        out = subprocess.run(["vm_stat"], capture_output=True, text=True, timeout=3).stdout
        swap = subprocess.run(["sysctl", "-n", "vm.swapusage"], capture_output=True, text=True,
                              timeout=3).stdout
        total = int(subprocess.run(["sysctl", "-n", "hw.memsize"], capture_output=True, text=True,
                                   timeout=3).stdout.strip() or 0)
        level = subprocess.run(["sysctl", "-n", "kern.memorystatus_vm_pressure_level"],
                               capture_output=True, text=True, timeout=3).stdout.strip()
    except (OSError, subprocess.SubprocessError, ValueError):
        return None
    return parse_memory(out, swap, total, level)


def parse_memory(vm_stat: str, swapusage: str, total: int = 0, level: str = "") -> Memory:
    page = 16384
    m = re.search(r"page size of (\d+) bytes", vm_stat)
    if m:
        page = int(m.group(1))
    pages = {}
    for line in vm_stat.splitlines():
        mm = re.match(r"([^:]+):\s+([\d.]+)", line)
        if mm:
            pages[mm.group(1).strip()] = int(float(mm.group(2)))
    sw = re.search(r"used = ([\d.,]+)([MG])", swapusage)
    swap_used = 0
    if sw:
        swap_used = int(float(sw.group(1).replace(",", ".")) * (2**30 if sw.group(2) == "G" else 2**20))
    free_pages = sum(pages.get(k, 0) for k in
                     ("Pages free", "Pages inactive", "Pages speculative", "Pages purgeable"))
    return Memory(
        wired=pages.get("Pages wired down", 0) * page,
        free=free_pages * page,
        compressed=pages.get("Pages occupied by compressor", 0) * page,
        stored=pages.get("Pages stored in compressor", 0) * page,
        pageins=pages.get("Pageins", 0) * page,
        swap_used=swap_used,
        total=total,
        pressure={"1": "normal", "2": "warn", "4": "critical"}.get(level, ""),
    )


@dataclass
class Power:
    """What the whole Mac draws, as its power manager reports it (no sudo needed). The
    manager reads the draw about once a second, and publishes once a minute: its latest
    reading (`watts`, one moment, often well off the minute's average) and a running sum
    of all readings (`accumulated`, mW) with their number (`count`). The sums' differences
    between two minutes give that minute's average: within 2 % of macmon's on an M1 Pro."""
    watts: float = 0.0
    source: str = ""       # "adapter" or "battery"
    accumulated: int = 0
    count: int = 0


def power() -> Power | None:
    """The Mac's power draw now, from the AppleSmartBattery entry in the I/O Registry
    (`ioreg`, about 20 ms). None where there is none: not macOS, or a Mac without a battery."""
    if not is_mac():
        return None
    try:
        out = subprocess.run(["ioreg", "-a", "-r", "-c", "AppleSmartBattery"], capture_output=True,
                             timeout=3).stdout
    except (OSError, subprocess.SubprocessError):
        return None
    return parse_power(out)


def _entries(plist: bytes) -> list[dict]:
    """What `ioreg -a` printed, without what isn't an entry; [] if it can't be read."""
    try:
        found = plistlib.loads(plist) if plist.strip() else []
    except Exception:   # plistlib raises several kinds (InvalidFileException, ExpatError, ValueError)
        return []
    return [e for e in (found if isinstance(found, list) else [found]) if isinstance(e, dict)]


def parse_power(plist: bytes) -> Power | None:
    """`ioreg -a` output -> Power. Its PowerTelemetryData holds SystemLoad, the whole system's
    draw in mW whether it runs on the adapter (then equal to SystemPowerIn) or the battery."""
    for entry in _entries(plist):
        tele = entry.get("PowerTelemetryData")
        if not isinstance(tele, dict):
            continue
        key = "SystemLoad" if tele.get("SystemLoad") else "SystemPowerIn"
        mw = tele.get(key)
        if isinstance(mw, int) and mw > 0:
            acc, n = tele.get("Accumulated" + key), tele.get(key + "AccumulatorCount")
            return Power(watts=mw / 1000, source="adapter" if entry.get("ExternalConnected") else "battery",
                         accumulated=acc if isinstance(acc, int) else 0, count=n if isinstance(n, int) else 0)
    return None


def gpu_load() -> int | None:
    """How busy the GPU is now, in percent, from its entry in the I/O Registry (no sudo
    needed). None if unknown."""
    if not is_mac():
        return None
    try:
        out = subprocess.run(["ioreg", "-a", "-r", "-d", "1", "-c", "IOAccelerator"], capture_output=True,
                             timeout=3).stdout
    except (OSError, subprocess.SubprocessError):
        return None
    return parse_gpu_load(out)


def parse_gpu_load(plist: bytes) -> int | None:
    """`ioreg -a` output -> percent: of the busiest one if there are several."""
    stats = [entry.get("PerformanceStatistics") for entry in _entries(plist)]
    found = [s.get("Device Utilization %") for s in stats if isinstance(s, dict)]
    return max((min(n, 100) for n in found if isinstance(n, int)), default=None)


def cpu_ticks() -> tuple[int, int, int, int] | None:
    """The time all cores together have spent since boot on programs, on the system, idle and on programs
    with a low priority (user, system, idle, nice). None if unknown."""
    if not is_mac():
        return None
    import ctypes
    try:
        lib = _system()
        ticks, count = (ctypes.c_uint * 4)(), ctypes.c_uint(4)
        # 3: HOST_CPU_LOAD_INFO, a struct of these four counters
        if lib.host_statistics(lib.this_host, ctypes.c_int(3), ticks, ctypes.byref(count)) != 0:
            return None
    except (OSError, AttributeError):
        return None
    return tuple(ticks)


class CpuMeter:
    """How busy all cores together were since the last look."""
    SHORTEST = 0.3      # seconds: over less, a single program that starts decides the number

    def __init__(self) -> None:
        self._ticks, self._at = cpu_ticks(), time.monotonic()

    def percent(self) -> int | None:
        if self._ticks is None:
            return None
        time.sleep(max(0.0, self._at + self.SHORTEST - time.monotonic()))
        before, now = self._ticks, cpu_ticks()
        if now is None:
            return None
        self._ticks, self._at = now, time.monotonic()
        spent = [(b - a) % 2**32 for a, b in zip(before, now)]      # the counters start again at 2^32
        return round(100 * (1 - spent[2] / sum(spent))) if sum(spent) else None


def memory_hogs(count: int = 4) -> list[tuple[str, float]]:
    """The processes using the most memory (GB), largest first, by program name. On macOS
    by footprint, which counts compressed and swapped pages (a video decoder or browser
    whose memory went to the compressor looks small by RSS); otherwise by RSS."""
    try:
        out = subprocess.run(["ps", "-axwwo", "pid=,rss=,comm="], capture_output=True, text=True,
                             timeout=10).stdout
    except (OSError, subprocess.SubprocessError):
        return []
    totals: dict = {}
    for line in out.splitlines():
        parts = line.strip().split(None, 2)
        if len(parts) == 3 and parts[0].isdigit() and parts[1].isdigit():
            name = os.path.basename(parts[2].strip())
            size = process_footprint(int(parts[0])) or int(parts[1]) * 1024
            totals[name] = totals.get(name, 0) + size / 2**30
    return [(n, gb) for n, gb in sorted(totals.items(), key=lambda x: -x[1])[:count] if gb >= 0.1]


# macOS's moving ("Aerial") wallpaper and screen saver decode video on the GPU. Before two task
# runs on a 16 GB Mac they held 3.7-3.9 GB (VTDecoderXPCService) and ~0.9 GB
# (WallpaperAerialsExtension), and with the model loaded wired memory reached 14.4-15.1 GB.
VIDEO_PROGRAMS = ("VTDecoderXPCService", "WallpaperAerialsExtension")


def video_memory() -> float:
    """GB that the video decoder and the moving wallpaper hold now (0 if none, or not macOS)."""
    if not is_mac():
        return 0.0
    return sum(gb for name, gb in memory_hogs(40) if name in VIDEO_PROGRAMS)
