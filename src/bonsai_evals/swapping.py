"""When macOS was swapping during a run, so that the run's speeds leave that time out.

A mixture-of-experts model keeps the experts that run on the CPU (`cpu_moe`, Qwen 35B) in memory that macOS may
take away. When other programs need it, a browser mostly, the model reads them from the SSD again and again
and writes at about half its speed. That says how the Mac was used, not how fast the model is.

The sign is how much macOS holds in swap, which bonsai logs once a minute (`swap_gb` in logs/memory-NN.jsonl). It
is not the speed itself: leaving out what is slow would make every model look faster. In the recorded runs of Qwen
35B, nearly every step was slow with 2 GB or more, about half of them with 1 to 1.5 GB, and hardly any with less
(docs/findings.md). What macOS only compresses is no sign: Qwen kept its speed while 92 GB were compressed in memory.
Models that are wholly on the GPU run at their normal speed with 1 GB in swap too, so nothing is left out for them.
"""
from __future__ import annotations

import json
from pathlib import Path

SWAPPING_GB = 1.0
MARGIN = 60         # seconds around a reading that it stands for: there is one a minute

Stretches = list[tuple[float, float]]       # (from, to) in Unix time


def _rows(path: Path) -> list[dict]:
    rows = []
    try:
        for line in path.read_text(errors="replace").splitlines():
            try:
                rows.append(json.loads(line))
            except ValueError:
                pass            # cut off by a crash
    except OSError:
        pass
    return [r for r in rows if isinstance(r, dict)]


def stretches(rdir: Path) -> Stretches:
    """When the Mac was swapping during this run; [] for a model that doesn't suffer from it."""
    try:
        if not json.loads((rdir / "run.json").read_text()).get("cpu_moe"):
            return []
    except (OSError, ValueError):
        return []
    found: Stretches = []
    for path in sorted((rdir / "logs").glob("memory-*.jsonl")):
        readings = _rows(path)
        if not any((r.get("swap_gb") or 0) >= SWAPPING_GB for r in readings):
            continue
        # The readings count seconds from their session's start. A single session that was interrupted
        # goes on in the same logs, and counts from 0 again.
        starts = [ev["timestamp"] / 1000 for ev in _rows(path.with_name(path.name.replace("memory-", "iter-")))
                  if ev.get("type") == "session_meta" and ev.get("timestamp")]
        part, before = 0, 0
        for r in readings:
            part += r["s"] < before
            before = r["s"]
            if part >= len(starts) or (r.get("swap_gb") or 0) < SWAPPING_GB:
                continue
            at = starts[part] + r["s"]
            if found and at - MARGIN <= found[-1][1]:
                found[-1] = (found[-1][0], at + MARGIN)
            else:
                found.append((at - MARGIN, at + MARGIN))
    return found


def during(found: Stretches, start: float, end: float) -> bool:
    """Was the Mac swapping at any time from `start` to `end`?"""
    return any(a <= end and start <= b for a, b in found)
