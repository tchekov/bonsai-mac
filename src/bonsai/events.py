"""Read a session's event stream: render it and collect stats.

One JSON object per line. The shape is that of Kilo, the agent bonsai ran on up to 0.7:
harness.PiAdapter translates Pi's events to it, so the logs of all runs read the same.
What only Kilo wrote: step_start, a tool's state.time and title, a compaction's
metadata.compaction_continue. `bonsai task` and `bonsai watch` show events through here.
"""
from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass, field
from pathlib import Path

from . import ui
from .server import REASONING_BUDGET_MESSAGE

ICONS = {"read": "→", "grep": "✱", "glob": "✱", "list": "✱", "bash": "$", "edit": "✎", "write": "✎"}

RUNNER_NOTE = "[bonsai]"   # starts a steering message the runner sent itself (rules.ContextNudge)


def parse(line: str) -> dict | None:
    line = line.strip()
    if not line.startswith("{"):
        return None
    try:
        ev = json.loads(line)
    except ValueError:
        return None
    return ev if isinstance(ev, dict) and "type" in ev else None


def is_abort(ev: dict) -> bool:
    """An error event that only reports that the session was aborted."""
    return ev.get("type") == "error" and "abort" in error_message(ev).lower()


def is_compaction(ev: dict) -> bool:
    part = ev.get("part") or {}
    return part.get("type") == "compaction" or bool((part.get("metadata") or {}).get("compaction_continue"))


def error_message(ev: dict) -> str:
    err = ev.get("error") or {}
    if isinstance(err, str):
        return ui.safe(ui.strip_ansi(err))
    data = err.get("data") or {}
    # an agent may colour its messages ("\x1b[91mError: …"); the codes go before printing
    return ui.safe(ui.strip_ansi(str(data.get("message") or err.get("message") or err.get("name") or "unknown error")))


@dataclass
class Stats:
    """Aggregates for one session (one iteration)."""
    session_id: str = ""
    label: str = ""            # what the runner called this session (task title, "single session")
    context_limit: int = 0     # the session's context window, from the runner
    steps: int = 0
    tools: int = 0
    tool_errors: int = 0
    context: int = 0          # tokens in the last request (≈ current context size)
    peak_context: int = 0
    input_tokens: int = 0     # summed over requests (what the server had to process)
    output_tokens: int = 0
    tok_per_s: float = 0.0
    compactions: int = 0
    errors: list = field(default_factory=list)
    files_edited: set = field(default_factory=set)
    started_ms: int = 0
    first_compaction: dict | None = None   # where the session was when context first overflowed
    first_step_s: float = 0.0  # session start to the first finished step: mostly the cold prefill
    cache_read_tokens: int = 0  # prompt tokens served from the server's cache (not prefilled again)
    cost: float = 0.0          # US dollars, as the harness reports the steps (0 for local models)
    speed_sum: float = 0.0     # sum and count of per-step generation speeds, for the average
    speed_n: int = 0
    # Memory, sampled by the runner while the session runs (macOS; 0 / "" elsewhere)
    peak_wired: int = 0        # bytes, system-wide wired (model + KV cache + what macOS pins)
    min_available: int = 0     # bytes apps could still get (free + inactive + purgeable)
    swap_growth: int = 0       # bytes of swap added since the session started
    pressure: str = ""         # worst kernel memory pressure seen: normal | warn | critical
    level: str = ""            # worst machine.Memory.level seen: "" | low | critical
    peak_swap: int = 0         # bytes of swap in use, system-wide
    peak_stored: int = 0       # bytes held compressed (in RAM or swap), system-wide
    peak_server: int = 0       # bytes: the model server's footprint (server.model_footprint)
    memory_users: dict = field(default_factory=dict)   # GB at the start: the model server, the wallpaper, others
    # Power, read with memory (macOS laptops): the Mac's whole draw, not the model's alone
    peak_power: float = 0.0     # W: the highest one-minute average
    minute_power: float = 0.0   # W: the latest one-minute average
    power_seconds: float = 0.0  # from the first reading to the last
    _peak_reading: float = 0.0  # W: the highest single reading, for a session shorter than a minute
    _held: float = 0.0          # J: each reading held until the next (when there are no running sums)
    _first_power: tuple = ()    # (accumulated, count) where the session's first whole minute began
    _last_power: tuple = ()     # (seconds, watts, accumulated, count) at the reading before

    @property
    def avg_tok_per_s(self) -> float:
        return self.speed_sum / self.speed_n if self.speed_n else 0.0

    def add_memory(self, wired: int, available: int, swap_used: int, pressure: str, baseline_swap: int,
                   stored: int = 0, server: int = 0, level: str = "") -> None:
        self.peak_wired = max(self.peak_wired, wired)
        self.peak_swap = max(self.peak_swap, swap_used)
        self.peak_stored = max(self.peak_stored, stored)
        self.peak_server = max(self.peak_server, server)
        self.min_available = min(self.min_available, available) if self.min_available else available
        self.swap_growth = max(self.swap_growth, swap_used - baseline_swap)
        order = {"": 0, "normal": 1, "warn": 2, "critical": 3}
        if order.get(pressure, 0) > order.get(self.pressure, 0):
            self.pressure = pressure
        if level == "critical" or not self.level:
            self.level = level

    def add_power(self, seconds: float, watts: float, accumulated: int = 0, count: int = 0) -> None:
        """One power reading at `seconds` (any monotonic clock). `watts` is the power
        manager's latest reading, a single moment; `accumulated` and `count` are its running
        sum of readings (mW, about one a second) and how many it holds. Those advance once a
        minute, and their differences give the true average in between (machine.Power)."""
        self._peak_reading = max(self._peak_reading, watts)
        if self._last_power:
            then, before, acc, n = self._last_power
            if seconds > then:
                self._held += before * (seconds - then)
                self.power_seconds += seconds - then
            if count > n and accumulated > acc:
                if not self._first_power:
                    # The minute that just ended began before the session: count from here
                    self._first_power = (accumulated, count)
                else:
                    self.minute_power = (accumulated - acc) / (count - n) / 1000
                    self.peak_power = max(self.peak_power, self.minute_power)
            elif count <= n:            # no new minute yet: keep where the last one ended
                accumulated, count = acc, n
        self._last_power = (seconds, watts, accumulated, count)

    @property
    def avg_power(self) -> float:
        """W over the session: the running sums' average where they advanced, else the readings held."""
        if self._last_power and self._first_power:
            acc, n = self._last_power[2] - self._first_power[0], self._last_power[3] - self._first_power[1]
            if n > 0 and acc > 0:
                return acc / n / 1000
        return self._held / self.power_seconds if self.power_seconds else 0.0

    @property
    def energy(self) -> float:
        """J: the average over the time the readings cover."""
        return self.avg_power * self.power_seconds

    def add(self, ev: dict, after_end: bool = False) -> None:
        """Count one event. `after_end`: the runner already ended this session, so an
        "Aborted" error and tool calls cut off by it are the runner's doing, not failures."""
        self.session_id = self.session_id or str(ev.get("sessionID") or "")
        ts = ev.get("timestamp")
        if isinstance(ts, (int, float)) and not self.started_ms:
            self.started_ms = int(ts)
        kind = ev.get("type")
        part = ev.get("part") or {}
        if kind == "session_meta":
            if ev.get("label"):
                self.label = str(ev["label"])
            try:
                self.context_limit = int(ev.get("context_limit") or self.context_limit or 0)
            except (TypeError, ValueError):
                pass
            return
        if kind == "step_finish":
            self.steps += 1
            tok = part.get("tokens") or {}
            total = int(tok.get("total") or 0)
            if total:
                self.context = total
                self.peak_context = max(self.peak_context, total)
            self.input_tokens += int(tok.get("input") or 0)
            self.cache_read_tokens += int((tok.get("cache") or {}).get("read") or 0)
            self.output_tokens += int(tok.get("output") or 0) + int(tok.get("reasoning") or 0)
            cost = part.get("cost")
            if isinstance(cost, (int, float)) and cost > 0:
                self.cost += float(cost)
            gen = (part.get("metrics") or {}).get("generation")
            if isinstance(gen, (int, float)) and gen > 0:
                self.tok_per_s = float(gen)
                self.speed_sum += float(gen)
                self.speed_n += 1
        elif kind == "tool_use":
            self.tools += 1
            state = part.get("state") or {}
            failed = state.get("status") == "error" or (state.get("metadata") or {}).get("exit") not in (None, 0)
            if failed and not after_end:   # a call cut off because the runner ended the session isn't a failure
                self.tool_errors += 1
            tool = part.get("tool") or ""
            if tool in ("edit", "write"):
                fp = (state.get("input") or {}).get("filePath")
                if fp:
                    self.files_edited.add(fp)
        elif kind == "text" and is_compaction(ev):
            self.compactions += 1
            if self.first_compaction is None:
                self.first_compaction = {
                    "step": self.steps, "tools": self.tools, "context": self.peak_context,
                    "minutes": round((ts - self.started_ms) / 60000, 1)
                    if isinstance(ts, (int, float)) and self.started_ms else None,
                }
        elif kind == "error":
            if not (after_end and is_abort(ev)):
                self.errors.append(error_message(ev))

    def as_dict(self) -> dict:
        return {
            "session_id": self.session_id, "steps": self.steps, "tools": self.tools,
            "tool_errors": self.tool_errors, "context": self.context, "peak_context": self.peak_context,
            "input_tokens": self.input_tokens, "output_tokens": self.output_tokens,
            "cache_read_tokens": self.cache_read_tokens, "cost": round(self.cost, 4),
            "tok_per_s": round(self.tok_per_s, 2), "compactions": self.compactions,
            "first_compaction": self.first_compaction, "first_step_s": round(self.first_step_s, 1),
            "errors": self.errors, "files_edited": sorted(self.files_edited),
            "avg_tok_per_s": round(self.avg_tok_per_s, 2),
            "peak_wired_gb": round(self.peak_wired / 2**30, 2) if self.peak_wired else None,
            "min_available_gb": round(self.min_available / 2**30, 2) if self.peak_wired else None,
            "swap_growth_gb": round(max(0, self.swap_growth) / 2**30, 2) if self.peak_wired else None,
            "memory_pressure": self.pressure or None, "memory_level": self.level or None,
            "peak_swap_gb": round(self.peak_swap / 2**30, 2) if self.peak_wired else None,
            "peak_compressed_gb": round(self.peak_stored / 2**30, 2) if self.peak_stored else None,
            "peak_server_footprint_gb": round(self.peak_server / 2**30, 2) if self.peak_server else None,
            "memory_users_gb": self.memory_users or None,
            "peak_power_w": round(self.peak_power or self._peak_reading, 1) if self._peak_reading else None,
            "avg_power_w": round(self.avg_power, 1) if self.power_seconds else None,
            "energy_wh": round(self.energy / 3600, 3) if self.power_seconds else None,
        }


# --------------------------------------------------------------------------
# Rendering

def _rel(path: str, root: str) -> str:
    path = ui.safe(path)
    if root and path.rstrip("/") == root.rstrip("/"):
        return "."
    if root and path.startswith(root.rstrip("/") + "/"):
        return path[len(root.rstrip("/")) + 1:]
    return ui.home_path(path)


def _first_line(text: str) -> str:
    for line in str(text).splitlines():
        if line.strip():
            return ui.safe(line).strip()
    return ""


def _tool_seconds(part: dict) -> float | None:
    """How long the tool took, from its state.time (Kilo) or duration (Pi)."""
    state = part.get("state") or {}
    t = state.get("time") or {}
    try:
        start, end = float(t.get("start")), float(t.get("end"))
        if end >= start:
            return (end - start) / 1000
    except (TypeError, ValueError):
        pass
    try:
        ms = (state.get("metadata") or {}).get("duration_ms")
        if ms is not None:
            return max(0.0, float(ms) / 1000)
    except (TypeError, ValueError):
        pass
    return None


SLOW_TOOL_SECONDS = 1.0     # a tool line shows how long the tool took from here on


def tool_summary(part: dict, root: str = "", verbose: bool = False) -> tuple[str, str]:
    """(detail, suffix) for a tool_use part. `verbose` keeps commands, patterns and
    titles whole instead of fitting them to one short line; the suffix (status, the
    last line of a failure, the time a slow tool took) is the same in both views."""
    tool = part.get("tool") or "?"
    state = part.get("state") or {}
    inp = state.get("input") or {}
    meta = state.get("metadata") or {}
    detail, suffix = "", ""
    if tool == "read":
        detail = _rel(str(inp.get("filePath", "")), root)
        off, lim = inp.get("offset"), inp.get("limit")
        if off or lim:
            start = int(off or 1)
            detail += ui.muted(f":{start}-{start + int(lim or 0) - 1}" if lim else f":{start}-")
    elif tool in ("grep", "glob"):
        pattern = ui.safe(inp.get("pattern", ""))
        detail = f'"{pattern if verbose else ui.shorten(pattern, 60)}"'
        where = inp.get("path") or inp.get("include")
        if where:
            detail += ui.muted(f" in {_rel(str(where), root)}")
        count = meta.get("matches")
        if isinstance(count, int):
            suffix = ui.muted(f"{count} match" + ("" if count == 1 else "es"))
    elif tool == "list":
        detail = _rel(str(inp.get("path") or "."), root)
    elif tool == "bash":
        command = ui.safe(inp.get("command", ""))
        detail = command if verbose else _first_line(command)   # render() fits it to the line
        code = meta.get("exit")
        if isinstance(code, int):
            suffix = ui.leaf(ui.OK) if code == 0 else ui.error_text(f"exit {code}")
            if code != 0:
                tail = [ui.safe(l) for l in str(state.get("output") or "").splitlines()
                        if ui.safe(l).strip()]
                if tail:
                    suffix += ui.muted(f"  {ui.shorten(tail[-1], 40)}")
    elif tool in ("edit", "write"):
        detail = _rel(str(inp.get("filePath") or ""), root)
    else:
        title = ui.safe(state.get("title") or "")
        raw = title or json.dumps(inp)
        detail = ui.safe(raw if verbose else raw[:200])
    if state.get("status") == "error":
        msg = _first_line(state.get("error") or "failed")
        suffix = ui.error_text(f"{ui.FAIL} {ui.shorten(msg, 70)}")
    seconds = _tool_seconds(part)
    if seconds is not None and seconds >= SLOW_TOOL_SECONDS:
        suffix += ui.muted(("  " if suffix else "") + (ui.duration(seconds) if seconds >= 60
                                                       else f"{seconds:.1f}s"))
    return detail, suffix


def head_tail(lines: list[str], head: int = 2, tail: int = 2) -> tuple[list[str], int, list[str]]:
    """Split lines into (first, hidden count, last) for a short overview."""
    if len(lines) <= head + tail + 1:
        return lines, 0, []
    return lines[:head], len(lines) - head - tail, lines[-tail:]


BUDGET_NOTE = "(reasoning budget reached: told to answer now)"


# Lines of thinking and tool calls are cut where the terminal ends, so every
# shortened line ends in the same column ("    ∴ " and "    $ bash " both count).
PAD = "    "


def _lines(text) -> list[str]:
    text = str(text or "")
    if REASONING_BUDGET_MESSAGE in text:     # llama.cpp appends it mid-sentence: its own line
        text = text.replace(REASONING_BUDGET_MESSAGE, "\n" + BUDGET_NOTE + "\n")
    return [l for l in (ui.safe(l).rstrip() for l in text.splitlines()) if l.strip()]


def _barred(bar: str, line: str, style=lambda t: t, exact: bool = False, pad: str = PAD) -> list[str]:
    """One line of text behind `bar`, wrapped (`ui.wrap`) with the bar on every line."""
    room = max(20, ui.width() - len(pad) - 2)
    return [f"{pad}{bar} {style(w)}" for w in ui.wrap(line, room, exact=exact)]


_BULLET = re.compile(r"^(\s*)[-*+] (?=\S)")
_CODE = re.compile(r"`([^`]+)`")
_BOLD = re.compile(r"\*\*(?=\S)(.+?)(?<=\S)\*\*")


def _formatted(line: str) -> str:
    """One line of the agent's Markdown with its **bold** text, `code` and bullets shown as such."""
    codes: list[str] = []

    def keep(m) -> str:             # stars inside code mean something else (2 ** 8)
        codes.append(m.group(1))
        return f"\0{len(codes) - 1}\0"

    def show(text: str, *roles: str) -> str:
        return "".join(ui.style(codes[int(p)], "code", *roles) if i % 2 else ui.style(p, *roles) if p else ""
                       for i, p in enumerate(text.split("\0")))
    line = _CODE.sub(keep, _BULLET.sub(r"\1• ", line))
    return "".join(show(p, "bold") if i % 2 else show(p) for i, p in enumerate(_BOLD.split(line)))


def _is_fence(line: str) -> bool:
    return line.lstrip().startswith("```")


def _message(lines: list[str], skip: int = 0) -> list[str]:
    """The agent's text after its first `skip` lines: every line, wrapped, never shortened. It is
    what the agent tells you (its report, an edge case it is unsure about), so none of it is left
    out. Without colour, and in a ``` block, it stays as the agent wrote it."""
    out, block = [], sum(map(_is_fence, lines[:skip])) % 2 == 1
    for line in lines[skip:]:
        fence = _is_fence(line)
        out += _barred(ui.leaf("│"), line if block or fence or not ui.COLOR else _formatted(line))
        block ^= fence
    return out


HEAD = 2        # so many of a thought's first lines are always shown


def _thinking(lines: list[str], verbose: bool, skip: int = 0) -> list[str]:
    """Reasoning: the first and last two lines, the middle elided (all of them with
    `verbose`); each line cut at the end of the terminal unless `verbose` wraps it.
    Without the first `skip` lines: at most HEAD unless `verbose`, or all of them."""
    lines = [l.strip() for l in lines]
    bar, room = ui.faint("∴"), ui.width() - len(PAD) - 2
    if verbose:
        return [w for l in lines[skip:] for w in _barred(bar, l, ui.muted)]
    first, hidden, last = head_tail(lines, HEAD)
    out = [f"{PAD}{bar} {ui.muted(ui.shorten(l, room))}" for l in first]
    if hidden:
        out.append(f"{PAD}{bar} {ui.muted(f'… {hidden} more line' + ('s' if hidden != 1 else ''))}")
    out += [f"{PAD}{bar} {ui.muted(ui.shorten(l, room))}" for l in last]
    return out[skip:]


def _tool_lines(part: dict, root: str, verbose: bool) -> list[str]:
    tool = ui.safe(part.get("tool") or "?")
    detail, suffix = tool_summary(part, root, verbose)
    icon = ICONS.get(tool, "•")
    head = f"{PAD}{ui.accent(icon)} {ui.muted(tool.ljust(5))} "
    tail = f"  {suffix}" if suffix else ""
    if not verbose:
        room = ui.width() - ui.visible_len(head) - ui.visible_len(tail)
        if ui.visible_len(detail) > room and tail and ui.visible_len(detail) > 24:
            # a long command and its exit status: the command gives way first
            if "\x1b" in detail:
                detail = ui.clip(detail, max(24, room))
            else:
                detail = ui.shorten(detail, max(24, room))
        return [ui.clip(head + detail + tail)]
    # Verbose: every line of a multi-line command, pattern or title, whole; long
    # lines wrap instead of being shortened, with the status on the last line.
    raw = detail.splitlines() or [""]
    indent = ui.visible_len(head)
    out = []
    for i, line in enumerate(raw):
        last = i == len(raw) - 1
        limit = max(indent + 20, ui.width() - (ui.visible_len(tail) if last else 0))
        out += ui.wrap((head if not out else " " * indent) + line, limit, indent, exact=True)
    out[-1] += tail
    return out


def _tool_output(part: dict) -> list[str]:
    """A tool's full output and diff, exactly as logged (verbose view), further in than what
    the agent says: its bar alone would differ from that only in colour."""
    pad = PAD + "  "
    state = part.get("state") or {}
    meta = state.get("metadata") or {}
    out = state.get("output")
    output = str(out) if out and str(out).strip() else ""
    diff = meta.get("diff")
    diff = str(diff) if diff and str(diff).strip() and str(diff).strip() not in output else ""
    if not diff and (part.get("tool") or "") == "write":
        content = (state.get("input") or {}).get("content")
        if isinstance(content, str) and content.strip():
            diff = "@@ content\n" + "\n".join("+" + line for line in content.splitlines())
    if not output and not diff:
        return []
    bar = ui.faint("│")
    lines = []
    if output:
        raw = [ui.safe(l).rstrip() for l in output.splitlines()]
        while raw and not raw[-1].strip():
            raw.pop()
        while raw and not raw[0].strip():
            raw.pop(0)
        lines += [w for l in raw for w in _barred(bar, l, ui.muted, True, pad)]
    if diff:
        if lines:
            lines.append(f"{pad}{bar}")
        raw = [ui.safe(l).rstrip() for l in diff.splitlines()]
        while raw and not raw[-1].strip():
            raw.pop()
        lines += [w for l in raw for w in _barred(bar, l, lambda w, l=l: _diff_line(w, l), True, pad)]
    return lines


def _diff_line(piece: str, line: str) -> str:
    """`piece` of a diff's `line`, coloured by the whole line's kind."""
    if line.startswith(("+++", "---", "Index:", "===")):
        return ui.muted(piece)
    if line.startswith("+"):
        return ui.leaf(piece)
    if line.startswith("-"):
        return ui.error_text(piece)
    if line.startswith("@@"):
        return ui.accent(piece)
    return ui.muted(piece)


def _session_end(ev: dict, verbose: bool) -> list[str]:
    """The summary `bonsai task` prints under a session."""
    out = []
    outcome = ui.safe(ev.get("outcome") or "").strip()
    if outcome:
        if ev.get("failed"):
            out += _wrapped(f"  {ui.error_text(ui.FAIL)} ", outcome)
        else:
            what, gap, took = outcome.partition("  ")
            style = ui.leaf if what.startswith(ui.OK) else ui.warn_text if what.startswith(ui.WARN) else ui.bold
            out += ui.wrap(f"  {style(what)}{gap}{ui.muted(took)}")
    line = ui.safe(ev.get("line") or "").strip()        # since 0.8: the rows in one line
    if line and not verbose:
        out += ui.wrap(f"{PAD}{ui.muted(line)}")
    rows = (ev.get("rows") or []) if verbose or not line else []
    rows = [r for r in rows if isinstance(r, (list, tuple)) and len(r) >= 2]
    if rows:
        rows = [(ui.safe(key), value) for key, value, *_ in rows]   # the log is in the project
        pad = max(len(key) for key, _ in rows)
        for key, value in rows:
            out += ui.wrap(f"{PAD}{ui.muted(key.ljust(pad))}  {ui.safe(value)}", indent=len(PAD) + pad + 2)
    for line in ev.get("lines") or []:
        text = ui.safe(str(line)).strip()
        if text:
            out += ui.wrap(f"{PAD}{ui.muted(text)}")
    return out


def _wrapped(prefix: str, text: str, style=lambda t: t) -> list[str]:
    """`prefix` and `text` wrapped under it; continuation lines start under the text."""
    return ui.wrap(prefix + style(text), indent=ui.visible_len(prefix))


COMPACTION_NOTE = ("context compacted — the summary may be lossy; "
                   "the plan in .bonsai/ is the source of truth")


def render(ev: dict, root: str = "", verbose: bool = False) -> list[str]:
    """Lines to print for one event (often none). Both views show an element the same way;
    `verbose` only adds: every thought line, whole commands, tool output and diffs."""
    kind = ev.get("type")
    part = ev.get("part") or {}
    if kind == "tool_use":
        out = _tool_lines(part, root, verbose)
        if verbose:
            out += _tool_output(part)
        return out
    if kind == "status":
        text = ui.safe(ev.get("text") or "").strip()
        if not text:
            return []
        return ui.wrap(f"{PAD}{ui.muted(text)}")
    if kind == "session_end":
        return _session_end(ev, verbose)
    if kind == "steer":     # a message from `bonsai steer` (or the runner's), as the agent received it
        text = ui.safe(part.get("text") or "").strip()
        who = "you:"
        if text.startswith(RUNNER_NOTE):
            who, text = "bonsai:", text[len(RUNNER_NOTE):].strip()
        return _wrapped(f"{PAD}{ui.accent('↪ ' + who)} ", text or "(empty)")
    if kind == "text":
        if is_compaction(ev):
            return _wrapped(f"{PAD}{ui.warn_text('⟳')} ", COMPACTION_NOTE, ui.warn_text)
        return _message(_lines(part.get("text")))
    if kind == "reasoning":
        return _thinking(_lines(part.get("text")), verbose)
    if kind == "error":
        return _wrapped(f"{PAD}{ui.error_text(ui.FAIL)} {ui.error_text('error:')} ", error_message(ev))
    return []


STEP_RULE = "┄" * 3        # between one step's tool calls and the next step


class _Block:
    """A thought, a text or a tool call that the model is writing (from its "delta" events)."""

    def __init__(self, kind: str, index: int):
        self.kind, self.index = kind, index
        self.done: list[str] = []       # its finished lines, as _lines() gives them
        self.rest = ""                  # what came after them
        self.printed = 0                # so many of its lines are printed for good
        self.call: dict = {}            # a tool call: the part of its latest event

    def add(self, part: dict) -> None:
        if self.kind == "tool":
            self.call = part
            return
        self.rest += part["text"]
        if "\n" in part["text"]:
            whole, _, self.rest = self.rest.rpartition("\n")
            self.done += _lines(whole)

    def lines(self) -> list[str]:
        return self.done + _lines(self.rest)


def _last_text(value) -> str:
    """The string in a tool call's arguments that was written last."""
    while isinstance(value, (dict, list)) and value:
        value = list(value.values() if isinstance(value, dict) else value)[-1]
    return value if isinstance(value, str) else ""


class View:
    """Renders the events of one session in order, as `bonsai task` and `bonsai watch` show
    them, with a faint rule where a new step starts so that a step's thinking and text read
    together with the tool calls they lead to.

    A step's events come as thinking and text, then its tool calls: so one starts at thinking
    or text after a tool call. Steps that only call tools read as one list.

    An answer can also be shown while the model writes it. stream() takes the pieces; settled() gives
    the lines that won't change any more, to be printed; live() the rows for what is still being
    written, to be shown below them for now. When the whole thought or text comes as an event,
    lines() leaves out what settled() gave. So both ways print the same in the end."""

    def __init__(self, root: str = "", verbose: bool = False):
        self.root, self.verbose = root, verbose
        self._after_tool = False      # the last shown agent event was a tool call
        self._answer: list[_Block] = []
        self._running: dict = {}      # the tool calls that run: id -> their tool_start part

    def lines(self, ev: dict) -> list[str]:
        kind, part = ev.get("type"), ev.get("part") or {}
        if kind == "status":            # it can come in the middle of an answer
            return render(ev, self.root, self.verbose)
        if kind == "tool_start":
            self._running[part.get("callID")] = part
        elif kind == "tool_use":
            self._running.pop(part.get("callID"), None)
        elif kind == "session_meta":    # an interrupted eval run goes on in the same log
            self._running = {}
        elif kind == "session_end":
            self._running = {}
            return self.unfinished() + render(ev, self.root, self.verbose)
        if kind in ("reasoning", "text") and not is_compaction(ev):
            i = next((i for i, b in enumerate(self._answer) if b.kind == kind), None)
            printed = 0 if i is None else self._answer[i].printed
            self._answer = self._answer[0 if i is None else i + 1:]
            out = self._rows(kind, _lines(part.get("text")), printed)
        else:
            self._answer = []
            out = render(ev, self.root, self.verbose)
        if not out or kind not in ("reasoning", "text", "tool_use", "steer", "error"):
            return out
        return self._rule(kind) + out

    def _rows(self, kind: str, lines: list[str], skip: int) -> list[str]:
        return _message(lines, skip) if kind == "text" else _thinking(lines, self.verbose, skip)

    def _rule(self, kind: str) -> list[str]:
        """The rule, if a new step starts with an event of this kind."""
        new_step = self._after_tool and kind != "tool_use"
        self._after_tool = kind == "tool_use"
        return [f"{PAD}{ui.faint(STEP_RULE)}"] if new_step else []

    def stream(self, ev: dict) -> None:
        """A piece of the answer that the model is writing (a "delta" event)."""
        part = ev["part"]
        block = next((b for b in self._answer if b.index == part["index"]), None)
        if block is None:
            block = _Block(part["type"], part["index"])
            self._answer.append(block)
        block.add(part)

    def settled(self) -> list[str]:
        """The lines of the answer so far that are new and stay as they are."""
        out = []
        for block in self._answer:
            if block.kind == "tool" or not (lines := block.lines()):
                continue
            out += self._rule(block.kind)
            if block is self._answer[-1]:       # it goes on
                # of a shortened thought's later lines, only its end tells which ones stay
                lines = block.done if self.verbose or block.kind == "text" else block.done[:HEAD]
            out += self._rows(block.kind, lines, block.printed)
            block.printed = len(lines)
        return out

    def live(self, limit: int = 6) -> list[str]:
        """The last `limit` rows of what settled() left out: what the model is writing, or the tool
        calls that are running."""
        out = []
        for block in self._answer:
            if block.kind == "tool":
                out += self._call_rows(block.call, limit if block is self._answer[-1] else 0)
            elif block.kind == "text":
                out += _message(block.lines(), block.printed)
            else:       # wrapped, never shortened: its newest words have to be in sight
                out += _thinking(block.lines()[max(block.printed, len(block.done) - limit):], True)
        for part in self._running.values() if not self._answer else ():
            out += self._call_rows(part, 0)
        return out[-limit:]

    def _call_rows(self, part: dict, limit: int) -> list[str]:
        """A tool call's line, and in `limit` rows also the end of a file, an edit or a command that
        doesn't fit there."""
        head = _tool_lines(part, self.root, False)
        inp = part["state"]["input"]
        text = ui.safe(_last_text(inp)).rstrip()
        if not limit or not text or text in ui.strip_ansi(head[0]) or text == inp.get("filePath"):
            return head
        rows = [w for l in text.splitlines()[-limit:] for w in _barred(ui.faint("│"), l, ui.muted, True, PAD + "  ")]
        return head + rows[-(limit - 1):]

    def unfinished(self) -> list[str]:
        """The rest of an answer that was cut off, so that no event will bring its end."""
        return [l for b in list(self._answer) if b.kind != "tool"
                for l in self.lines({"type": b.kind, "part": {"text": "\n".join(b.lines())}})]


def live_detail(stats: Stats, context_limit: int = 0) -> str:
    """Spinner detail: 'step 4 · ctx 21.9K/96K (22%) · 6.0 t/s'."""
    context_limit = context_limit or stats.context_limit
    bits = [f"step {stats.steps + 1}"]
    if stats.context:
        ctx = f"ctx {ui.tokens(stats.context)}"
        if context_limit:
            ctx += f"/{ui.ctx(context_limit)} ({stats.context * 100 // context_limit}%)"
        bits.append(ctx)
    if stats.tok_per_s:
        bits.append(f"{stats.tok_per_s:.1f} t/s")
    if stats.compactions:
        bits.append(f"compacted ×{stats.compactions}")
    return f" {ui.DOT} ".join(bits)


def read_log(path: str | os.PathLike) -> tuple[list[dict], Stats]:
    events, stats = [], Stats()
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            for line in fh:
                ev = parse(line)
                if ev:
                    events.append(ev)
                    stats.add(ev)
    except OSError:
        pass
    return events, stats


def render_log(path: str | os.PathLike, view: View, growing: bool = False) -> tuple[list[list[str]], Stats, int]:
    """A session log as `view` shows it: the lines of every event (often none), the statistics
    and the bytes read. `growing`: complete lines only, the rest is still being written."""
    shown, stats = [], Stats()
    try:
        with open(path, "rb") as fh:
            data = fh.read()
    except OSError:
        return shown, stats, 0
    pos = data.rfind(b"\n") + 1 if growing else len(data)
    for raw in data[:pos].decode("utf-8", errors="replace").splitlines():
        ev = parse(raw)
        if ev:
            stats.add(ev)
            shown.append(view.lines(ev))
    return shown, stats, pos


def new_events(path: Path, pos: int) -> tuple[list[dict], int]:
    """The events after byte `pos` of a log that is still being written (complete lines only), and
    where the next call goes on."""
    try:
        if path.stat().st_size <= pos:
            return [], pos
        with open(path, "rb") as fh:
            fh.seek(pos)
            chunk = fh.read()
    except OSError:
        return [], pos
    cut = chunk.rfind(b"\n") + 1
    lines = chunk[:cut].decode("utf-8", errors="replace").splitlines()
    return [ev for ev in map(parse, lines) if ev], pos + cut
