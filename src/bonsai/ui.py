"""Terminal output: one palette, a few building blocks, and a small bonsai.

Everything that prints to the user goes through here, so colours and symbols
stay consistent across commands, and every line fits the terminal: `_emit` wraps
what is too long with `wrap`, the one wrapping function. Colour is used only on a
TTY and honours NO_COLOR / FORCE_COLOR.
"""
from __future__ import annotations

import itertools
import os
import re
import shutil
import sys
import threading
import time
from contextlib import contextmanager
from typing import Callable, Iterable, Iterator, Sequence

# --------------------------------------------------------------------------
# Colour

def _want_color(stream) -> bool:
    if os.environ.get("NO_COLOR"):
        return False
    if os.environ.get("FORCE_COLOR") or os.environ.get("BONSAI_COLOR") == "1":
        return True
    if os.environ.get("TERM") == "dumb":
        return False
    return hasattr(stream, "isatty") and stream.isatty()


COLOR = _want_color(sys.stdout)
TTY = hasattr(sys.stdout, "isatty") and sys.stdout.isatty()

# One look everywhere, as in `bonsai --help`:
#   title()      leaf, bold   what this output is about: `bonsai`, a command, a run, a suite
#   heading()    bold         a section within it: "Start here", "Options", "Runs"
#   accent()     accent       anything you can type: commands, problem, suite, profile and run names;
#                             in a message or a hint, put it in `backticks` (see `marked`)
#   plain                     what things do or are
#   code         purple       what the agent sets in `backticks`: names and code, not for you to type
#   muted()      dimmed       notes, hints, table headers, units, paths shown in passing
#   faint()      faint        lines and bars only: a theme may show it barely
#   ok/warn/fail leaf/warn/error  outcomes, always with ✓ ! ✗ or a word, never by colour alone
#
# The outcomes use the terminal's own green, yellow and red, and dimmed text its own foreground,
# so they fit a light or dark theme. Many themes' blue is unreadable on black: accent is a
# fixed one that shows on both.
PALETTE = {
    "leaf": "32",
    "accent": "38;5;68",
    "warn": "33",
    "error": "31",
    "muted": "0;2",         # the reset lets a note stand in a bold title
    "faint": "90",
    "bold": "1",
    "code": "38;5;140",     # purple, for both light and dark themes
    # the tree is a picture: it has the same colours in every theme
    "tree-leaf": "38;5;114", "tree-shade": "38;5;71", "tree-trunk": "38;5;137", "tree-pot": "38;5;173",
}


def style(text: str, *roles: str) -> str:
    if not COLOR or not roles:
        return text
    codes = ";".join(PALETTE[r] for r in roles if r in PALETTE)
    return f"\033[{codes}m{text}\033[0m"


def leaf(t: str) -> str: return style(t, "leaf")
def accent(t: str) -> str: return style(t, "accent")
def muted(t: str) -> str: return style(t, "muted")
def faint(t: str) -> str: return style(t, "faint")
def warn_text(t: str) -> str: return style(t, "warn")
def error_text(t: str) -> str: return style(t, "error")
def bold(t: str) -> str: return style(t, "bold")


_MARKED = re.compile(r"`([^`\n]+)`")


def marked(text: str, base=lambda t: t) -> str:
    """`text` in the style `base`, with what stands in `backticks` shown as something to type.
    Without colour the backticks stay: then they are what sets a command apart."""
    if not COLOR:
        return text
    parts = _MARKED.split(text)       # odd ones were in backticks
    return "".join(accent(p) if i % 2 else base(p) if p else "" for i, p in enumerate(parts))


def strip_ansi(text: str) -> str:
    return re.sub(r"\x1b\[[0-9;?]*[A-Za-z]", "", text)


_UNSAFE = None


def safe(text) -> str:
    """Text from the model, tools or files, made safe to print: no escape sequences or other
    control characters (they could move the cursor, set the clipboard, retitle the window or
    hide text), and no bidirectional overrides that make a command read differently."""
    global _UNSAFE
    if _UNSAFE is None:
        _UNSAFE = re.compile("[\x00-\x08\x0b-\x1f\x7f-\x9f\u202a-\u202e\u2066-\u2069]")
    return _UNSAFE.sub("", str(text).replace("\t", " "))


def visible_len(text: str) -> int:
    return len(strip_ansi(text))


def width() -> int:
    """Columns to fill: the terminal's, but at least 60 (narrower terminals wrap what
    bonsai prints a second time) and at most 120 (longer lines are hard to read)."""
    return max(60, min(shutil.get_terminal_size((100, 24)).columns - getattr(_beside, "columns", 0), 120))


_beside = threading.local()


@contextmanager
def room_beside(columns: int) -> Iterator[None]:
    """Meanwhile, and in this thread only, width() leaves `columns` free at the right, for a picture."""
    _beside.columns = columns
    try:
        yield
    finally:
        _beside.columns = 0


# --------------------------------------------------------------------------
# Wrapping

_SGR = re.compile(r"\x1b\[[0-9;]*m")
# What a line can start with before its text: a status symbol, a bar or a list marker.
# Continuation lines start under the text after it.
_MARKER = re.compile(r"^(?:[^\w\s]{1,2}|\d{1,2}[.)])$")
SEP = "·"     # between items of a line ("8.5 t/s · 8.1 at the end"): a line breaks there first


def _marker_indent(tokens: list[str]) -> int:
    """Columns before a line's text: its leading spaces and up to two markers ("│ - item")."""
    col, i = 0, 0
    if tokens and tokens[0].isspace():
        col, i = len(tokens[0]), 1
    for _ in range(2):
        if i + 1 < len(tokens) and _MARKER.match(strip_ansi(tokens[i])) and strip_ansi(tokens[i]) != SEP:
            col += visible_len(tokens[i]) + len(tokens[i + 1])
            i += 2
        else:
            break
    return col


def _open_codes(text: str, active: list[str]) -> list[str]:
    """The colour codes still in effect after `text`, starting from `active`."""
    for code in _SGR.findall(text):
        active = [] if code in ("\x1b[0m", "\x1b[m") else active + [code]
    return active


def _cut(text: str, n: int) -> tuple[str, str]:
    """`text` split after `n` visible characters; escape codes are never cut in half."""
    seen, pos = 0, 0
    while pos < len(text) and seen < n:
        m = _ANSI.match(text, pos)
        if m:
            pos = m.end()
            continue
        seen, pos = seen + 1, pos + 1
    while pos < len(text) and _ANSI.match(text, pos):     # codes right after the cut stay with it
        pos = _ANSI.match(text, pos).end()
    return text[:pos], text[pos:]


def wrap(text: str, limit: int | None = None, indent: int | str | None = None,
         exact: bool = False) -> list[str]:
    """`text` as lines of at most `limit` visible columns (default: `width()`).

    Lines that fit stay as they are. A longer one breaks at spaces, between items first
    (parts set apart by " · " or two or more spaces), and goes on under its text: after
    `indent` columns or the prefix `indent` (e.g. a coloured bar), by default after its
    leading spaces and markers ("  ! ", "    │ - "). A word longer than the room is never
    split: a path or command stays whole on a line of its own, so that it can be copied.
    With `exact`, no character changes (commands, tool output, diffs): a line breaks after a
    space close to the edge, which stays, or else at the edge. Colours carry over the breaks."""
    limit = width() if limit is None else limit
    out = []
    for line in str(text).split("\n"):
        if visible_len(line) <= limit:
            out.append(line)
            continue
        tokens = [t for t in re.split(r"( +)", line) if t]
        lead = indent if indent is not None else _marker_indent(tokens)
        lead = " " * lead if isinstance(lead, int) else lead
        if visible_len(lead) > limit // 2:
            lead = " " * (limit // 2)
        room = limit - visible_len(lead)
        out += _wrap_exact(line, limit, lead) if exact else _wrap_words(tokens, limit, lead, room)
    return out


def _wrap_exact(line: str, limit: int, lead: str) -> list[str]:
    out, active, first = [], [], True
    while line:
        room = limit if first else limit - visible_len(lead)
        piece, rest = _cut(line, room)
        if rest:
            space = strip_ansi(piece).rfind(" ") + 1
            if space > room * 2 // 3:
                piece, rest = _cut(line, space)
        line = rest
        start = "" if first else lead + "".join(active)
        active = _open_codes(piece, active)
        out.append(start + piece + ("\x1b[0m" if active and line else ""))
        first = False
    return out


def _wrap_words(tokens: list[str], limit: int, lead: str, room: int) -> list[str]:
    out: list[str] = []
    cur, used, empty, gap, active = "", 0, True, "", []

    def brk():
        nonlocal cur, used, empty, gap
        out.append(cur.rstrip() + ("\x1b[0m" if active else ""))
        cur, used, empty, gap = lead + "".join(active), visible_len(lead), True, ""

    def put(tok):
        nonlocal cur, used, empty, gap, active
        cur, used, empty, gap = cur + gap + tok, used + len(gap) + visible_len(tok), False, ""
        active = _open_codes(tok, active)

    def item_after(i: int) -> int:
        """Columns of the item that starts after token i: up to the next " · " or wide gap."""
        j = i + 1
        while j < len(tokens) and tokens[j].startswith(" "):
            j += 1
        k = j
        while k < len(tokens) and strip_ansi(tokens[k]) != SEP and not tokens[k].startswith("  "):
            k += 1
        return visible_len("".join(tokens[j:k]).rstrip(" "))

    for i, tok in enumerate(tokens):
        if tok.startswith(" "):
            if empty and not out:                  # the line's own leading spaces
                cur, used = cur + tok, used + len(tok)
            elif not empty:
                gap = tok
                # a wide gap ends an item ("resume it:  bonsai task"): the next one goes whole
                # on the next line if it doesn't fit here
                item = item_after(i)
                if len(tok) >= 2 and used + len(tok) + item > limit and item <= room:
                    brk()
            continue
        w = visible_len(tok)
        if not empty and strip_ansi(tok) == SEP and used + len(gap) + w <= limit:
            # an item ends here; if the next one doesn't fit on this line, it starts the next
            item = item_after(i)
            after = len(tokens[i + 1]) if i + 1 < len(tokens) and tokens[i + 1].startswith(" ") else 0
            # (but not after a word or two: "profile bonsai · fast has a 48K window …" is a sentence)
            if used + len(gap) + w + after + item > limit and item <= room and used > limit // 2:
                put(tok)
                brk()
                continue
        if not empty and used + len(gap) + w > limit:
            brk()
        put(tok)
    if not empty:
        out.append(cur.rstrip())
    return out


# --------------------------------------------------------------------------
# Symbols

OK = "✓"
FAIL = "✗"
WARN = "!"
DOT = "·"
BULLET = "•"


def _emit(line: str, stream=None, indent: int | str | None = None, note: bool = False, whole: bool = False) -> None:
    """Print `line`, wrapped to the terminal (see `wrap`) unless it is `whole`, or give it to the live
    view that has the terminal (`Screen`)."""
    if Screen.active is not None:
        Screen.active.message(line, "problem" if stream else "note" if note else "")
        return
    stream = stream or sys.stdout
    try:
        with Spinner.aside():
            print(line if whole else "\n".join(wrap(line, indent=indent)), file=stream, flush=True)
    except BrokenPipeError:     # `bonsai eval list | head`, or `| less` and q: nobody reads on
        # What a command still prints while it ends, and Python's own flush at exit, go nowhere.
        null = os.open(os.devnull, os.O_WRONLY)
        os.dup2(null, stream.fileno())
        os.close(null)
        raise SystemExit(141) from None     # as the shell reports a command that SIGPIPE ended


def say(text: str = "") -> None:
    _emit(text)


def row(text: str) -> None:
    """A row that is laid out for the terminal's real width, where say() stops at 120 columns."""
    _emit(text, whole=True)


def ok(text: str) -> None:
    _emit(f"  {leaf(OK)} {marked(text)}")


def info(text: str) -> None:
    _emit(f"  {muted(BULLET)} {marked(text)}")


def warn(text: str) -> None:
    _emit(f"  {warn_text(WARN)} {marked(text)}", sys.stderr)


def fail(text: str) -> None:
    _emit(f"  {error_text(FAIL)} {marked(text)}", sys.stderr)


def hint(text: str) -> None:
    """A muted note under a message, or on its own."""
    _emit(f"    {marked(text, muted)}", note=True)


def title(text: str) -> None:
    """What the output is about (once, at the top): the command, run or suite."""
    _emit("")
    _emit(f"  {style(text, 'leaf', 'bold')}")


def heading(text: str) -> None:
    """A section, like "Start here" in `bonsai --help`."""
    _emit("")
    _emit(f"  {style(text, 'bold')}")


def rule(left: str = "", right: str = "", color: str = "faint", limit: int | None = None) -> str:
    """A full-width line: `── left ──────── right ──` (`limit`: its columns, if not the terminal's)."""
    w = (width() if limit is None else limit) - 2
    left_part = f"── {left} " if left else "──"
    right_part = f" {right} ──" if right else "──"
    fill = max(2, w - visible_len(left_part) - visible_len(right_part))
    return "  " + style("── ", color) + left + (" " if left else "") + style("─" * fill, color) + (
        (" " + right + style(" ──", color)) if right else style("──", color))


def kv_lines(rows: Sequence[tuple[str, str]], indent: int = 4, limit: int | None = None) -> list[str]:
    """Aligned `label  value` lines, wrapped under the value at `limit` columns."""
    pad = max((len(k) for k, _ in rows), default=0)
    return [line for k, v in rows
            for line in wrap(" " * indent + muted(k.ljust(pad)) + "  " + v, limit, indent + pad + 2)]


def kv(rows: Sequence[tuple[str, str]], indent: int = 4) -> None:
    for line in kv_lines(rows, indent):
        _emit(line)


def kv_items(label: str, items: Sequence[str], pad: int, indent: int = 4,
             empty: str = "nothing") -> list[tuple[str, str]]:
    """kv rows for a list: one row, comma-separated, if it fits the line next to a label
    `pad` wide; otherwise one item per row, the label on the first, so none breaks in two."""
    one = ", ".join(items) or empty
    if len(items) < 2 or indent + max(pad, len(label)) + 2 + visible_len(one) <= width():
        return [(label, one)]
    return [(label, items[0])] + [("", item) for item in items[1:]]


def table(headers: Sequence[str], rows: Iterable[Sequence[str]], align: str = "", indent: int = 2,
          shrink: Sequence[int] = (), keep_start: int = 0, wrap_last: bool = False) -> None:
    """Simple table; `align` holds one of l/r per column (default left).

    If it is wider than the terminal, the columns in `shrink` (in that order) give up width:
    their cells lose their middle, keeping at least `keep_start` characters at the start
    (e.g. a run name's date and time). Whatever still doesn't fit is cut at the end.
    `wrap_last`: the last column holds sentences. They wrap in the room the others leave, or,
    in a narrow terminal, go under their row.
    A row that is a plain string is a heading over the rows after it: printed as it is, it
    takes no part in the column widths."""
    rows = [r if isinstance(r, str) else list(map(str, r)) for r in rows]
    cols = len(headers)
    rows = [r if isinstance(r, str) else r + [""] * (cols - len(r)) for r in rows]
    if wrap_last:
        used = indent + sum(2 + max([visible_len(headers[i])] + [visible_len(r[i]) for r in rows if not isinstance(r, str)])
                            for i in range(cols - 1))
        rows, headers = _wrap_last(rows, headers, width() - used, indent + 2)
    widths = [visible_len(h) for h in headers]
    for r in rows:
        if isinstance(r, str):
            continue
        for i, cell in enumerate(r):
            widths[i] = max(widths[i], visible_len(cell))
    total = indent + sum(widths) + 2 * (cols - 1)
    for col in shrink:
        over = total - width()
        if over <= 0:
            break
        floor = max(visible_len(headers[col]), min(widths[col], max(keep_start + 4, 12)))
        new = max(floor, widths[col] - over)
        if new < widths[col]:
            for r in rows:
                if not isinstance(r, str) and visible_len(r[col]) > new:
                    plain = strip_ansi(r[col])
                    cut = middle(plain, new, keep_start)
                    r[col] = r[col].replace(plain, cut) if plain in r[col] else cut
            total -= widths[col] - new
            widths[col] = new

    def fmt(cells, head=False):
        out = []
        for i, cell in enumerate(cells):
            gap = widths[i] - visible_len(cell)
            a = align[i] if i < len(align) else "l"
            cell = (" " * gap + cell) if a == "r" else (cell + " " * gap)
            out.append(cell)
        line = "  ".join(out).rstrip()
        return clip(" " * indent + (muted(line) if head else line))

    _emit(fmt(headers, head=True))
    for r in rows:
        _emit((" " * indent + r).rstrip() if isinstance(r, str) else fmt(r))


def _wrap_last(rows: list, headers: Sequence[str], room: int, below: int) -> tuple[list, Sequence[str]]:
    """The rows of a table with their last cell on as many lines as it needs."""
    beside = room >= 30
    out: list = []
    for r in rows:
        if isinstance(r, str):
            out.append(r)
            continue
        lines = wrap(r[-1], room if beside else width() - below) if r[-1] else [""]
        if beside:
            out += [[*r[:-1], lines[0]], *([""] * (len(r) - 1) + [line] for line in lines[1:])]
        else:
            out += [[*r[:-1], ""], *("  " + line for line in lines if line)]
    return out, headers if beside else [*headers[:-1], ""]


def confirm(question: str, default: bool = False, assume_yes: bool = False) -> bool:
    if assume_yes:
        return True
    if not sys.stdin.isatty():
        return default
    suffix = "[Y/n]" if default else "[y/N]"
    try:
        with Spinner.aside(), Screen.aside():
            answer = input(f"  {accent('?')} {question} {muted(suffix)} ").strip().lower()
    except EOFError:
        return default
    if not answer:
        return default
    return answer in ("y", "yes")


def ask(question: str, note: str = "") -> str:
    """A line typed by the user, "" if they only pressed Enter. Ask only where someone can answer."""
    try:
        with Spinner.aside(), Screen.aside():
            for line in wrap(f"  {accent('?')} {question}" + (f" {muted(note)}" if note else "")):
                print(line)
            return input(f"    {accent('>')} ").strip()
    except EOFError:
        return ""


# --------------------------------------------------------------------------
# Formatting helpers

SPARKS = "▁▂▃▄▅▆▇█"


def sparkline(values: Sequence[float | None], lo: float | None = None, hi: float | None = None, width: int = 60) -> str:
    """One bar per value, scaled between lo and hi (default: the values' own range).
    More values than `width` are averaged into `width` bars. None, a value that wasn't measured, is a dot."""
    bars = [[v] for v in values]
    if len(bars) > width:
        step = len(bars) / width
        bars = [list(values[int(i * step):max(int((i + 1) * step), int(i * step) + 1)]) for i in range(width)]
    known = [[float(v) for v in bar if v is not None] for bar in bars]
    vals = [sum(bar) / len(bar) if bar else None for bar in known]
    seen = [v for v in vals if v is not None]
    if not seen:
        return DOT * len(vals)
    lo = min(seen) if lo is None else lo
    hi = max(seen) if hi is None else hi
    top, flat = len(SPARKS) - 1, hi - lo < 1e-9
    return "".join(DOT if v is None else SPARKS[3 if flat else max(0, min(top, round((v - lo) / (hi - lo) * top)))]
                   for v in vals)


def duration(seconds: float) -> str:
    seconds = int(max(0, seconds))
    h, rem = divmod(seconds, 3600)
    m, s = divmod(rem, 60)
    if h:
        return f"{h}h{m:02d}m"
    if m:
        return f"{m}m{s:02d}s"
    return f"{s}s"


def clock(when, now=None) -> str:
    """'14:08' today, 'Wed 23:50' on another day."""
    from datetime import datetime
    now = now or datetime.now()
    return f"{when:%H:%M}" if when.date() == now.date() else f"{when:%a %H:%M}"


def clock_span(start, end, now=None) -> str:
    """When something ran: '14:08–14:20', 'Wed 14:08–14:20', or 'Wed 23:50–Thu 00:12'."""
    if start.date() == end.date():
        return f"{clock(start, now)}–{end:%H:%M}"
    return f"{clock(start, now)}–{clock(end, now)}"


def time_limit(minutes: float, now=None) -> str:
    """'12 h, until 19:31' (or 'until Thu 07:31' when that is another day)."""
    from datetime import datetime, timedelta
    now = now or datetime.now()
    end = now + timedelta(minutes=minutes)
    when = f"{end:%H:%M}" if end.date() == now.date() else f"{end:%a %H:%M}"
    return f"{limit_text(minutes)}, until {when}"


def limit_text(minutes: float) -> str:
    """'12 h', or '1h30m' when it isn't whole hours."""
    return f"{minutes / 60:g} h" if minutes >= 60 and minutes % 60 == 0 else duration(minutes * 60)


def tokens(n) -> str:
    n = int(n or 0)
    if n >= 999_950:
        return f"{n / 1_000_000:.1f}M"
    if n >= 1000:
        return f"{n / 1000:.1f}K"
    return str(n)


def ctx(n) -> str:
    """Context sizes the way people say them: 49152 → 48K."""
    n = int(n or 0)
    return f"{n // 1024}K" if n >= 1024 and n % 1024 == 0 else tokens(n)


def gib(n_bytes: float) -> str:
    return f"{n_bytes / 2**30:.1f} GB"


def size(n_bytes: float) -> str:
    """Human-readable size: 812 KB, 34 MB, 7.1 GB."""
    if n_bytes >= 2**30:
        return f"{n_bytes / 2**30:.1f} GB"
    if n_bytes >= 2**20:
        return f"{n_bytes / 2**20:.0f} MB"
    return f"{max(1, round(n_bytes / 2**10))} KB"


def shorten(text: str, limit: int) -> str:
    text = " ".join(str(text).split())
    return text if len(text) <= limit else text[: max(1, limit - 1)] + "…"


def middle(text: str, limit: int, keep_start: int = 0) -> str:
    """Shorten by cutting out the middle: '2026-12-03-1014-pars…single-max'. The start (at
    least `keep_start` characters, e.g. a run's date and time) and the end stay readable."""
    text = str(text)
    if len(text) <= limit:
        return text
    if limit <= 1:
        return "…"[:limit]
    head = max(min(keep_start, limit - 1), limit // 2)
    tail = max(0, limit - 1 - head)
    return text[:head] + "…" + (text[-tail:] if tail else "")


def short_path(path, limit: int) -> str:
    """A path shown under $HOME as ~/…, with its middle cut out if it is longer than `limit`."""
    p = home_path(path)
    if len(p) <= limit:
        return p
    # keep the last folder whole if possible, and as much of the start as fits
    tail = p[p.rstrip("/").rfind("/", 0, len(p) - 1):] if "/" in p else ""
    if tail and len(tail) < limit - 4:
        return p[: limit - len(tail) - 1] + "…" + tail
    return middle(p, limit)


_ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")


def clip(text: str, limit: int | None = None) -> str:
    """Cut a (possibly coloured) line to `limit` visible characters (default: the terminal
    width), ending in '…'. Escape codes are never cut in half."""
    limit = width() if limit is None else limit
    if visible_len(text) <= limit:
        return text
    out, seen, pos, coloured = [], 0, 0, False
    for m in itertools.chain(_ANSI.finditer(text), [None]):
        end = m.start() if m else len(text)
        chunk = text[pos:end]
        if seen + len(chunk) >= limit:
            out.append(chunk[: max(0, limit - 1 - seen)])
            seen = limit
            break
        out.append(chunk)
        seen += len(chunk)
        if m:
            out.append(m.group(0))
            coloured = True
            pos = m.end()
    return "".join(out) + "…" + ("\033[0m" if coloured and COLOR else "")


def fit_list(items: Sequence[str], limit: int, sep: str = ", ") -> str:
    """Join items while they fit in `limit` visible characters; the rest become '+N more'."""
    items = list(items)
    out = ""
    for i, item in enumerate(items):
        candidate = out + (sep if out else "") + item
        rest = len(items) - i - 1
        more = f"{sep}+{rest} more" if rest else ""
        if visible_len(candidate) + len(strip_ansi(more)) > limit:
            left = len(items) - i
            return (out + sep if out else "") + muted(f"+{left} more")
        out = candidate
    return out


def home_path(path) -> str:
    """Show paths under $HOME as ~/…"""
    p = str(path)
    home = os.path.expanduser("~")
    return "~" + p[len(home):] if p == home or p.startswith(home + os.sep) else p


# --------------------------------------------------------------------------
# Spinner / live status line

class Spinner:
    """A live status line at the bottom of the output, and above it the rows in `above`, if any:
    text that isn't finished yet.

    Lines printed through this module while the spinner runs appear above them.
    On a non-TTY nothing animates; `done()`/`fail()` still print a final line. Under a live view
    (`Screen`) nothing animates either: the view shows the active spinner's text.
    """

    FRAMES = "⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏"
    _active: "Spinner | None" = None
    _lock = threading.RLock()

    def __init__(self, text: str, live: bool | None = None):
        self.text = text
        self.detail = ""
        self.above: Sequence[str] = ()
        self._shown: list[str] = []         # the rows in the terminal
        self._frames = itertools.cycle(self.FRAMES)
        self.start = time.monotonic()
        self.live = (TTY and Screen.active is None) if live is None else live
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None

    # -- class helpers
    @classmethod
    @contextmanager
    def aside(cls) -> Iterator[None]:
        """Take the active spinner away while something is printed, and put it back below."""
        sp = cls._active
        if sp is None or not sp.live:
            yield
            return
        with cls._lock:
            # Row by row: clearing the whole screen at once puts it into the scrollback of some terminals.
            sys.stdout.write("\r\033[2K" + "\033[A\033[2K" * sp._rows_above())
            sp._shown = []
            sys.stdout.flush()
            yield
            if sp._thread is not None and not sp._stop.is_set():
                sp._draw()

    # -- lifecycle
    def __enter__(self) -> "Spinner":
        self.begin()
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        if self._thread is not None or Spinner._active is self:
            if exc_type is None:
                self.done()
            else:
                self.stop()

    def begin(self) -> "Spinner":
        Spinner._active = self
        if self.live:
            self._thread = threading.Thread(target=self._run, daemon=True)
            self._thread.start()
        return self

    def update(self, text: str | None = None, detail: str | None = None) -> None:
        if text is not None:
            self.text = text
        if detail is not None:
            self.detail = detail

    @property
    def elapsed(self) -> float:
        return time.monotonic() - self.start

    def set_elapsed(self, seconds: float) -> None:
        """Show this much time as already elapsed (e.g. a session watch attaches to)."""
        self.start = time.monotonic() - max(0.0, seconds)

    def _line(self, frame: str) -> str:
        extra = f" {muted(DOT)} {muted(self.detail)}" if self.detail else ""
        line = f"  {leaf(frame)} {self.text}{extra} {muted(duration(self.elapsed))}"
        cols = shutil.get_terminal_size((100, 24)).columns
        if visible_len(line) >= cols:
            # Keep it on one line; drop colour rather than cut an escape code.
            line = shorten(strip_ansi(line), cols - 2)
        return line

    def _rows_above(self) -> int:
        """How many lines above the cursor are its own. A window that became narrower has wrapped them."""
        cols = max(1, shutil.get_terminal_size().columns)
        return max(0, sum(max(1, -(-visible_len(row) // cols)) for row in self._shown) - 1)

    def _draw(self) -> None:
        size = shutil.get_terminal_size()
        above = list(self.above)[-max(1, size.lines - 2):] if self.above else []
        rows = [clip(row, size.columns) for row in above] + [self._line(next(self._frames))]
        # Drawn over the last ones, not after clearing them: that would flicker. And without wrapping: a row
        # that is too wide after all (emoji) must stay one row. (\033[K after a full row would eat its end.)
        up = self._rows_above()
        out = ("\r" + (f"\033[{up}A" if up else "") + "\033[?7l"
               + "\r\n".join(row + ("\033[K" if visible_len(row) < size.columns else "") for row in rows)
               + "\033[J\033[?7h")
        self._shown = rows
        sys.stdout.write(out)
        sys.stdout.flush()

    def _run(self) -> None:
        while not self._stop.wait(0.1):
            with Spinner._lock:
                if not self._stop.is_set():
                    self._draw()

    def stop(self) -> None:
        self._stop.set()
        if self._thread is not None:
            self._thread.join(timeout=1)
            self._thread = None
        if Spinner._active is self:
            with Spinner.aside():       # it has stopped, so it doesn't come back
                Spinner._active = None

    def done(self, text: str | None = None, show_time: bool = True) -> None:
        self.stop()
        t = f" {muted(duration(self.elapsed))}" if show_time and self.elapsed >= 1 else ""
        _emit(f"  {leaf(OK)} {text or self.text}{t}")

    def failed(self, text: str | None = None) -> None:
        self.stop()
        _emit(f"  {error_text(FAIL)} {marked(text or self.text)}", sys.stderr)


def progress_bar(fraction: float, size: int = 16, role: str = "leaf") -> str:
    fraction = max(0.0, min(1.0, fraction))
    full = int(fraction * size)
    return style("━" * full, role) + faint("─" * (size - full))


# --------------------------------------------------------------------------
# The bonsai

_TREE = [
    "         ▄▄█████▄▄",
    "     ▄▄▄█████████████▄",
    "      ▀▀▀█▀▀██▀▀███▀▀   ▄▄▄",
    "            ▀█▄ ▄  ▄▄███████▄",
    "  ▄▄████▄     ███▀  ▀▀▀▀▀▀",
    " ▀▀▀█████▀▄▄▄██▀",
    "             ██",
    "     ▄▄▄▄▄▄▄▄██▄▄▄▄▄▄▄",
    "      ▀▀███████████▀▀",
]
# Per row: (end column exclusive, colour role) segments.
_TREE_COLORS = [
    [(99, "tree-leaf")],
    [(99, "tree-leaf")],
    [(21, "tree-shade"), (99, "tree-leaf")],
    [(17, "tree-trunk"), (99, "tree-leaf")],
    [(10, "tree-leaf"), (18, "tree-trunk"), (99, "tree-shade")],
    [(10, "tree-shade"), (99, "tree-trunk")],
    [(99, "tree-trunk")],
    [(13, "tree-pot"), (15, "tree-trunk"), (99, "tree-pot")],
    [(99, "tree-pot")],
]
TREE_WIDTH = max(len(r) for r in _TREE)


def tree() -> list[str]:
    out = []
    for row, segs in zip(_TREE, _TREE_COLORS):
        line, start = "", 0
        for end, role in segs:
            piece = row[start:end]
            if piece:
                line += style(piece, role)
            start = end
        out.append(line + " " * (TREE_WIDTH - len(row)))
    return out


def logo_room() -> int:
    """Columns left for text beside the tree; longer lines are cut at the terminal's edge."""
    return max(20, width() - 2 - TREE_WIDTH - 4)


def beside(art: list[str], lines: Sequence[str], room: int) -> list[str]:
    """`lines`, cut to `room` columns, to the right of a picture and centred on it. More than it has rows
    go on below."""
    top = max(0, (len(art) - len(lines)) // 2)
    text = [""] * top + [clip(line, room) for line in lines]
    art = art + [" " * visible_len(art[0])] * (len(text) - len(art))
    text += [""] * (len(art) - len(text))
    return [f"  {row}    {line}".rstrip() for row, line in zip(art, text)]


def beside_tree(lines: Sequence[str]) -> list[str]:
    return beside(tree(), lines, logo_room())


def logo(lines: Sequence[str]) -> None:
    """The tree with `lines` beside it, or `lines` alone in a terminal too narrow for both."""
    fits = max(map(visible_len, lines)) <= logo_room()
    for line in ["", *(beside_tree(lines) if fits else [f"  {line}".rstrip() for line in lines]), ""]:
        _emit(line)


# --------------------------------------------------------------------------
# A view that stays up to date

class Screen:
    """A screen of its own for lines that change in place, as in `less`: afterwards the terminal
    is as it was. While `active` is set, what the rest of this module prints goes to its
    `message` instead (see `_emit`)."""

    active: "Screen | None" = None
    waiting = False         # for an answer: nothing is drawn meanwhile

    def __init__(self) -> None:
        self._rows: list[str] = []
        self._size: tuple = ()
        self.lock = threading.RLock()

    def message(self, line: str, kind: str) -> None:
        """A line that would have been printed. `kind`: "problem" (a warning or an error), "note" (a
        hint, often about the problem before it) or ""."""

    def enter(self) -> None:
        # the cursor hidden, and no wrapping: a row that is too wide after all (emoji) can't push the others down
        sys.stdout.write("\033[?7l\033[?1049h\033[?25l")

    def leave(self) -> None:
        sys.stdout.write("\033[?7h\033[?25h\033[?1049l")
        sys.stdout.flush()

    @classmethod
    @contextmanager
    def aside(cls) -> Iterator[None]:
        """Give the terminal back for a question, below what was said last, and then take it again."""
        screen = cls.active
        if screen is None:
            yield
            return
        with screen.lock:
            screen.waiting, cls.active = True, None
            screen.leave()
        try:
            for line in screen.last_said():
                say(line)
            yield
        finally:
            with screen.lock:
                screen.enter()
                screen._size = ()       # draw every row
                screen.waiting, cls.active = False, screen

    def last_said(self) -> Sequence[str]:
        """The latest lines that message() got: what a question is about."""
        return []

    def draw(self, lines: Sequence[str], whole: bool = True) -> None:
        """`whole=False` writes only the rows that changed."""
        size = shutil.get_terminal_size()
        rows = [clip(line, size.columns - 1) for line in lines][:size.lines]
        if whole or size != self._size:
            # drawn over the last one, not after clearing it: that would flicker
            out = "\033[H" + "\r\n".join(row + "\033[K" for row in rows) + "\033[J"
        else:
            old = self._rows + [""] * (len(rows) - len(self._rows))
            new = rows + [""] * (len(self._rows) - len(rows))
            out = "".join(f"\033[{i};1H{row}\033[K" for i, (row, was) in enumerate(zip(new, old), 1) if row != was)
        self._rows, self._size = rows, size
        if out:
            sys.stdout.write(out)
            sys.stdout.flush()


def live(render: Callable[[], Sequence[str]], every: float = 2.0) -> None:
    """Show `render()`'s lines and keep them up to date until Ctrl-C."""
    lines = render()            # may take a moment, or fail: before the screen changes
    screen = Screen()
    screen.enter()
    try:
        while True:
            screen.draw(lines)
            time.sleep(every)
            lines = render()
    except KeyboardInterrupt:
        pass
    finally:
        screen.leave()
