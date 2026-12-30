"""Where a run's time went, and how the model thought, from what a run keeps anyway.

- logs/server.log (local runs): llama-server prints one timing block per request:
  prompt tokens and seconds (prefill), generated tokens and seconds (decode), and
  the slot's size when the request ends (the context the decode ran at).
- logs/iter-NN.jsonl: the harness's events. A step's reasoning text, its tool calls
  with their start and end times, how the step finished (`length`: the output limit
  cut it off) and its context.

Decode speed falls as the context fills (and much faster with a quantized KV
cache), so the run's average speed says little; `decode_by_context` keeps the
speed per context band. A step whose reasoning carries the server's budget message
was cut off by `--reasoning-budget` and told to answer.

Speeds leave out what ran while the Mac was swapping (swapping.py) or slept. The times count the swapping, but
not the sleep: a run's own clock stops meanwhile, llama-server's doesn't.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path

from bonsai import server
from bonsai.bench import SLEEP_GAP_SECONDS
from . import swapping

_PROMPT = re.compile(r"task (\d+) \|\s+prompt eval time =\s+([\d.]+) ms /\s+(\d+) tokens")
_EVAL = re.compile(r"task (\d+) \|\s+eval time =\s+([\d.]+) ms /\s+(\d+) tokens")
# Splash has one line a request: "10:31:07 Done · request 4 · input 9,120 · cached 8,120 · output 401 ·
# tools 7·a1b2 · TTFT 2.5s · 20.0 tok/s · 3.1 tok/cycle". The first token's time is in TTFT, not in tok/s.
_SPLASH = re.compile(r"^\d\d:\d\d:\d\d (?:Done|Cancelled) · .*?input ([\d,]+) · cached ([\d,]+) · .*?output ([\d,]+) · "
                     r".*?TTFT ([\d.]+)s · ([\d.]+) tok/s")
_RELEASE = re.compile(r"task (\d+) \| stop processing: n_tokens = (\d+)")

# Context bands for decode speed and per-step signals (tokens; the last band is open).
BANDS = (0, 16_000, 24_000, 32_000, 40_000, 48_000, 64_000, 96_000, 128_000)


@dataclass
class Request:
    prompt_tokens: int = 0
    prompt_s: float = 0.0
    gen_tokens: int = 0
    gen_s: float = 0.0
    context: int = 0       # the slot's tokens when the request ended
    swapping: bool = False # was the Mac swapping meanwhile?
    slept: float = 0.0     # seconds the Mac slept while the model wrote; gen_s doesn't count them

    @property
    def disturbed(self) -> bool:
        return self.swapping or self.slept > 0


def server_requests(path: Path) -> list[Request]:
    """The finished requests in a llama-server's or Splash's log, in order (empty if there is no log)."""
    found: list[Request] = []
    current: dict[str, Request] = {}

    def request(task: str) -> Request:
        # A server that was restarted counts its tasks from 0 again: an ended one is another request's
        if task not in current or current[task].context:
            current[task] = Request()
            found.append(current[task])
        return current[task]
    try:
        lines = path.read_text(errors="replace").splitlines()
    except OSError:
        return []
    for line in lines:
        m = _SPLASH.search(line)
        if m and float(m[5]):
            given, cached, out = (int(m[n].replace(",", "")) for n in (1, 2, 3))
            found.append(Request(given - cached, float(m[4]), out, (out - 1) / float(m[5]), given + out))
            continue
        m = _PROMPT.search(line)
        if m:
            r = request(m[1])
            r.prompt_s, r.prompt_tokens = float(m[2]) / 1000, int(m[3])
            continue
        m = _EVAL.search(line)
        if m:
            r = request(m[1])
            r.gen_s, r.gen_tokens = float(m[2]) / 1000, int(m[3])
            continue
        m = _RELEASE.search(line)
        if m and m[1] in current:
            current[m[1]].context = int(m[2])
    return [r for r in found if r.gen_s > 0 and r.context]


def band(tokens: int) -> int:
    """The lower edge of the context band `tokens` falls in."""
    lo = 0
    for edge in BANDS:
        if tokens >= edge:
            lo = edge
    return lo


def band_label(lo: int) -> str:
    i = BANDS.index(lo)
    hi = BANDS[i + 1] if i + 1 < len(BANDS) else None
    return f"{lo // 1000}–{hi // 1000}K" if hi else f"≥{lo // 1000}K"


def steps(rdir: Path) -> list[dict]:
    """One record per model step over all sessions: context, reasoning characters, whether the
    reasoning budget cut it off, how it finished, its tool calls (count, errors, seconds), its speed
    and when it began (`at`, Unix time; Pi stamps a message with its start;
    old Kilo logs have the end here)."""
    out = []
    for p in sorted((rdir / "logs").glob("iter-*.jsonl")):
        cur = None
        try:
            lines = p.read_text(errors="replace").splitlines()
        except OSError:
            continue
        for line in lines:
            try:
                ev = json.loads(line)
            except ValueError:
                continue
            if not isinstance(ev, dict):
                continue
            kind, part = ev.get("type"), ev.get("part") or {}
            if kind not in ("step_start", "reasoning", "text", "tool_use", "step_finish"):
                continue
            if cur is not None and cur.get("reopened") and kind != "tool_use":
                out.append(cur)         # a reopened step ends at the next non-tool event
                cur = None
            if kind == "tool_use" and cur is None and out and out[-1]["session"] == p.stem:
                cur = out.pop()         # Pi reports a step's tool calls after its step_finish
                cur["reopened"] = True
            elif kind == "step_start" or cur is None:
                # old Kilo logs open each step with step_start; Pi's translated events have none
                cur = {"session": p.stem, "reasoning": 0, "text": 0, "budget": False, "tools": 0,
                       "tool_errors": 0, "tool_s": 0.0}
                if kind == "step_start":
                    continue
            if kind == "reasoning":
                text = str(part.get("text") or "")
                cur["reasoning"] += len(text)
                cur["budget"] = cur["budget"] or server.REASONING_BUDGET_MESSAGE in text
            elif kind == "text":
                cur["text"] += len(str(part.get("text") or ""))
            elif kind == "tool_use":
                state = part.get("state") or {}
                cur["tools"] += 1
                cur["tool_errors"] += state.get("status") == "error"
                t = state.get("time") or {}
                if isinstance(t.get("start"), (int, float)) and isinstance(t.get("end"), (int, float)):
                    cur["tool_s"] += max(0.0, (t["end"] - t["start"]) / 1000)
            elif kind == "step_finish":
                tok = part.get("tokens") or {}
                cache = tok.get("cache") or {}
                cur["context"] = int((tok.get("input") or 0) + (cache.get("read") or 0))
                cur["output"] = int(tok.get("output") or 0)
                cur["finish"] = part.get("reason") or ""
                cur["input"], cur["written"] = int(tok.get("input") or 0), cur["output"] + int(tok.get("reasoning") or 0)
                cur["speed"] = float((part.get("metrics") or {}).get("generation") or 0)
                cur["at"] = (ev.get("timestamp") or 0) / 1000
                out.append(cur)
                cur = None
        if cur is not None and cur.get("reopened"):
            out.append(cur)
            cur = None
        elif cur is not None:
            cur = None          # a step the session ended in the middle of
    return out


def measured(rdir: Path) -> tuple[list[dict], list[Request]]:
    """The run's steps and requests, each with whether the Mac was swapping or slept meanwhile (`disturbed`).

    The server's log has no time of day, so each request gets its step's, found by the tokens read and written.
    One without a step (cut off, say) goes with the request before it. The Mac slept if the server took much
    longer to write than Pi, whose clock stops then."""
    st, reqs = steps(rdir), server_requests(rdir / "logs" / "server.log")
    swapped = swapping.stretches(rdir)
    known = set()
    after, session, asleep = 0, "", 0.0
    for s in st:
        if s["session"] != session:
            session, asleep = s["session"], 0.0
        wrote = s["written"] / s["speed"] if s["speed"] else 0.0
        found = next((i for i, r in enumerate(reqs[after:after + 12], after)
                      if r.prompt_tokens == s["input"] and abs(r.gen_tokens - s["written"]) <= 1), None)
        r = Request(gen_s=wrote) if found is None else reqs[found]
        start = s["at"] - asleep        # the memory readings' clock stops during sleep too
        if wrote and r.gen_s - wrote > SLEEP_GAP_SECONDS:
            r.slept, r.gen_s = r.gen_s - wrote, wrote
            asleep += r.slept
        r.swapping = swapping.during(swapped, start, start + r.prompt_s + r.gen_s)
        s["disturbed"] = r.disturbed
        if found is not None:
            known.add(found)
            after = found + 1
    for i, r in enumerate(reqs):
        if i and i not in known:
            r.swapping = reqs[i - 1].swapping
    return st, reqs


def undisturbed(rdir: Path, records: list[dict]) -> list[dict]:
    """The sessions' records with their average speed from the steps in which the Mac neither was swapping
    nor slept (None if there were none)."""
    st, _ = measured(rdir)
    if not any(s["disturbed"] for s in st):
        return records
    speeds: dict[str, list[float]] = {}
    for s in st:
        if s["speed"] and not s["disturbed"]:
            speeds.setdefault(s["session"], []).append(s["speed"])
    out = []
    for r in records:
        mine = speeds.get(f"iter-{r.get('n', 1):02d}")
        out.append({**r, "avg_tok_per_s": round(sum(mine) / len(mine), 2) if mine else None})
    return out


def _lost(reqs: list[Request]) -> float:
    """About how much longer the requests took because the Mac was swapping: against the run's own speeds
    in the rest of the time, in reading and writing. 0 if there was no other time."""
    calm = [r for r in reqs if not r.disturbed]
    read, wrote = sum(r.prompt_s for r in calm), sum(r.gen_s for r in calm)
    if not read or not wrote:
        return 0.0
    read, wrote = read / sum(r.prompt_tokens for r in calm), wrote / sum(r.gen_tokens for r in calm)
    return max(0.0, sum(r.prompt_s - r.prompt_tokens * read + r.gen_s - r.gen_tokens * wrote
                        for r in reqs if r.swapping))


def run_stats(rdir: Path) -> dict:
    """Time and thinking statistics of a run; {} without session logs. Times in seconds."""
    st, reqs = measured(rdir)
    if not st and not reqs:
        return {}
    out: dict = {}
    if st:
        reasoning = sum(s["reasoning"] for s in st)
        text = sum(s["text"] for s in st)
        out.update({
            "steps": len(st),
            "budget_hits": sum(1 for s in st if s["budget"]),
            "length_stops": sum(1 for s in st if s["finish"] == "length"),
            "reasoning_share": round(reasoning / (reasoning + text), 3) if reasoning + text else None,
            "reasoning_chars": reasoning,
            "tool_seconds": round(sum(s["tool_s"] for s in st)),
        })
    if reqs:
        by: dict[int, list] = {}
        for r in reqs:
            if r.disturbed:
                continue
            b = by.setdefault(band(r.context), [0, 0.0, 0])
            b[0] += r.gen_tokens
            b[1] += r.gen_s
            b[2] += 1
        out.update({
            "requests": len(reqs),
            "prefill_seconds": round(sum(r.prompt_s for r in reqs)),
            "prefill_tokens": sum(r.prompt_tokens for r in reqs),
            "decode_seconds": round(sum(r.gen_s for r in reqs)),
            "decode_tokens": sum(r.gen_tokens for r in reqs),
            # [band start, tokens, seconds, requests], without the disturbed ones
            "decode_by_context": [[lo, v[0], round(v[1], 1), v[2]] for lo, v in sorted(by.items())],
        })
        if any(r.slept for r in reqs):
            out["slept_seconds"] = round(sum(r.slept for r in reqs))
        if any(r.swapping for r in reqs):
            out.update({
                "swapping_seconds": round(sum(r.prompt_s + r.gen_s for r in reqs if r.swapping)),
                "swapping_lost_seconds": round(_lost(reqs)),
            })
    return out


def write_speed(stats: dict) -> float | None:
    """Tokens a second while writing, over the whole run; None if nothing was measured."""
    bands = stats.get("decode_by_context") or []
    secs = sum(b[2] for b in bands)
    return sum(b[1] for b in bands) / secs if secs else None


def disturbed_text(stats: dict) -> str:
    """'3.7 h in which the Mac was swapping, which cost about 1.8 h', 'a step in which the Mac slept for
    20 min', or both; "" if neither happened."""
    found = []
    if stats.get("swapping_seconds"):
        lost = stats["swapping_lost_seconds"]
        found.append(f"{hours(stats['swapping_seconds'])} in which the Mac was swapping"
                     + (f", which cost about {hours(lost)}" if lost >= 60 else ""))
    if stats.get("slept_seconds"):
        found.append(f"a step in which the Mac slept for {hours(stats['slept_seconds'])}")
    return ", and ".join(found)


def step_bands(rdir: Path) -> list[dict]:
    """Per context band: steps, mean reasoning characters, budget hits and output-limit stops."""
    by: dict[int, list[dict]] = {}
    for s in steps(rdir):
        by.setdefault(band(s["context"]), []).append(s)
    return [{"band": lo, "steps": len(ss),
             "reasoning": round(sum(s["reasoning"] for s in ss) / len(ss)),
             "budget_hits": sum(1 for s in ss if s["budget"]),
             "length_stops": sum(1 for s in ss if s["finish"] == "length")}
            for lo, ss in sorted(by.items())]


def hours(seconds: float) -> str:
    return f"{seconds / 3600:.1f} h" if seconds >= 3600 else f"{seconds / 60:.0f} min"


def time_rows(stats: dict) -> list[tuple[str, str]]:
    """Where the time went and how the model thought, as (what, numbers) for a run's report."""
    rows = []
    if stats.get("decode_seconds"):
        dec, pre = stats["decode_seconds"], stats.get("prefill_seconds") or 0
        rows.append(("time", f"{hours(dec)} writing, {hours(pre)} reading prompts"
                     + (f", {hours(stats['tool_seconds'])} running tools" if stats.get("tool_seconds") is not None else "")))
        bands = [f"{tok / s:.1f} at {band_label(lo)}" for lo, tok, s, _ in stats.get("decode_by_context") or []
                 if s >= 30]
        speed, left_out = write_speed(stats), disturbed_text(stats)
        rows.append(("speed", "; ".join(filter(None, [
            f"{speed:.1f} tokens/s while writing" if speed else "not known",
            f"by context: {', '.join(bands)}" if len(bands) > 1 else "",
            left_out and f"without {left_out}"]))))
    if stats.get("steps"):
        share = stats.get("reasoning_share")
        rows.append(("thinking", (f"{share:.0%} of the text outside tool calls; " if share is not None else "")
                     + f"the reasoning budget cut off {stats.get('budget_hits', 0)} of {stats['steps']} steps, "
                       f"the output limit {stats.get('length_stops', 0)}"))
    return rows
