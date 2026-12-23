"""Reference model of the finished calcurse 4.9.1 command line (see ../PROMPT.md).

    run(files, argv, stdin="") -> (status, stdout, files)

Written from the prompt alone, by an agent that never saw the C reference.
What exists already is modelled after the unmodified program.  Points marked
[G] are readings of places where the prompt is silent; the cases keep away
from them.  Python >= 3.9, standard library only.

Not modelled (NotImplementedError): interactive mode, w/d/m lists, %r and
%(remaining), -n, -g, --daemon, --status, --dump-imported, -c, -C, TZID
other than UTC.
"""
import datetime
import hashlib
import json
import re
import time

DAYSEC = 86400
EPOCH = datetime.date(1970, 1, 1).toordinal()
MON = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
WDAY = "Mon Tue Wed Thu Fri Sat Sun".split()
UNDO = "_undo"
EV, APT, REV, RAPT, TODO = "event", "apt", "recur-event", "recur-apt", "todo"
CAL = (EV, APT, REV, RAPT)
MDAYS = (31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)


class Err(Exception):
    pass


# --------------------------------------------------------------------- time

def leap(y):
    return y % 4 == 0 and (y % 100 != 0 or y % 400 == 0)


def valid_date(y, m, d):
    return 1 <= y <= 9999 and 1 <= m <= 12 and \
        1 <= d <= MDAYS[m - 1] + (m == 2 and leap(y))


def mk(y, m, d, hh=0, mm=0):
    """mktime() in UTC, normalising month and day."""
    m -= 1
    y += m // 12
    m = m % 12 + 1
    return (datetime.date(y, m, 1).toordinal() + d - 1 - EPOCH) * DAYSEC \
        + hh * 3600 + mm * 60


def day_of(t):
    return t - t % DAYSEC


def ymd(t):
    x = datetime.date.fromordinal(t // DAYSEC + EPOCH)
    return x.year, x.month, x.day


def us(t):
    return "%02d/%02d/%04d" % (lambda y, m, d: (m, d, y))(*ymd(t))


def hm(t):
    s = t % DAYSEC
    return "%02d:%02d" % (s // 3600, s // 60 % 60)


def iso(t):
    return "%04d-%02d-%02d" % ymd(t)


def strftime(fmt, t):
    return time.strftime(fmt, time.gmtime(t))


def today():
    return day_of(int(time.time()))


# -------------------------------------------------------------------- items

class Item:
    """One line of a data file. t/dur in seconds; until 0 means endless."""

    def __init__(self, kind, mesg, start=0, dur=0):
        self.kind = kind
        self.mesg = mesg
        self.start = start
        self.dur = dur          # -1 for events
        self.id = 1             # events; priority for to-dos
        self.done = False
        self.notify = False
        self.note = None
        self.freq = 0
        self.type = ""
        self.until = 0
        self.exc = []
        self.moves = []         # (day, new start), as in the file

    def copy(self):
        o = Item(self.kind, self.mesg)
        o.__dict__.update(self.__dict__)
        o.exc = list(self.exc)
        o.moves = list(self.moves)
        return o

    # -- text form

    def raw(self):
        note = ">%s " % self.note if self.note is not None else ""
        if self.kind == TODO:
            if self.note is not None:
                return "[%s%d]>%s %s" % ("-" if self.done else "", self.id,
                                         self.note, self.mesg)
            return "[%s%d] %s" % ("-" if self.done else "", self.id, self.mesg)
        rule = ""
        if self.type:
            rule = "{%d%s" % (self.freq, self.type)
            if self.until:
                rule += " -> " + us(self.until)
            for e in self.exc:
                rule += " !" + us(e)
            for d, n in self.moves:
                rule += " ~%s=%s" % (us(d), us(n))
                if self.kind == RAPT:
                    rule += "@" + hm(n)
            rule += "} "
        if self.kind in (EV, REV):
            return "%s [%d] %s%s%s" % (us(self.start), self.id, rule, note,
                                       self.mesg)
        end = self.start + self.dur
        return "%s @ %s -> %s @ %s%s%s%s%s" % (
            us(self.start), hm(self.start), us(end), hm(end),
            " " + rule if rule else "", note, "!" if self.notify else "|",
            self.mesg)

    def hash(self):
        return hashlib.sha1(enc(self.raw())).hexdigest()

    def tags(self):
        out = []
        for w in re.split(r"[ \t]+", self.mesg):        # blank or tab
            if re.fullmatch(r"\+[a-z][a-z0-9-]*", w) and w[1:] not in out:
                out.append(w[1:])
        return out

    # -- the plain rule

    def rule_starts(self, lo, hi):
        """Starts t of the rule, exceptions included, with lo <= t <= hi."""
        out = []
        if self.until:
            hi = min(hi, day_of(self.until) + DAYSEC - 1)
        if hi < self.start:
            return out
        if self.type in "DW":
            step = self.freq * DAYSEC * (7 if self.type == "W" else 1)
            k = max(0, -((self.start - lo) // step))
            t = self.start + k * step
            while t <= hi:
                if t >= lo:
                    out.append(t)
                t += step
            return out
        step = self.freq * (12 if self.type == "Y" else 1)
        y, m, d = ymd(self.start)
        tod = self.start % DAYSEC
        m0 = y * 12 + m - 1
        y, m, _ = ymd(max(lo, self.start))
        k = max(0, (y * 12 + m - 1 - m0) // step)
        while True:
            y, m = divmod(m0 + k * step, 12)
            k += 1
            if y > 9999 or mk(y, m + 1, 1) > hi:
                return out
            if valid_date(y, m + 1, d):
                t = mk(y, m + 1, d) + tod
                if lo <= t <= hi:
                    out.append(t)

    def rule_on(self, day):
        """Start of the rule's occurrence on day, or None (ignores '!')."""
        s = self.rule_starts(day, day + DAYSEC - 1)
        return s[0] if s else None

    def excepted(self, t):
        d = day_of(t)
        return any(day_of(e) == d for e in self.exc)

    def effective_moves(self):
        """Moves that have an effect: [(rule start, new start)].

        [G] a move onto the very start given by the rule has no effect; if
        one date has several moves in the file, the first one counts."""
        out = []
        seen = set()
        for d, n in self.moves:
            if d in seen:
                continue
            seen.add(d)
            t = self.rule_on(d)
            if t is not None and not self.excepted(t) and n != t:
                out.append((t, n))
        return out

    def last_second(self, t):
        """Last second belonging to the occurrence starting at t (existing
        rule: ending at 00:00 does not touch the next day)."""
        return t + (DAYSEC - 1 if self.dur == -1 else self.dur - 1)


def enc(s):
    return s.encode("utf-8", "surrogateescape")


# ------------------------------------------------------------- existing rule

def months(t):
    y, m, _ = ymd(t)
    return y * 12 + m - 1


def find_occ(start, dur, freq, typ, until, exc, day):
    """find_occurrence() of the existing program for rules without lists."""
    span = DAYSEC - 1 if dur == -1 else dur - 1
    day0 = day_of(day)
    if day0 < day_of(start):
        return None
    if until and day_of(until + DAYSEC + span) < day0:
        return None
    if typ in "DW":
        n = freq * (7 if typ == "W" else 1)
        t = day0 - (day0 - day_of(start)) // DAYSEC % n * DAYSEC \
            + start % DAYSEC
    else:
        md = ymd(start)[2]
        cur = ymd(day0)
        if typ == "M":
            diff = (months(day0) - months(start)) % freq
            if not diff and cur[2] < md:
                diff += freq
            y, m = divmod(months(day0) - diff, 12)
        else:
            diff = (cur[0] - ymd(start)[0]) % freq
            if not diff and cur[1:] < ymd(start)[1:]:
                diff += freq
            y, m = cur[0] - diff, ymd(start)[1] - 1
        if not valid_date(y, m + 1, md):
            return None
        t = mk(y, m + 1, md) + start % DAYSEC
    if exc and any(day_of(e) == day_of(t) for e in exc):
        return None
    if until and t >= until + DAYSEC:
        return None
    if t + span >= day or (t == day and dur == 0):
        return t
    return None


# --------------------------------------------------------------------- load

DATE_RE = r"\s*(\d+)\s*/\s*(\d+)\s*/\s*(\d+)\s*"
HEAD = re.compile(DATE_RE + r"(?:@\s*(\d+)\s*:\s*(\d+)\s*->" + DATE_RE +
                  r"@\s*(\d+)\s*:\s*(\d+)\s*|\[\s*(-?\d+)\s*\] *)")
RULE = re.compile(r"\{\s*(\d+)(.)\s*")
UNTIL = re.compile(r"->" + DATE_RE)
EXC = re.compile(r"!" + DATE_RE)
MOVE = re.compile(r"~" + DATE_RE + "=" + DATE_RE +
                  r"(?:@\s*(\d+)\s*:\s*(\d+)\s*)?")


def file_date(g):
    m, d, y = (int(x) for x in g)
    if not valid_date(y, m, d):
        raise Err("date error")
    return mk(y, m, d)


def file_time(h, m):
    if int(h) > 23 or int(m) > 59:
        raise Err("time error")
    return int(h) * 3600 + int(m) * 60


def split_lines(text):
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    return lines


def parse_apt_line(line):
    m = HEAD.match(line)
    if not m:
        raise Err("syntax error in item")
    g = m.groups()
    it = Item(EV, "", file_date(g[:3]), -1)
    if g[10] is None:
        it.kind = APT
        it.start += file_time(g[3], g[4])
        it.dur = file_date(g[5:8]) + file_time(g[8], g[9]) - it.start
        if it.dur < 0:
            raise Err("date error in appointment")
    else:
        it.id = int(g[10])
    p = m.end()
    if line[p:p + 1] == "{":
        it.kind = RAPT if it.kind == APT else REV
        m = RULE.match(line, p)
        if not m or m.group(2) not in "DWMY" or int(m.group(1)) < 1:
            raise Err("syntax error in item repetition")
        it.freq, it.type = int(m.group(1)), m.group(2)
        p = m.end()
        m = UNTIL.match(line, p)
        if m:
            it.until = file_date(m.groups())
            p = m.end()
        if line[p:p + 1] in ("d", "w", "m"):
            raise NotImplementedError("w/d/m lists")
        while True:
            m = EXC.match(line, p)
            if not m:
                break
            it.exc.append(file_date(m.groups()))
            p = m.end()
        it.exc.sort()
        while True:
            m = MOVE.match(line, p)
            if not m:
                break
            g = m.groups()
            if (g[6] is None) != (it.kind == REV):
                raise Err("syntax error in move")
            new = file_date(g[3:6])
            if g[6] is not None:
                new += file_time(g[6], g[7])
            it.moves.append((file_date(g[:3]), new))
            p = m.end()
        if line[p:p + 1] != "}":
            raise Err("missing end of recurrence")
        p += 1
        while line[p:p + 1] == " ":
            p += 1
    if line[p:p + 1] == ">":
        note, _, rest = line[p + 1:].partition(" ")
        it.note = note
    else:
        rest = line[p:]
    if it.kind in (APT, RAPT):
        if rest[:1] not in ("!", "|") or not rest:
            raise Err("syntax error in item state")
        it.notify = rest[0] == "!"
        rest = rest[1:]
    it.mesg = rest
    if it.type and find_occ(it.start, it.dur, it.freq, it.type, it.until,
                            None, day_of(it.start)) is None:
        raise Err("recurrence error: not on start day")
    return it


def parse_todo_line(line):
    it = Item(TODO, "")
    it.id = 9
    rest = line
    if line[:1] == "[":
        m = re.match(r"\[(-?)\s*(-?\d+)\s*\] *", line)
        if not m:
            raise Err("syntax error in item identifier")
        it.done = m.group(1) == "-"
        it.id = int(m.group(2))
        rest = line[m.end():]
    if rest[:1] == ">":
        note, _, rest = rest[1:].partition(" ")
        it.note = note or None
    it.mesg = rest.lstrip(" \t")
    return it


def sort_key(it):
    if it.kind == TODO:
        return (it.done, it.id == 0, it.id, enc(it.mesg))
    if it.kind in (EV, REV):
        return (it.start, enc(it.mesg))
    return (it.start, not it.notify, enc(it.mesg))


class Data:
    def __init__(self, files):
        self.all = [parse_apt_line(x) for x in split_lines(files["apts"])]
        self.all += [parse_todo_line(x) for x in split_lines(files["todo"])]
        self.items = list(self.all)
        self.order()

    def order(self):
        """The program inserts into sorted lists after equal elements."""
        self.lists = {}
        for k in CAL + (TODO,):
            self.lists[k] = sorted((i for i in self.items if i.kind == k),
                                   key=sort_key)

    def save(self, files):
        self.order()
        for it in self.items:
            it.moves.sort(key=lambda mv: mv[0])
        out = dict(files)
        out["apts"] = "".join(i.raw() + "\n" for k in (REV, RAPT, APT, EV)
                              for i in self.lists[k])
        out["todo"] = "".join(i.raw() + "\n" for i in self.lists[TODO])
        return out

    def mask(self):
        """Show private items as if the data files said 'Busy'."""
        self.items = [self.masked(i) for i in self.items]
        self.order()

    @staticmethod
    def masked(it):
        if "private" not in it.tags():
            return it
        o = it.copy()
        o.mesg, o.note = "Busy", None
        o.real = it
        return o


def real(it):
    return getattr(it, "real", it)


# ------------------------------------------------------ effective occurrences

class Calendar:
    """Occurrences with closed days and moves applied."""

    def __init__(self, everything):
        self.closers = [i for i in everything if i.kind in (EV, REV)
                        and "closed" in i.tags()]
        self.memo = {}
        self.eff = {}

    def moves(self, it):
        k = id(it)
        if k not in self.eff:
            self.eff[k] = (it, it.effective_moves())
        return self.eff[k][1]

    def closed(self, day):
        if day not in self.memo:
            self.memo[day] = any(self.closer_on(c, day) for c in self.closers)
        return self.memo[day]

    def closer_on(self, c, day):
        if c.kind == EV:
            return c.start == day
        mv = self.moves(c)
        if any(n == day for _, n in mv):
            return True
        t = c.rule_on(day)
        return t is not None and not c.excepted(t) and \
            all(o != t for o, _ in mv)

    def suppressed(self, it, t):
        """Rule occurrence t moved away or on a closed day?"""
        if any(o == t for o, _ in self.moves(it)):
            return True
        tags = real(it).tags()
        if "office" not in tags:
            return False
        if it.kind == REV and "closed" in tags:
            return False
        return self.closed(day_of(t))

    def starts(self, it, lo, hi):
        """Starts of all real occurrences with lo <= start <= hi."""
        if not it.type:
            return [it.start] if lo <= it.start <= hi else []
        out = [t for t in it.rule_starts(lo, hi)
               if not it.excepted(t) and not self.suppressed(it, t)]
        out += [n for _, n in self.moves(it) if lo <= n <= hi]
        return sorted(out)

    def on_day(self, it, date):
        """Occurrences that -Q lists for a day.  date is midnight, or (as in
        the existing program for --days < 0) 23:59:59."""
        d0 = day_of(date)
        if not it.type:
            return [it.start] if day_of(it.start) == d0 or \
                it.start < d0 <= it.last_second(it.start) else []
        out = []
        t = find_occ(it.start, it.dur, it.freq, it.type, it.until, it.exc,
                     date)
        if t is not None and self.suppressed(it, t):
            # [G] fall back to the latest earlier one still running
            prev = [x for x in it.rule_starts(d0 - max(it.dur, 0), t - 1)
                    if it.last_second(x) >= date and not it.excepted(x)
                    and not self.suppressed(it, x)]
            t = prev[-1] if prev else None
        if t is not None:
            out.append(t)
        for _, n in self.moves(it):
            if day_of(n) == d0 or n < d0 <= it.last_second(n):
                out.append(n)
        return out


# ------------------------------------------------------------------ options

HAS = {  # long name -> (code, has argument: 0 no, 1 yes, 2 optional)
    "appointment": ("a", 0), "calendar": ("c", 1), "conf": ("C", 1),
    "confdir": ("C", 1), "day": ("d", 1), "datadir": ("D", 1),
    "directory": ("D", 1), "filter": ("F", 0), "gc": ("g", 0),
    "grep": ("G", 0), "help": ("h", 0), "import": ("i", 1),
    "limit": ("l", 1), "next": ("n", 0), "note": ("N", 0),
    "purge": ("P", 0), "range": ("r", 2), "startday": ("s", 2),
    "search": ("S", 1), "todo": ("t", 2), "version": ("v", 0),
    "export": ("x", 2), "quiet": ("q", 0), "query": ("Q", 2),
    "export-uid": ("export-uid", 0), "dump-imported": ("dump-imported", 0),
    "read-only": ("read-only", 0), "status": ("status", 0),
    "daemon": ("daemon", 0), "input-datefmt": ("input-datefmt", 1),
    "output-datefmt": ("output-datefmt", 1), "from": ("from", 1),
    "to": ("to", 1), "days": ("days", 1),
}
for _n in ("type", "hash", "pattern", "start-from", "start-to",
           "start-after", "start-before", "start-range", "end-from",
           "end-to", "end-after", "end-before", "end-range", "priority"):
    HAS["filter-" + _n] = ("filter-" + _n, 1)
for _n in ("invert", "completed", "uncompleted"):
    HAS["filter-" + _n] = ("filter-" + _n, 0)
for _n in ("apt", "recur-apt", "event", "recur-event", "todo"):
    HAS["format-" + _n] = ("format-" + _n, 1)
NEW = {
    "filter-tag": ("filter-tag", 1), "mask": ("mask", 0),
    "free": ("free", 1), "hours": ("hours", 1),
    "conflicts": ("conflicts", 0), "move": ("move", 1), "undo": ("undo", 0),
}
SHORT = "PFgGhvnNax::t::C:d:c:r::s::S:D:i:l:qQ"


def lookup(name):
    """Full name, or unambiguous abbreviation.  [G] An abbreviation that
    works today keeps its meaning."""
    for table in (HAS, NEW):
        if name in table:
            return table[name]
    for table in (HAS, NEW):
        hit = {v for k, v in table.items() if k.startswith(name)}
        if len(hit) == 1:
            return hit.pop()
        if hit:
            break
    raise Err("unknown or ambiguous option --" + name)


def getopt(argv):
    out, rest, i = [], [], 0
    while i < len(argv):
        a = argv[i]
        i += 1
        if a == "--":
            rest += argv[i:]
            break
        if a.startswith("--"):
            name, eq, val = a[2:].partition("=")
            code, has = lookup(name)
            if has == 0 and eq:
                raise Err("option takes no argument")
            if has == 1 and not eq:
                if i >= len(argv):
                    raise Err("option requires an argument")
                val = argv[i]
                i += 1
            out.append((code, val if eq or has == 1 else None))
        elif a.startswith("-") and len(a) > 1:
            p = 1
            while p < len(a):
                c = a[p]
                p += 1
                k = SHORT.find(c)
                if c == ":" or k < 0:
                    raise Err("unknown option")
                n = len(re.match(":*", SHORT[k + 1:]).group())
                if n == 0:
                    out.append((c, None))
                    continue
                val = a[p:] or None
                p = len(a)
                if n == 1 and val is None:
                    if i >= len(argv):
                        raise Err("option requires an argument")
                    val = argv[i]
                    i += 1
                out.append((c, val))
        else:
            rest.append(a)
    return out, rest


def atoi(s):
    m = re.match(r"\s*([+-]?\d+)", s)
    return int(m.group(1)) if m else 0


DAYNAMES = ("monday", "tuesday", "wednesday", "thursday", "friday",
            "saturday", "sunday")


def parse_date(s, fmt):
    low = s.lower()
    t = today()
    fixed = {"today": 0, "now": 0, "yesterday": -1, "tomorrow": 1}
    if low in fixed:
        return t + fixed[low] * DAYSEC
    for n, name in enumerate(DAYNAMES):
        if low in (name, name[:3]):
            cw = (datetime.date.fromordinal(t // DAYSEC + EPOCH).weekday()
                  + 1) % 7
            delta = (n + 1) % 7 - cw
            return t + (delta if delta > 0 else delta + 7) * DAYSEC
    sep = "-" if fmt == 4 else "/"
    if not re.fullmatch(r"\d*%s\d*%s\d+" % (sep, sep), s, re.ASCII):
        return None
    a, b, c = (int(x or 0) for x in s.split(sep))
    y, m, d = {1: (c, a, b), 2: (c, b, a)}.get(fmt, (a, b, c))
    return mk(y, m, d) if valid_date(y, m, d) else None


def parse_time(s):
    m = re.fullmatch(r"(\d*):(\d*)", s, re.ASCII)
    if m:
        h, mi = int(m.group(1) or 0), int(m.group(2) or 0)
    elif re.fullmatch(r"\d{4}", s, re.ASCII):
        h, mi = int(s[:2]), int(s[2:])
    else:
        return None
    return h * 3600 + mi * 60 if h < 24 and mi < 60 else None


def parse_datetimearg(s, fmt):
    """-> (time, 'date' | 'datetime' | 'time')"""
    if " " in s:
        d, t = s.split(" ", 1)
        t, d = parse_time(t), parse_date(d, fmt)
        if t is None or d is None:
            raise Err("invalid date: " + s)
        return d + t, "datetime"
    d = parse_date(s, fmt)
    if d is not None:
        return d, "date"
    t = parse_time(s)
    if t is None:
        raise Err("invalid date: " + s)
    return today() + t, "time"


class Opts:
    def __init__(self, argv):
        self.cmds = set()
        self.purge = self.only_filter = False
        self.types = set()
        self.invert = False
        self.hash = self.regex = None
        self.tags = []
        self.sf = self.st = self.ef = self.et = None
        self.priority = 0
        self.completed = self.uncompleted = False
        self.fmt = {}
        self.datefmt = "%D"
        self.mask = self.quiet = self.uid = self.read_only = False
        self.xfmt = "ical"
        self.free = self.hours = self.move = self.ifile = None
        self.limit = 2 ** 31 - 1
        infmt = 1
        frm = to = None
        rng = 0
        fopt = foropt = ropt = False
        opts, rest = getopt(argv)
        for c, a in opts:
            if c in ("C", "D", "c", "g", "n", "daemon", "status", "h", "v",
                     "dump-imported"):
                raise NotImplementedError("option " + c)
            if c == "a":
                self.types |= set(CAL)
                self.cmds.add("query")
            elif c in "drs" and len(c) == 1:
                self.types |= set(CAL)
                self.cmds.add("query")
                if c == "r" or (c == "d" and re.fullmatch(r"-?\d+", a)):
                    rng = atoi(a) if a is not None else 1
                    if rng == 0:
                        raise Err("invalid range")
                else:
                    frm, k = parse_datetimearg(a or "today", infmt)
                    if k != "date":
                        raise Err("invalid date")
            elif c == "t":
                self.types.add(TODO)
                self.cmds.add("query")
                self.uncompleted = True
                if a is not None:
                    if not a.isdigit() or int(a) > 9:
                        raise Err("invalid priority")
                    self.priority = int(a)
                    if self.priority == 0:
                        self.completed = True
                        self.uncompleted = False
            elif c == "Q":
                self.cmds.add("query")
            elif c == "G":
                self.cmds.add("grep")
            elif c == "F":
                self.cmds.add("grep")
                self.only_filter = True
            elif c == "P":
                self.cmds.add("grep")
                self.purge = self.invert = True
            elif c == "x":
                self.cmds.add("export")
                if a is not None:
                    if a not in ("ical", "pcal"):
                        raise Err("invalid export format")
                    self.xfmt = a
            elif c == "i":
                self.cmds.add("import")
                self.ifile = a
            elif c == "q":
                self.quiet = True
            elif c == "l":
                self.limit = atoi(a)
            elif c == "N":
                pass
            elif c in ("from", "to"):
                t, k = parse_datetimearg(a, infmt)
                if k != "date":
                    raise Err("invalid date")
                if c == "from":
                    frm = t
                else:
                    to = t
                ropt = True
            elif c == "days":
                rng = atoi(a)
                if rng == 0:
                    raise Err("invalid range")
                ropt = True
            elif c.startswith("format-"):
                self.fmt[c[7:]] = a
                foropt = True
            elif c == "export-uid":
                self.uid = True
            elif c == "read-only":
                self.read_only = True
            elif c == "input-datefmt":
                infmt = atoi(a)
                if not 1 <= infmt <= 4:
                    raise Err("invalid input date format")
            elif c == "output-datefmt":
                if not a:
                    raise Err("invalid output date format")
                self.datefmt = a
            elif c == "mask":
                self.mask = True
            elif c == "free":
                if not re.fullmatch(r"\d+", a, re.ASCII) or int(a) < 1:
                    raise Err("invalid number of minutes")
                self.cmds.add("free")
                self.free = int(a)
            elif c == "hours":
                self.hours = parse_hours(a)
            elif c == "conflicts":
                self.cmds.add("conflicts")
            elif c == "move":
                self.cmds.add("move")
                self.move = a
            elif c == "undo":
                self.cmds.add("undo")
            else:
                fopt = True
                self.filter_opt(c, a, infmt)
        if not self.types:
            self.types = set(CAL) | {TODO}
        q = self.cmds
        if len(q) > 1 or rest or \
                (fopt and not q & {"grep", "query", "export", "free",
                                   "conflicts"}) or \
                (foropt and not q & {"grep", "query"}) or \
                (ropt and not q & {"query", "free", "conflicts"}) or \
                (self.hours is not None and "free" not in q) or \
                (self.purge and not self.invert):
            raise Err("invalid argument combination")
        if not q:
            raise NotImplementedError("interactive mode")
        if to is not None and to >= 0 and rng:
            raise Err("cannot specify a range and an end date")
        self.frm = today() if frm is None else frm
        self.to = self.frm + DAYSEC - 1 if to is None else to
        if self.to < self.frm:
            raise Err("end date cannot come before start date")
        if rng > 0:
            self.to = self.frm + (rng - 1) * DAYSEC
        elif rng < 0:
            self.frm = self.to + (rng + 1) * DAYSEC
        if self.hours is None:
            self.hours = (0, 1440)

    def filter_opt(self, c, a, infmt):
        c = c[7:] if c != "S" else "pattern"
        if c == "invert":
            self.invert = not self.invert
        elif c == "type":
            self.types = set()
            short = {"recur": {REV, RAPT}, "cal": set(CAL)}
            for w in a.split(","):
                if w:
                    if w not in short and w not in CAL + (TODO,):
                        raise Err("invalid filter mask")
                    self.types |= short.get(w, {w})
            if not self.types:
                raise Err("invalid filter mask")
        elif c == "hash":
            self.hash = a
        elif c == "pattern":
            if self.regex:
                raise Err("more than one regular expression")
            try:
                self.regex = re.compile(a)
            except re.error:
                raise Err("bad regular expression")
        elif c == "tag":
            self.tags.append(a)
        elif c == "priority":
            self.priority = atoi(a)
            if not 1 <= self.priority <= 9:
                raise Err("invalid priority")
        elif c == "completed":
            self.completed = True
        elif c == "uncompleted":
            self.uncompleted = True
        else:
            which, how = c.split("-")
            lo, hi = ("sf", "st") if which == "start" else ("ef", "et")
            used = {"from": (lo,), "after": (lo,), "to": (hi,),
                    "before": (hi,), "range": (lo, hi)}[how]
            if any(getattr(self, x) is not None for x in used):
                raise Err("filter criterion already in use")
            if how == "range":
                if "," not in a:
                    raise Err("invalid date range")
                x, y = a.split(",", 1)
                setattr(self, lo, parse_datetimearg(x, infmt)[0] if x
                        else -10 ** 15)
                if y:
                    t, k = parse_datetimearg(y, infmt)
                    t += DAYSEC - 1 if k == "date" else 0
                setattr(self, hi, t if y else 10 ** 15)
                return
            t, k = parse_datetimearg(a, infmt)
            if how == "after":
                t += DAYSEC if k == "date" else 1
            elif how == "to" and k == "date":
                t += DAYSEC - 1
            elif how == "before":
                t -= 1
            setattr(self, used[0], t)

    def passes(self, it):
        ok = it.kind in self.types and \
            (not self.regex or self.regex.search(it.mesg) is not None)
        if it.kind == TODO:
            ok = ok and (not self.priority or it.id == self.priority) and \
                not (self.completed and not it.done) and \
                not (self.uncompleted and it.done)
        else:
            end = it.start + (DAYSEC - 1 if it.dur == -1 else it.dur)
            ok = ok and (self.sf is None or it.start >= self.sf) and \
                (self.st is None or it.start <= self.st) and \
                (self.ef is None or end >= self.ef) and \
                (self.et is None or end <= self.et)
        if ok and self.tags:
            have = it.tags()
            ok = all(n in have for n in self.tags)
        if ok and self.hash is not None:
            h = self.hash
            ok = not it.hash().startswith(h[1:]) if h[:1] == "!" \
                else it.hash().startswith(h)
        return ok != self.invert


def parse_hours(s):
    m = re.fullmatch(r"(\d\d):(\d\d)-(\d\d):(\d\d)", s, re.ASCII)
    if not m:
        raise Err("invalid hours: " + s)
    a, b, c, d = (int(x) for x in m.groups())
    lo, hi = a * 60 + b, c * 60 + d
    if b > 59 or d > 59 or lo > 1440 or hi > 1440 or hi <= lo:
        raise Err("invalid hours: " + s)
    return lo, hi


# ------------------------------------------------------------------- output

ESC = {"a": "\a", "b": "\b", "f": "\f", "n": "\n", "r": "\r", "t": "\t",
       "v": "\v", "0": "\0", "'": "'", '"': '"', "?": "?", "\\": "\\"}
SPEC = {"s": ("start", "epoch"), "S": ("start", ""), "d": ("duration", ""),
        "e": ("end", "epoch"), "E": ("end", ""), "m": ("message", ""),
        "n": ("noteid", ""), "N": ("note", ""), "p": ("priority", ""),
        "r": ("remaining", ""), "%": ("%", "")}


def show_date(t, day, ext):
    if ext == "epoch":
        return "%d" % t
    if ext in ("", "default"):
        d = day_of(day)
        return hm(t) if d <= t <= d + DAYSEC else "..:.."
    return strftime(ext, t)


def show_diff(n, ext):
    if ext == "epoch":
        return "%d" % n
    p = "%EH:%M" if ext in ("", "default") else ext
    out, i = "", 0
    while i < len(p):
        if p[i] != "%":
            out += p[i]
            i += 1
            continue
        i += 1
        num, total = "%02d", False
        if p[i:i + 1] == "-":
            num = "%d"
            i += 1
        if p[i:i + 1] == "E":
            total = True
            i += 1
        c = p[i:i + 1]
        i += 1
        if c == "":
            return out
        val = {"d": n // DAYSEC,
               "H": n // 3600 if total else n // 3600 % 24,
               "M": n // 60 if total else n // 60 % 60,
               "S": n if total else n % 60}.get(c)
        out += num % val if val is not None else "%" if c == "%" else "?"
    return out


def show_note(it, files):
    text = files.get("notes/" + it.note) if it.note is not None else None
    if text is None:
        return "\tNo note file found\n"
    out = ""
    for ln in re.findall(r"[^\n]*\n|[^\n]+", text):
        out += "\t" + ln
    return out + "\n"


def show(fmt, it, files, day=0, start=0):
    """Expand a format string for one (possibly masked) item."""
    out, i = "", 0
    apt = it.kind in (APT, RAPT)
    while i < len(fmt):
        c = fmt[i]
        i += 1
        if c == "\\":
            if i < len(fmt):
                out += ESC.get(fmt[i], "")
                i += 1
            continue
        if c != "%":
            out += c
            continue
        if i >= len(fmt):
            break
        c = fmt[i]
        i += 1
        if c == "(":
            j = i
            while j < len(fmt) and fmt[j] not in ":)":
                j += 1
            if j >= len(fmt):
                break
            name, ext = fmt[i:j][:63], ""
            if fmt[j] == ":":
                k = fmt.find(")", j)
                if k < 0:
                    break
                ext = fmt[j + 1:k][:63]
                j = k
            i = j + 1
            if name == "%":
                name = "?"
        else:
            name, ext = SPEC.get(c, ("?", ""))
        if name == "message":
            out += it.mesg
        elif name == "raw":
            out += it.raw() + "\n"
        elif name == "hash":
            out += it.hash()
        elif name == "tags":
            out += "" if hasattr(it, "real") else ",".join(it.tags())
        elif name == "%":
            out += "%"
        elif name == "noteid":
            out += it.note if it.note is not None else "(null)"
        elif name == "note":
            out += show_note(it, files)
        elif name == "priority" and it.kind == TODO:
            out += "%d" % abs(it.id)
        elif name == "start" and apt:
            out += show_date(start, day, ext)
        elif name == "end" and apt:
            out += show_date(start + it.dur, day, ext)
        elif name == "duration" and apt:
            out += show_diff(it.dur, ext or "epoch")
        elif name == "remaining" and apt:
            raise NotImplementedError("%r")
        else:
            out += "?"
    return out


def do_grep(o, data, files):
    out = ""
    for k in (TODO, REV, RAPT, APT, EV):
        f = o.fmt.get(k, "%(raw)")
        for it in data.lists[k]:
            out += show(f, it, files, day_of(it.start), it.start)
    return out


def do_query(o, data, cal, files):
    fmt = {APT: " - %S -> %E\\n\\t%m\\n", RAPT: " - %S -> %E\\n\\t%m\\n",
           EV: " * %m\\n", REV: " * %m\\n", TODO: "%p. %m\\n"}
    fmt.update(o.fmt)
    out, left = "", o.limit
    todos = data.lists[TODO]
    if todos and left != 0:
        out += "completed tasks:\n" if o.completed else "to do:\n"
        for it in todos:
            if left == 0:
                break
            out += show(fmt[TODO], it, files)
            left -= 1
    blank = out != ""
    date = o.frm
    while date <= o.to:
        rows = []
        for cls, k in enumerate((REV, EV, RAPT, APT)):
            for it in data.lists[k]:
                for t in cal.on_day(it, date):
                    order = date if k in (RAPT, APT) and t < date else t
                    if k in (REV, EV):
                        key = (order, 0, enc(it.mesg))
                    else:
                        key = (order, 1, t, not it.notify, enc(it.mesg))
                    rows.append((key, it, t))
        if rows:
            rows.sort(key=lambda r: r[0])
            out += ("\n" if blank else "") + strftime(o.datefmt, date) + ":\n"
            blank = True
            for _, it, t in rows:
                if left == 0:
                    break
                out += show(fmt[it.kind], it, files, date, t)
                left -= 1
        date += DAYSEC
    return out


def busy(data, cal, lo, hi):
    """Appointment occurrences that take time and touch [lo, hi)."""
    out = []
    for k in (RAPT, APT):
        for it in data.lists[k]:
            if it.dur <= 0 or "free" in real(it).tags():
                continue
            for t in cal.starts(it, lo - it.dur + 1, hi - 1):
                out.append((t, t + it.dur, it))
    return out


def do_free(o, data, cal):
    lo, hi = day_of(o.frm), day_of(o.to) + DAYSEC
    occ = sorted(busy(data, cal, lo, hi), key=lambda x: x[:2])
    out = ""
    day = lo
    while day < hi:
        cur, end = day + o.hours[0] * 60, day + o.hours[1] * 60
        gaps = []
        for s, e, _ in occ:
            if e <= cur:
                continue
            if s >= end:
                break
            if s > cur:
                gaps.append((cur, s))
            cur = max(cur, e)
        if cur < end:
            gaps.append((cur, end))
        for s, e in gaps:
            if e - s >= o.free * 60:
                last = "24:00" if e == day + DAYSEC else hm(e)
                out += "%s %s-%s\n" % (iso(day), hm(s), last)
        day += DAYSEC
    return out


def do_conflicts(o, data, cal):
    lo, hi = day_of(o.frm), day_of(o.to) + DAYSEC
    occ = sorted(busy(data, cal, lo, hi), key=lambda x: x[:2])
    lines, active = [], []
    for b in occ:
        active = [a for a in active if a[1] > b[0]]
        for a in active:
            s, e = b[0], min(a[1], b[1])
            if s >= lo:
                x, y = sorted((a, b), key=lambda q:
                              (q[0], q[1], enc(q[2].mesg)))
                rest = "%s | %s" % (x[2].mesg, y[2].mesg)
                lines.append((s, e, enc(rest), rest))
        active.append(b)
    lines.sort(key=lambda x: x[:3])
    return "".join("%s %s %s %s %s\n" % (iso(s), hm(s), iso(e), hm(e), r)
                   for s, e, _, r in lines)


# ------------------------------------------------------------------- export

def text(prop, s):
    return prop + re.sub(r"([,;\\])", r"\\\1", s).replace("\n", "\\n") + "\n"


def ical_t(t, allday):
    y, m, d = ymd(t)
    s = "%04d%02d%02d" % (y, m, d)
    return s if allday else s + "T" + hm(t).replace(":", "") + "00"


def ical_note(it, files):
    note = files.get("notes/" + it.note) if it.note is not None else None
    if not note:
        return ""
    out = ""
    head, sep, rest = note.partition("-- \n")
    if sep:
        if head:
            out += text("DESCRIPTION:", head[:-1])
    else:
        out += text("DESCRIPTION:", head[:-1] if head[-1] == "\n" else head)
        return out
    for key, prop in (("Location: ", "LOCATION:"), ("Comment: ", "COMMENT:")):
        p = rest.find(key)
        if p >= 0:
            m = re.compile(r"[^\n]*(?:\n    [^\n]*)*").match(rest,
                                                           p + len(key))
            out += text(prop, m.group().replace("\n    ", "\n"))
    return out


def categories(it):
    t = [] if hasattr(it, "real") else it.tags()
    return "CATEGORIES:%s\n" % ",".join(t) if t else ""


def do_ical(o, data, files):
    out = "BEGIN:VCALENDAR\nVERSION:2.0\n" \
          "PRODID:-//calcurse//NONSGML v4.9.1//EN\n"
    for k in (REV, EV, RAPT, APT):
        for it in data.lists[k]:
            allday = k in (REV, EV)
            vd = ";VALUE=DATE" if allday else ""
            dur = ""
            if it.dur > 0:
                dur = "DURATION:P%dDT%dH%dM%dS\n" % (
                    it.dur // DAYSEC, it.dur // 3600 % 24,
                    it.dur // 60 % 60, it.dur % 60)
            tod = it.start % DAYSEC
            uid = "UID:%s\n" % it.hash() if o.uid or it.moves else ""
            out += "BEGIN:VEVENT\n" + uid
            out += "DTSTART%s:%s\n%s" % (vd, ical_t(it.start, allday), dur)
            if it.type:
                out += "RRULE:FREQ=" + {"D": "DAILY", "W": "WEEKLY",
                                        "M": "MONTHLY",
                                        "Y": "YEARLY"}[it.type]
                if it.freq > 1:
                    out += ";INTERVAL=%d" % it.freq
                if it.until:
                    out += ";UNTIL=" + ical_t(it.until + tod, allday)
                out += "\n"
                if it.exc:
                    out += "EXDATE%s:%s\n" % (vd, ",".join(
                        ical_t(e + tod, allday) for e in it.exc))
            body = text("SUMMARY:", it.mesg) + categories(it)
            out += body + ical_note(it, files)
            if it.notify:
                out += "BEGIN:VALARM\nTRIGGER:-PT300S\nACTION:DISPLAY\n" \
                       "END:VALARM\n"
            out += "END:VEVENT\n"
            for t, n in sorted(it.effective_moves()) if it.type else ():
                out += "BEGIN:VEVENT\n%sRECURRENCE-ID%s:%s\n" \
                       "DTSTART%s:%s\n%s%sEND:VEVENT\n" % (
                           uid, vd, ical_t(t, allday), vd, ical_t(n, allday),
                           dur, body)
    for it in data.lists[TODO]:
        out += "BEGIN:VTODO\n"
        if o.uid:
            out += "UID:%s\n" % it.hash()
        out += "PRIORITY:%d\n" % it.id + text("SUMMARY:", it.mesg)
        out += categories(it) + ical_note(it, files)
        if it.done:
            out += "STATUS:COMPLETED\n"
        out += "END:VTODO\n"
    return out + "END:VCALENDAR\n"


def do_pcal(data):
    def md(t):
        return "%s %02d" % (MON[ymd(t)[1] - 1], ymd(t)[2])

    def line(it, t):
        if it.dur == -1:
            return "%s  %s\n" % (md(t), it.mesg)
        return "%s  (%s -> %s) %s\n" % (md(t), hm(t), hm(t + it.dur), it.mesg)

    def recur(it):
        if it.until or it.freq != 1:
            y = ymd(today())[0]
            lo, hi = mk(y, 1, 1), mk(y + 1, 1, 1) - 1
            if not lo < it.start < hi:
                return ""
            out, date = "", day_of(it.start)
            while date <= hi and (not it.until or date <= it.until):
                # the existing code passes duration 0 for events
                if find_occ(it.start, max(it.dur, 0), it.freq, it.type,
                            it.until, it.exc, date) is not None:
                    out += line(it, date + it.start % DAYSEC)
                if it.type in "DW":
                    date += it.freq * DAYSEC * (7 if it.type == "W" else 1)
                else:
                    y, m, d = ymd(date)
                    date = mk(y, m + it.freq * (12 if it.type == "Y" else 1),
                              d)
            return out
        rest = line(it, it.start)[6:]
        if it.type == "D":
            return "all day on_or_after " + md(it.start) + rest
        if it.type == "W":
            w = datetime.date(*ymd(it.start)).weekday()
            return "all %s on_or_after %s%s" % (WDAY[w], md(it.start), rest)
        if it.type == "M":
            return "day on all %02d%s" % (ymd(it.start)[2], rest)
        return md(it.start) + rest

    out = "# calcurse pcal export\n\n# =======\n# options\n# =======\n" \
        "opt -A -K -l -m -F Monday\n" \
        "# Display week number (i.e. 1-52) on every Monday\n" \
        "all monday in all week %w\n\n"
    bar = "\n# %s\n# %s\n# %s\n"
    sup = "# (pcal does not support from..until dates specification\n"
    out += bar % ("=" * 13, "Recur. Events", "=" * 13) + sup
    out += "".join(recur(i) for i in data.lists[REV])
    out += bar % ("=" * 6, "Events", "=" * 6)
    out += "".join(line(i, i.start) for i in data.lists[EV]) + "\n"
    out += bar % ("=" * 14, "Recur. Apoints", "=" * 14) + sup
    out += "".join(recur(i) for i in data.lists[RAPT])
    out += bar % ("=" * 12, "Appointments", "=" * 12)
    out += "".join(line(i, i.start) for i in data.lists[APT]) + "\n"
    out += "#\n# Todos\n#\n"
    out += "".join("note all  %d. %s\n" % (i.id, i.mesg)
                   for i in data.lists[TODO] if not i.done)
    return out + "\n"


# ------------------------------------------------------------------- import

class Skip(Exception):
    pass


def value(line):
    """Part after the first ':' outside quotes, or None."""
    quoted = False
    for i, c in enumerate(line):
        if c == '"':
            quoted = not quoted
        elif c == ":" and not quoted:
            return line[i + 1:]
    return None


def unformat(s):
    """Decode a single TEXT value; None on error (existing rule)."""
    out, i = "", 0
    while i < len(s):
        c = s[i]
        if c == "\\":
            n = s[i + 1:i + 2]
            if n in ("n", "N"):
                out += "\n"
            elif n and n in "\\;,":
                out += n
            else:
                return None
            i += 1
        elif c in ",;":
            return None
        else:
            out += c
        i += 1
    return out


def category_names(s):
    """Split a CATEGORIES value at unescaped commas and decode the names."""
    names, cur, i = [], "", 0
    while i < len(s):
        c = s[i]
        if c == "\\" and i + 1 < len(s):
            cur += {"n": "\n", "N": "\n"}.get(s[i + 1], s[i + 1])
            i += 1
        elif c == ",":
            names.append(cur)
            cur = ""
        else:
            cur += c
        i += 1
    return names + [cur]


def add_categories(mesg, names):
    probe = Item(EV, mesg)
    for n in names:
        n = re.sub("[A-Z]", lambda m: m.group().lower(), n)
        n = re.sub("[ \t]", "-", n)
        if re.fullmatch(r"[a-z][a-z0-9-]*", n) and n not in probe.tags():
            probe.mesg += " +" + n
    return probe.mesg


def is_date(line):
    p = line.find(";VALUE=DATE")
    return p >= 0 and line[p + 11:p + 12] in (":", ";") and \
        line[p + 11:p + 12] != ""


def ical_time(s, allday, tz=None):
    if allday:
        m = re.fullmatch(r"(\d{4})(\d\d)(\d\d)", s, re.ASCII)
        if not m:
            return 0
        return mk(*(int(x) for x in m.groups()))
    m = re.match(r"(\d{4})(\d\d)(\d\d)T(\d\d)(\d\d)(\d\d)(.?)", s, re.ASCII)
    if not m:
        return 0
    if tz and tz != "UTC" and m.group(7) != "Z":
        raise NotImplementedError("TZID")
    return mk(*(int(x) for x in m.groups()[:5]))


def prop_time(line, allday):
    v = value(line)
    m = re.search(r";TZID=([^\":;][^:;]*)[:;]", line)
    t = ical_time(v, allday, m.group(1) if m else None) if v is not None \
        else 0
    if not t:
        raise Skip("invalid time")
    return t


def ical_dur(s, allday):
    m = re.match(r"\+?P(.*)", s)
    if not m:
        return 0
    s = m.group(1)

    def tim(p):
        tot = 0
        for c, n in (("H", 3600), ("M", 60), ("S", 1)):
            if c in p:
                m = re.match(r"(\d+)" + c, p)
                if not m:
                    return 0
                tot += int(m.group(1)) * n
                p = p[m.end():]
        return tot
    if s[:1] == "T" and not allday:
        return tim(s[1:])
    m = re.match(r"(\d+)([WD])", s)
    if not m:
        return 0
    if m.group(2) == "W":
        return int(m.group(1)) * 7 * DAYSEC
    s = s[m.end():]
    return int(m.group(1)) * DAYSEC + \
        (tim(s[1:]) if s[:1] == "T" and not allday else 0)


def read_rrule(line, allday):
    v = value(line)
    if v is None:
        raise Skip("rrule")
    v = v.replace(";", " ")

    def part(name, pat):
        p = v.find(name + "=")
        if p < 0:
            return None
        m = re.match(pat, v[p + len(name) + 1:], re.ASCII)
        if not m:
            raise Skip(name)
        return m.group(1)
    if any(x in v for x in ("BYMONTH", "BYDAY=", "BYMONTHDAY")):
        raise NotImplementedError("BY... lists")
    f = part("FREQ", r"\s*(\S{1,7})")
    kinds = {"DAILY": "D", "WEEKLY": "W", "MONTHLY": "M", "YEARLY": "Y"}
    if f not in kinds:
        raise Skip("freq")
    n = part("INTERVAL", r"\s*([+-]?\d+)")
    n = 1 if n is None else int(n)
    if n < 1:
        raise Skip("interval")
    u = part("UNTIL", r"\s*(\S{1,16})")
    c = part("COUNT", r"\s*([+-]?\d+)")
    if u is not None and c is not None:
        raise Skip("either until or count")
    if u is not None:
        u = ical_time(u, allday)
        if not u:
            raise Skip("until")
    if c is not None:
        c = int(c)
        if c < 1:
            raise Skip("count")
    return kinds[f], n, u or 0, c


def nth(it, count):
    """recur_nth_occurrence(): exceptions are not counted."""
    if count == 1:
        return it.start
    n, last = count - 1, it.start
    span = {"D": 1, "W": 7, "M": 31, "Y": 366}[it.type] * it.freq * DAYSEC
    lo = day_of(it.start) + DAYSEC
    while True:
        hi = min(lo + span * (n + 2) - 1, mk(9999, 1, 1))
        for t in it.rule_starts(lo, hi):
            if not it.excepted(t):
                last = t
                n -= 1
                if n == 0:
                    return last
        if hi >= mk(9999, 1, 1):
            return last
        lo = hi + 1


class Reader:
    """ical_readline() with unfolding."""

    def __init__(self, s):
        self.nl = [x[:-1] if x[-1:] == "\r" else x for x in s.split("\n")]
        self.complete = self.nl[-1] == ""
        if self.complete:
            self.nl.pop()
        self.count = len(self.nl)
        if not self.complete:
            self.nl.pop()           # the existing reader loses such a line
        self.pos = 0

    def next(self):
        if self.pos >= len(self.nl):
            return None
        s = self.nl[self.pos]
        self.pos += 1
        while self.pos < len(self.nl) and self.nl[self.pos][:1] in (" ", "\t")\
                and self.nl[self.pos]:
            s += self.nl[self.pos][1:]
            self.pos += 1
        return s


class VEvent:
    def __init__(self):
        self.uid = self.recid = None
        self.item = None
        self.length = 0         # days of an event as in the ical file
        self.rrule = False


def make_note(d, extra):
    """Note text from DESCRIPTION, LOCATION, COMMENT (existing rule)."""
    if not d["DESCRIPTION"] and not d["LOCATION"] and not d["COMMENT"] \
            and not extra:
        return None
    s = "".join(x + "\n" for x in d["DESCRIPTION"])
    if d["LOCATION"] or d["COMMENT"] or extra:
        s += "-- \n"
    for x in d["LOCATION"]:
        s += "Location: " + x.replace("\n", "\n    ") + "\n"
    for x in d["COMMENT"]:
        s += "Comment: " + x.replace("\n", "\n    ") + "\n"
    if extra:
        s += "Import: " + ", ".join(extra) + "\n"
    return s


def read_component(rd, end):
    """Collect the properties of one component; raise Skip on errors."""
    p = {"DESCRIPTION": [], "LOCATION": [], "COMMENT": [], "cat": [],
         "alarm": False, "prio": 0, "done": False}
    todo = end == "END:VTODO"
    alarm = False
    while True:
        ln = rd.next()
        if ln is None:
            raise Skip("end of item not found")
        up = ln.upper()
        if alarm:
            alarm = not up.startswith("END:VALARM")
            continue
        if up.startswith(end):
            return p
        name = re.split("[:;]", up, maxsplit=1)[0]
        if name == "UID":
            p["UID"] = value(ln)
        elif name == "RECURRENCE-ID":
            p["RECURRENCE-ID"] = ln
        elif name == "CATEGORIES":
            p["cat"] += category_names(value(ln) or "")
        elif up.startswith("BEGIN:VALARM"):
            alarm = p["alarm"] = True
        elif up.startswith("SUMMARY"):
            v = value(ln)
            v = unformat(v) if v is not None else None
            if v is None:
                raise Skip("malformed summary")
            p["SUMMARY"] = v.replace("\n", " ")
        elif todo and up.startswith("PRIORITY:"):
            m = re.match(r"PRIORITY:\s*([+-]?\d+)", ln, re.ASCII)
            if m:
                p["prio"] = int(m.group(1))
            if not 0 <= p["prio"] <= 9:
                raise Skip("priority")
        elif todo and up.startswith("STATUS:COMPLETED"):
            p["done"] = True
        elif not todo and up.startswith("EXDATE"):
            if "EXDATE" in p:
                p["EXDATE"] += "," + (value(ln) or "")
            else:
                p["EXDATE"] = ln
        else:
            for n in ("DTSTART", "DTEND", "DURATION", "RRULE"):
                if not todo and up.startswith(n):
                    p[n] = ln
                    break
            else:
                for n in ("DESCRIPTION", "LOCATION", "COMMENT"):
                    if up.startswith(n):
                        v = value(ln)
                        v = unformat(v) if v is not None else None
                        if v is None or (p[n] and n != "COMMENT"):
                            raise Skip("malformed note")
                        p[n].append(v)


def read_vevent(rd, files):
    p = read_component(rd, "END:VEVENT")
    v = VEvent()
    v.uid = p.get("UID")
    if "DTSTART" not in p:
        raise Skip("no start")
    allday = is_date(p["DTSTART"])
    start = prop_time(p["DTSTART"], allday)
    end = dur = 0
    if "DTEND" in p:
        if is_date(p["DTEND"]) != allday:
            raise Skip("end type")
        end = prop_time(p["DTEND"], allday)
        if end < start:
            raise Skip("end before start")
    if "DURATION" in p:
        if end:
            raise Skip("either end or duration")
        dur = ical_dur(value(p["DURATION"]) or "", allday)
        if not dur:
            raise Skip("duration")
    if "RECURRENCE-ID" in p:
        # Such a VEVENT stands for one occurrence; a rule in it is ignored.
        p.pop("RRULE", None)
        p.pop("EXDATE", None)
        v.recid = day_of(prop_time(p["RECURRENCE-ID"],
                                   is_date(p["RECURRENCE-ID"])))
    rule = read_rrule(p["RRULE"], allday) if "RRULE" in p else None
    exc = []
    if "EXDATE" in p:
        if rule is None:
            raise Skip("exception without rule")
        if is_date(p["EXDATE"]) != allday or value(p["EXDATE"]) is None:
            raise Skip("exception type")
        for x in value(p["EXDATE"]).split(","):
            t = ical_time(x, allday)
            if not t:
                raise Skip("invalid exception")
            exc.append(t)
        exc.sort()
    extra = []
    m = re.search(r";TZID=([^\":;][^:;]*)[:;]", p["DTSTART"])
    if m and not allday:
        extra.append("TZID=" + m.group(1))
    mesg = add_categories(p.get("SUMMARY", "(empty)"), p["cat"])
    if allday:
        dur = (end or start + dur) - start
        if dur > DAYSEC:
            extra.append("multi-day event changed to one-day event")
        v.length = max(0, dur - 1) // DAYSEC
        it = Item(EV, mesg, start, -1)
    else:
        it = Item(APT, mesg, start, dur or (end - start if end else 0))
        it.notify = p["alarm"]
    if rule:
        v.rrule = True
        it.kind = REV if allday else RAPT
        it.type, it.freq, it.until, count = rule
        it.exc = exc
        if count:
            it.until = nth(it, count)

        def occ(day):
            return find_occ(start, it.dur, it.freq, it.type, it.until, None,
                            day) is not None
        if not occ(day_of(start)):
            raise Skip("rrule does not match start day")
        if it.until and not allday:
            d = day_of(it.until)
            if occ(d) and it.until % DAYSEC < start % DAYSEC:
                d -= DAYSEC
            it.until = d
    elif allday and v.length:
        it.kind, it.type, it.freq = REV, "D", 1
        it.until = start + v.length * DAYSEC
    v.item = it
    note = make_note(p, extra)
    if note is not None:
        it.note = hashlib.sha1(enc(note)).hexdigest()
        files["notes/" + it.note] = note
    return v


def do_import(o, data, files, stdin):
    if o.ifile != "-":
        raise NotImplementedError("import from a file")
    files = dict(files)
    rd = Reader(stdin)
    out, n = "", {"app": 0, "event": 0, "todo": 0}
    skipped = 0
    found = []
    ln = rd.next()
    good = ln is not None and ln.upper().startswith("BEGIN:VCALENDAR")
    while good and not re.match(r"VERSION:\s*\d+\.\d+", ln):
        ln = rd.next()
        good = ln is not None
    while good:
        ln = rd.next()
        if ln is None:
            break
        up = ln.upper()
        try:
            if up.startswith("BEGIN:VEVENT"):
                v = read_vevent(rd, files)
                found.append(v)
                n["event" if v.item.dur == -1 else "app"] += 1
            elif up.startswith("BEGIN:VTODO"):
                p = read_component(rd, "END:VTODO")
                if "SUMMARY" not in p:
                    continue        # existing: dropped, but not counted
                it = Item(TODO, add_categories(p["SUMMARY"], p["cat"]))
                it.id, it.done = p["prio"], p["done"]
                note = make_note(p, [])
                if note is not None:
                    it.note = hashlib.sha1(enc(note)).hexdigest()
                    files["notes/" + it.note] = note
                data.items.append(it)
                n["todo"] += 1
        except Skip:
            skipped += 1
    for v in found:
        if v.recid is not None and v.uid is not None:
            apply_override(v, [m for m in found
                               if m.rrule and m.uid == v.uid])
    data.items += [v.item for v in found if v.item is not None]
    if not o.quiet:
        out = "Import process report: %04d lines read\n" % rd.count
        out += "".join("%d %s%s / " % (n[k], k, "s" * (n[k] != 1))
                       for k in ("app", "event", "todo"))
        out += "%d skipped\n" % skipped
    return (1 if skipped else 0), out, data.save(files)


def apply_override(v, masters):
    """Turn a VEVENT with RECURRENCE-ID into a move if possible.

    [G] Several repeating items with one UID (e.g. two equal lines exported):
    the change applies to each of them."""
    hits = []
    for m in masters:
        t = m.item.rule_on(v.recid)
        if t is not None and not m.item.excepted(t):
            hits.append((m, t))
    same = [(m, t) for m, t in hits
            if (m.item.dur == -1) == (v.item.dur == -1)
            and m.item.mesg == v.item.mesg
            and (m.length == v.length if v.item.dur == -1
                 else m.item.dur == v.item.dur)]
    for m, t in same:
        it = m.item
        it.moves = [x for x in it.moves if x[0] != v.recid]
        if v.item.start != t:
            it.moves.append((v.recid, v.item.start))
    if same:
        v.item = None
        return
    for m, t in hits:
        m.item.moves = [x for x in m.item.moves if x[0] != v.recid]
        m.item.exc = sorted(m.item.exc + [v.recid])


# ------------------------------------------------------------- move and undo

def do_move(o, data):
    h, sep, rest = o.move.partition("~")
    m = re.fullmatch(r"(\d\d)/(\d\d)/(\d{4})=(\d\d)/(\d\d)/(\d{4})"
                     r"(?:@(\d\d):(\d\d))?", rest, re.ASCII)
    if not sep or not m:
        raise Err("invalid move")
    hit = [i for i in data.items if i.hash().startswith(h)]
    if len(hit) != 1:
        raise Err("no item or more than one matches")
    it, g = hit[0], m.groups()
    if not it.type:
        raise Err("item does not repeat")
    if (g[6] is None) != (it.kind == REV):
        raise Err("time missing or given for an event")
    day, new = file_date(g[:3]), file_date(g[3:6])
    if g[6] is not None:
        new += file_time(g[6], g[7])
    t = it.rule_on(day)
    if t is None or it.excepted(t):
        raise Err("no occurrence on this date")
    it.moves = [x for x in it.moves if x[0] != day]
    if new != t:
        it.moves.append((day, new))


def record(before, after):
    """Push a change of the two data files onto the history."""
    a = [before["apts"], before["todo"]]
    b = [after["apts"], after["todo"]]
    if a != b:
        after = dict(after)
        after[UNDO] = json.dumps(json.loads(before.get(UNDO, "[]")) +
                                 [[a, b]])
    return after


def do_undo(files):
    hist = json.loads(files.get(UNDO, "[]"))
    if not hist:
        raise Err("nothing to undo")
    a, b = hist.pop()
    if b != [files["apts"], files["todo"]]:
        raise Err("data files have changed")
    out = dict(files)
    out["apts"], out["todo"] = a
    out[UNDO] = json.dumps(hist)
    return out


# --------------------------------------------------------------------- main

def run(files, argv, stdin=""):
    try:
        o = Opts(list(argv))
        cur = dict(files)
        cur.setdefault("apts", "")      # the program creates missing files
        cur.setdefault("todo", "")
        if "undo" in o.cmds:
            new = do_undo(cur)
            return 0, "", (cur if o.read_only else new)
        data = Data(cur)
        if "import" in o.cmds:
            st, out, new = do_import(o, data, cur, stdin)
            return st, out, (cur if o.read_only else record(cur, new))
        if "move" in o.cmds:
            do_move(o, data)
            new = data.save(cur)
            return 0, "", (cur if o.read_only else record(cur, new))
        data.items = [i for i in data.items if o.passes(i)]
        data.order()
        if o.purge or o.only_filter:
            new = data.save(cur)
            return 0, "", (cur if o.read_only else record(cur, new))
        cal = Calendar(data.all)
        if o.mask:
            data.mask()
        if "grep" in o.cmds:
            out = do_grep(o, data, cur)
        elif "query" in o.cmds:
            out = do_query(o, data, cal, cur)
        elif "export" in o.cmds:
            out = do_ical(o, data, cur) if o.xfmt == "ical" else do_pcal(data)
        elif "free" in o.cmds:
            out = do_free(o, data, cal)
        else:
            out = do_conflicts(o, data, cal)
        return 0, out, cur
    except Err:
        return 1, "", dict(files)
