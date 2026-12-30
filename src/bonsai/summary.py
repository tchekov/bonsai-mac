"""Numbers after a session and at the end of a run: the lines under each session,
and the table and trend lines over all sessions of a run (also used in eval reports)."""
from __future__ import annotations

import json
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path

from . import events, ui
from .plan import PlanError, read_text_safe


def read_records(logs: Path) -> list[dict]:
    """The sessions' records in a logs folder (iterations.jsonl), oldest first. The agent can write
    there, so a line that isn't a record is passed over."""
    records = []
    try:
        for line in read_text_safe(logs / "iterations.jsonl", logs).splitlines():
            try:
                rec = json.loads(line)
            except ValueError:
                continue
            if isinstance(rec, dict):
                records.append(rec)
    except (OSError, PlanError):
        pass
    return records


def power_text(peak_w: float | None, avg_w: float | None, wh: float | None) -> str:
    """'peak 38 W · average 31 W · 0.52 Wh', or '' with nothing measured."""
    if not peak_w:
        return ""
    bits = [f"peak {peak_w:.0f} W"]
    if avg_w:
        bits.append(f"average {avg_w:.0f} W")
    if wh:
        bits.append(f"{wh:.2f} Wh" if wh < 10 else f"{wh:.0f} Wh")
    return " · ".join(bits)


def power_totals(records: list[dict]) -> tuple[float | None, float | None, float | None]:
    """Peak W, average W and Wh over sessions' records (None in older runs and off macOS)."""
    measured = [r for r in records if r.get("energy_wh") and r.get("avg_power_w")]
    peak = max((r.get("peak_power_w") or 0 for r in records), default=0)
    if not peak:
        return None, None, None
    wh = sum(r["energy_wh"] for r in measured)
    hours = sum(r["energy_wh"] / r["avg_power_w"] for r in measured)
    return peak, (round(wh / hours, 1) if hours else None), (round(wh, 3) if measured else None)


def cost_text(dollars: float) -> str:
    return f"${dollars:.2f}" if dollars >= 0.1 else f"${dollars:.4f}"


def session_details(stats: events.Stats, window: int) -> list[tuple[str, str]]:
    """The lines under a finished session's outcome: work, tokens, speed, memory."""
    return _numbers([stats.as_dict()], window)


def session_line(stats: events.Stats, window: int) -> str:
    """What matters of a finished session on one line: how full it got, what it wrote, how fast,
    and whatever went wrong. --verbose shows session_details instead."""
    r = stats.as_dict()
    bits = []
    if r["peak_context"]:
        bits.append(ui.tokens(r["peak_context"]) + (f" of {ui.ctx(window)}" if window else "") + " context")
    if r["output_tokens"]:
        bits.append(f"{ui.tokens(r['output_tokens'])} written")
    if r["avg_tok_per_s"]:
        bits.append(f"{r['avg_tok_per_s']:.1f} t/s")
    bits.append(f"{r['tools']} tool call" + ("" if r["tools"] == 1 else "s")
                + (f", {r['tool_errors']} failed" if r["tool_errors"] else ""))
    if r["cost"]:
        bits.append(cost_text(r["cost"]))
    if r["peak_wired_gb"]:
        bits.append(f"{r['peak_wired_gb']:.1f} GB wired")
    bits += _memory_warnings([r])
    return ui.muted(f" {ui.DOT} ").join(b if "\x1b" in b else ui.muted(b) for b in bits)


def level_text(level: str) -> str:
    """'memory low' in yellow or 'memory critical' in red (machine.Memory.level)."""
    return (ui.error_text if level == "critical" else ui.warn_text)(f"memory {level}")


def _memory_warnings(records: list[dict]) -> list[str]:
    """'swap +0.4 GB' and 'memory low', if it came to that."""
    out = []
    swap = max((r.get("swap_growth_gb") or 0 for r in records), default=0)
    if swap >= 0.1:
        out.append(ui.warn_text(f"swap +{swap:.1f} GB"))
    levels = {r.get("memory_level") for r in records}
    for level in ("critical", "low"):
        if level in levels:
            return out + [level_text(level)]
    return out


def session_summary(seconds: float, compactions: int = 0, context_full: bool = False,
                    ended: datetime | None = None) -> str:
    """What goes on the outcome line itself: how long and when (if `ended` is given), and anything unusual."""
    bits = [ui.duration(seconds)]
    if ended is not None:
        bits.append(ui.muted(ui.clock_span(ended - timedelta(seconds=seconds), ended)))
    if compactions:
        bits.append(ui.warn_text(f"compacted ×{compactions}"))
    if context_full:
        bits.append(ui.warn_text("context full"))
    return ui.muted(f" {ui.DOT} ").join(bits)


def _span(values: list[float], fmt) -> str:
    """'5.4–6.1' for a range, a single value when they are all alike."""
    lo, hi = fmt(min(values)), fmt(max(values))
    return lo if lo == hi else f"{lo}–{hi}"


def run_summary(records: list[dict], window: int, seconds: float | None = None) -> list[tuple[str, str]]:
    """The lines under a finished run, like a session's (session_details) but over all its sessions:
    sessions and results, work, tokens, speed and memory."""
    if not records:
        return []
    n = len(records)
    took = seconds if seconds is not None else sum(float(r.get("seconds") or 0) for r in records)
    results = Counter(session_result(r) for r in records)
    early = early_endings(records)
    counts = [f"{results[k]} {k}" for k in ("done", "split", "blocked") if k in results]
    if early:
        counts.append(f"{sum(k for k, _ in early)} ended early")
    rows = [("this run", ui.muted(f"{n} session{'s' if n != 1 else ''} in {ui.duration(took)} · {', '.join(counts)}"))]
    if early:
        (first, why), *others = early
        rows.append(("ended early", ui.muted(", ".join(
            [f"{first} session{'s' if first != 1 else ''} {why}", *(f"{k} {w}" for k, w in others)]))))
    return rows + _numbers(records, window)


def early_endings(records: list[dict]) -> list[tuple[int, str]]:
    """Why sessions ended before their task was done, and how many each time:
    [(2, 'filled their context'), (1, 'hung on `node test.js`')]."""
    ends = [(session_result(r), r) for r in records]
    nudged = [bool(r.get("nudged")) for res, r in ends if res == "continues"]
    commands = dict.fromkeys(ui.safe(str(r["hung_tool"])).removeprefix("bash ") for res, r in ends if res == "hung")
    count = Counter(res for res, _ in ends)

    def their(n: int) -> str:
        return "its" if n == 1 else "their"
    rows = [(count["context full"], f"filled {their(count['context full'])} context"),
            (sum(nudged), f"wrapped up with {their(sum(nudged))} context nearly full"),
            (count["hung"], f"hung on {' and '.join(commands)}"),
            (count["memory full"], "ended because the Mac ran out of memory"),
            (len(nudged) - sum(nudged), f"stopped before {their(len(nudged) - sum(nudged))} task was done"),
            (count["failed"], "failed"),
            (count["interrupted"], f"{'was' if count['interrupted'] == 1 else 'were'} interrupted"),
            (count["time limit"], "reached the time limit")]
    return [(n, why) for n, why in rows if n]


def _numbers(records: list[dict], window: int) -> list[tuple[str, str]]:
    """Work, tokens, cost, speed, memory and power over one session's record or several."""
    steps = sum(r.get("steps") or 0 for r in records)
    tools = sum(r.get("tools") or 0 for r in records)
    errors = sum(r.get("tool_errors") or 0 for r in records)
    work = [f"{steps} step" + ("" if steps == 1 else "s"),
            f"{tools} tool call" + ("" if tools == 1 else "s") + (f", {errors} failed" if errors else "")]
    starts = [r["first_step_s"] for r in records if r.get("first_step_s")]
    if starts:
        work.append(f"start-up {_span(starts, ui.duration)}")
    rows = [("work", " · ".join(work))]

    tok = []
    peak = max((r.get("peak_context") or 0 for r in records), default=0)
    if peak:
        tok.append(f"context peak {ui.tokens(peak)}"
                   + (f" of {ui.ctx(window)} ({peak * 100 // window}%)" if window else ""))
    cached = sum(r.get("cache_read_tokens") or 0 for r in records)
    tin = sum(r.get("input_tokens") or 0 for r in records) + cached
    tout = sum(r.get("output_tokens") or 0 for r in records)
    if tin or tout:
        tok.append(f"{ui.tokens(tin)} in" + (f" ({ui.tokens(cached)} from cache)" if cached else ""))
        tok.append(f"{ui.tokens(tout)} out")
    compactions = sum(r.get("compactions") or 0 for r in records)
    if compactions:
        tok.append(ui.warn_text(f"compacted ×{compactions}"))
    if tok:
        rows.append(("tokens", " · ".join(tok)))

    cost = sum(r.get("cost") or 0 for r in records)
    if cost:
        rows.append(("cost", cost_text(cost)))

    speeds = [r["avg_tok_per_s"] for r in records if r.get("avg_tok_per_s")]
    if speeds:
        speed = f"{sum(speeds) / len(speeds):.1f} t/s average"
        if len(speeds) > 1:
            speed += f" · {_span(speeds, lambda v: f'{v:.1f}')} per session"
        elif records[-1].get("tok_per_s"):
            speed += f" · {records[-1]['tok_per_s']:.1f} at the end"
        rows.append(("speed", speed))

    wired = [r["peak_wired_gb"] for r in records if r.get("peak_wired_gb")]
    if wired:
        mem = [f"wired peak {max(wired):.1f} GB"]
        avail = [r["min_available_gb"] for r in records if r.get("min_available_gb") is not None]
        if avail:
            mem.append(f"free ≥ {min(avail):.1f} GB")
        srv = max((r.get("peak_server_footprint_gb") or 0 for r in records), default=0)
        if srv:
            mem.append(f"model server {srv:.1f} GB")
        rows.append(("memory", " · ".join(mem + _memory_warnings(records))))
    power = power_text(*power_totals(records))
    if power:
        rows.append(("power", power))
    return [(k, ui.muted(v) if "\x1b" not in v else v) for k, v in rows]


REPORT_MAX_ROWS = 30   # longer runs show the newest sessions in the table; the trends cover all


def session_result(rec: dict) -> str:
    """How one session ended, from its iterations.jsonl record."""
    if rec.get("interrupted"):
        return "interrupted"
    if rec.get("timed_out"):
        return "time limit"
    if rec.get("failed") or (rec.get("rc") not in (0, None) and not rec.get("ended_early")):
        return "failed"
    if rec.get("context_full"):
        return "context full"
    if rec.get("memory_full"):
        return "memory full"
    if rec.get("hung_tool"):
        return "hung"
    if rec.get("date_changed"):     # Kilo runs, up to 0.7: its prompt carried the date
        return "midnight"
    return {"done": "done", "blocked": "blocked", "split": "split"}.get(rec.get("task_status"), "continues")


def _started(record: dict) -> datetime | None:
    try:
        return datetime.fromisoformat(str(record.get("started") or ""))
    except ValueError:
        return None


def session_table(records: list[dict], window: int) -> tuple[list[str], list[list[str]]]:
    """Header and plain-text rows, one per session: when it started, what it did, cost and needed.
    Start times show the weekday when the sessions span more than one day."""
    head = ["#", "started", "task", "result", "time", "tools", "peak ctx", "t/s", "wired", "swap"]
    starts = [_started(r) for r in records]
    one_day = len({s.date() for s in starts if s}) <= 1
    rows = []
    for r, start in zip(records, starts):
        peak = r.get("peak_context") or 0
        ctx = ui.tokens(peak) + (f" {peak * 100 // window:>3}%" if window and peak else "")
        tools = str(r.get("tools") or 0) + (f" ({r['tool_errors']}✗)" if r.get("tool_errors") else "")
        when = "" if start is None else f"{start:%H:%M}" if one_day else f"{start:%a %H:%M}"
        rows.append([f"{r.get('n', 0):02d}", when, str(r.get("task") or ""), session_result(r),
                     ui.duration(r.get("seconds") or 0), tools, ctx,
                     f"{r['avg_tok_per_s']:.1f}" if r.get("avg_tok_per_s") else "",
                     f"{r['peak_wired_gb']:.1f} GB" if r.get("peak_wired_gb") else "",
                     f"+{r['swap_growth_gb']:.1f}" if (r.get("swap_growth_gb") or 0) >= 0.1 else ""])
    return head, rows


TREND_MIN_BARS = 8
TREND_MAX_BARS = 60
TREND_HEAD = ["", "", "min", "avg", "max"]


def trend_bars(n_sessions: int, numbers_width: int, label_width: int, columns: int) -> int:
    """How many bars fit beside the numbers: indent, label, gaps and the numbers take the rest.
    One column stays free, since some terminals wrap a line that ends exactly at the edge."""
    room = columns - 1 - 4 - label_width - 2 - 2 - numbers_width
    return max(1, min(n_sessions, TREND_MAX_BARS, max(TREND_MIN_BARS, room)))


def trend_rows(records: list[dict], columns: int | None = None) -> tuple[list[list[str]], int]:
    """Table rows (measure, sparkline, min, avg, max), oldest session first, and the number of bars.

    Each sparkline is scaled to the run's own range, so a flat-looking line means the sessions were alike.
    The bars are capped so a row fits the terminal; with more sessions than bars, neighbouring sessions
    are averaged into one bar.
    """
    def spark(key, fmt, lo=None, zero_is_data=True):
        vals = [float(r.get(key) or 0) for r in records]
        seen = vals if zero_is_data else [v for v in vals if v]
        if not any(vals) or not seen:
            return None
        if not zero_is_data:
            vals, lo = [v or None for v in vals], min(seen) if lo is None else lo
        return vals, lo, [fmt(min(seen)), fmt(sum(seen) / len(seen)), fmt(max(seen))]
    measures = [("time", spark("seconds", ui.duration, lo=0)),
                ("peak ctx", spark("peak_context", lambda v: ui.tokens(v), zero_is_data=False)),
                ("speed", spark("avg_tok_per_s", lambda v: f"{v:.1f} t/s", zero_is_data=False)),
                ("wired", spark("peak_wired_gb", lambda v: f"{v:.1f} GB", zero_is_data=False)),
                ("swap", spark("swap_growth_gb", lambda v: f"+{v:.1f} GB", lo=0))]
    measures = [(k, v) for k, v in measures if v]
    if not measures:
        return [], 0
    numbers = sum(max(len(v[2][i]) for _, v in measures) for i in range(3)) + 2 * 2
    label = max(len(k) for k, _ in measures)
    bars = trend_bars(len(records), numbers, label, columns or ui.width())
    return [[ui.muted(name), ui.sparkline(vals, lo, width=bars), *nums]
            for name, (vals, lo, nums) in measures], bars


def print_run_report(records: list[dict], window: int, columns: int | None = None) -> None:
    """The per-session table and trends at the end of a task run (two sessions or more)."""
    if len(records) < 2:
        return
    shown = records[-REPORT_MAX_ROWS:]
    head, rows = session_table(shown, window)
    colour = {"done": ui.leaf, "failed": ui.error_text, "context full": ui.warn_text, "midnight": ui.warn_text,
              "memory full": ui.warn_text, "hung": ui.warn_text,
              "time limit": ui.warn_text, "blocked": ui.warn_text, "interrupted": ui.warn_text}
    for row in rows:
        row[1] = ui.muted(row[1])
        row[3] = colour.get(row[3], ui.muted)(row[3])
    for col in range(len(head) - 1, 0, -1):         # columns with nothing in them: swap, mostly
        if not any(row[col] for row in rows):
            del head[col]
            rows = [row[:col] + row[col + 1:] for row in rows]
    ui.heading("Sessions" + (f"  {ui.muted(f'newest {len(shown)} of {len(records)}')}" if len(shown) < len(records)
                             else ""))
    ui.table(head, rows, align="r" + "".join("l" if h in ("started", "task", "result") else "r" for h in head[1:]),
             indent=4)
    if len(records) < 3:
        return
    trends, bars = trend_rows(records, columns)
    if trends:
        per_bar = ("one bar per session" if bars >= len(records)
                   else f"{len(records)} sessions in {bars} bars")
        ui.heading(f"Trends  {ui.muted(f'oldest first, {per_bar}')}")
        ui.table(TREND_HEAD, trends, align="llrrr", indent=4)
