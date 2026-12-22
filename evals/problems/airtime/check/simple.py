"""The planner once more, as simple as possible: it decides every minute separately.

The stored results come from here, and the reference solution has to agree with them
(make_cases.py). Nothing is shared with the reference, and nothing here is fast. The web
pages are missing; their expected content follows from the day views.

    planner = Planner()
    status, answer, revision = planner.request("PUT", "/api/shows/jazz", '{"title": "Jazz"}')
"""
from __future__ import annotations

import copy
import datetime as dt
import json
import re
from urllib.parse import parse_qs, unquote, urlsplit

DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
MINUTE, DAY = dt.timedelta(minutes=1), dt.timedelta(days=1)
KEY = re.compile(r"[a-z0-9-]+")
ONE = {"shows": "show", "slots": "slot", "specials": "special"}
CLASH_YEARS = 2         # both slots' broadcasts are listed for this long after the later one begins


class Refused(Exception):
    def __init__(self, status: int, **fields):
        super().__init__(status)
        self.status, self.answer = status, {"error": "refused", **fields}


def date_of(text) -> dt.date:
    if not isinstance(text, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", text):
        raise Refused(400)
    try:
        return dt.date(int(text[:4]), int(text[5:7]), int(text[8:]))
    except ValueError:
        raise Refused(400) from None


def time_of(text) -> dt.time:
    if not isinstance(text, str) or not re.fullmatch(r"[0-9]{2}:[0-9]{2}", text):
        raise Refused(400)
    try:
        return dt.time(int(text[:2]), int(text[3:]))
    except ValueError:
        raise Refused(400) from None


def moment_of(text) -> dt.datetime:
    if not isinstance(text, str) or text.count("T") != 1:
        raise Refused(400)
    date, time = text.split("T")
    return dt.datetime.combine(date_of(date), time_of(time))


def written(moment: dt.datetime) -> str:
    return moment.strftime("%Y-%m-%dT%H:%M")


def number(value, low: int, high: int) -> None:
    if type(value) is not int or not low <= value <= high:
        raise Refused(400)


# ---- what is on air ----

def starts(slot: dict, end: dt.date) -> list[dt.datetime]:
    """Every start of the slot's broadcasts before `end`, without looking at `skip`."""
    found, weeks, date = [], 0, date_of(slot["from"])
    last = date_of(slot["until"]) if slot["until"] else end
    while date < end and date <= last:
        if DAYS[date.weekday()] == slot["day"]:
            if weeks % slot["every"] == 0:
                found.append(dt.datetime.combine(date, time_of(slot["start"])))
            weeks += 1
        date += DAY
    return found


def on_air(plan: dict, begin: dt.datetime, end: dt.datetime) -> list:
    """For every minute from begin to end, the broadcast on air as (by, show, start), or None."""
    first, last = begin - 3 * DAY, end + 3 * DAY
    claims: dict = {}
    for name, item in plan.items():
        kind, key = name.split(":")
        if kind == "slot":
            on = [(s, 0) for s in starts(item, last.date()) if s.strftime("%Y-%m-%d") not in item["skip"]]
        elif kind == "special":
            on = [(moment_of(item["start"]), item["rank"])]
        else:
            continue
        for start, rank in on:
            for n in range(item["minutes"]):
                minute = start + n * MINUTE
                if first <= minute < last:
                    claims.setdefault(minute, []).append((rank, start, key, name, item["show"]))
    line = []
    minute = first
    while minute < last:
        best = None
        for claim in claims.get(minute, []):
            if best is None or claim[0] > best[0] or claim[0] == best[0] and (
                    claim[1] > best[1] or claim[1] == best[1] and claim[2] < best[2]):
                best = claim
        line.append(best and (best[3], best[4], best[1]))
        minute += MINUTE
    out = list(line)
    for i, on in enumerate(line):
        a = b = i
        while a > 0 and line[a - 1] == on:
            a -= 1
            if i - a > 10:
                break
        while b < len(line) - 1 and line[b + 1] == on:
            b += 1
            if b - i > 10:
                break
        if b - a + 1 < 10:
            out[i] = None
    offset = int((begin - first) / MINUTE)
    return out[offset:offset + int((end - begin) / MINUTE)]


def day(plan: dict, date: dt.date) -> list[dict]:
    begin = dt.datetime.combine(date, dt.time())
    entries: list[dict] = []
    before: object = "nothing yet"
    for n, on in enumerate(on_air(plan, begin, begin + DAY)):
        now, then = written(begin + n * MINUTE), written(begin + (n + 1) * MINUTE)
        if on != before:
            show = plan[f"show:{on[1]}"] if on else None
            entries.append({"start": now, "end": then, "show": on[1] if on else None,
                            "title": show["title"] if show else "Music", "by": on[0] if on else None})
        entries[-1]["end"] = then
        before = on
    return entries


def compare(live: dict, draft: dict, begin: dt.datetime, end: dt.datetime) -> list[dict]:
    out: list[dict] = []
    for n, (a, b) in enumerate(zip(on_air(live, begin, end), on_air(draft, begin, end))):
        a, b = a and a[1], b and b[1]
        if a == b:
            continue
        now, then = written(begin + n * MINUTE), written(begin + (n + 1) * MINUTE)
        if out and out[-1]["end"] == now and (out[-1]["live"], out[-1]["draft"]) == (a, b):
            out[-1]["end"] = then
        else:
            out.append({"start": now, "end": then, "live": a, "draft": b})
    return out


def clash(a: dict, b: dict) -> dt.datetime | None:
    """The first minute both are on air: all minutes of both, for years."""
    end = max(date_of(a["from"]), date_of(b["from"])) + CLASH_YEARS * 365 * DAY
    minutes = [{s + n * MINUTE for s in starts(slot, end) for n in range(slot["minutes"])} for slot in (a, b)]
    both = minutes[0] & minutes[1]
    return min(both) if both else None


def first_clash(plan: dict, slot: dict) -> tuple[dt.datetime, str] | None:
    found = [(clash(slot, other), other["key"]) for name, other in plan.items()
             if name.startswith("slot:") and other["key"] != slot["key"]]
    return min((c for c in found if c[0]), default=None)


def sound(plan: dict) -> bool:
    return all(f"show:{item['show']}" in plan and (name.startswith("special:") or not first_clash(plan, item))
               for name, item in plan.items() if not name.startswith("show:"))


# ---- items ----

def read(plan: dict, kind: str, key: str, body) -> dict:
    if not KEY.fullmatch(key) or not isinstance(body, dict):
        raise Refused(400)
    fields = {"show": {"title": None, "host": ""},
              "slot": {"show": None, "day": None, "start": None, "minutes": None, "from": None, "until": None,
                       "every": 1, "skip": []},
              "special": {"show": None, "start": None, "minutes": None, "rank": 1}}[kind]
    item = {"key": key, **{name: body.get(name, default) for name, default in fields.items()}}
    if kind == "show":
        if not isinstance(item["title"], str) or not isinstance(item["host"], str):
            raise Refused(400)
        item["title"] = item["title"].strip(" ")
        if not 1 <= len(item["title"]) <= 60:
            raise Refused(400)
        return item
    if not isinstance(item["show"], str) or f"show:{item['show']}" not in plan:
        raise Refused(400)
    if kind == "special":
        moment_of(item["start"])
        number(item["minutes"], 10, 1440)
        number(item["rank"], 1, 9)
        return item
    if item["day"] not in DAYS or not isinstance(item["skip"], list):
        raise Refused(400)
    time_of(item["start"])
    number(item["minutes"], 10, 720)
    number(item["every"], 1, 4)
    if item["until"] is not None and date_of(item["until"]) < date_of(item["from"]):
        raise Refused(400)
    for date in [item["from"], *item["skip"]]:
        date_of(date)
    return item


def saved(plan: dict, kind: str, key: str, body) -> dict:
    """The plan with the item saved."""
    item = read(plan, kind, key, body)
    if kind == "slot":
        found = first_clash(plan, item)
        if found:
            raise Refused(409, **{"with": found[1], "at": written(found[0])})
    return {**plan, f"{kind}:{key}": item}


# ---- import ----

def import_line(plan: dict, line: str, period: list) -> dict:
    """The plan after one good line; `period` holds the last good `from` line's dates."""
    words = line.split()
    if words[0] == "show":
        head, colon, rest = line[4:].partition(":")
        if not colon or not rest.startswith(" ") or not line[4:5] == " ":
            raise Refused(400)
        title, slash, host = rest.rpartition(" / ")
        return saved(plan, "show", head.strip(" "), {"title": title if slash else rest, "host": host.strip(" ")
                                                    if slash else ""})
    if words[0] == "from":
        if len(words) not in (2, 4) or len(words) == 4 and words[2] != "until":
            raise Refused(400)
        dates = [words[1], words[3] if len(words) == 4 else None]
        if date_of(dates[0]) and dates[1] and date_of(dates[1]) < date_of(dates[0]):
            raise Refused(400)
        period[:] = dates
        return plan
    if len(words) not in (3, 5) or len(words) == 5 and (words[3] != "every" or not words[4].isdigit()) or not period:
        raise Refused(400)
    wanted = []
    for part in words[0].split(","):
        ends = part.split("-")
        if len(ends) > 2 or any(name not in DAYS for name in ends):
            raise Refused(400)
        wanted.append(ends[0])
        while wanted[-1] != ends[-1]:
            wanted.append(DAYS[(DAYS.index(wanted[-1]) + 1) % 7])
    if words[1].count("-") != 1:
        raise Refused(400)
    start, end = (dt.datetime.combine(dt.date(2026, 1, 1), time_of(text)) for text in words[1].split("-"))
    if end <= start:
        end += DAY
    for name in wanted:
        plan = saved(plan, "slot", f"{words[2]}-{name.lower()}-{words[1][:2]}{words[1][3:5]}", {
            "show": words[2], "day": name, "start": words[1][:5], "minutes": int((end - start) / MINUTE),
            "from": period[0], "until": period[1], "every": int(words[4]) if len(words) == 5 else 1})
    return plan


def imported(plan: dict, text: str) -> tuple[dict, set]:
    """(the plan after the import, the names of the items saved)"""
    errors, period, names = [], [], set()
    for n, line in enumerate(text.split("\n"), 1):
        line = line.strip(" ")
        if not line or line.startswith("#"):
            continue
        try:
            after = import_line(plan, line, period)
        except Refused:
            errors.append({"line": n, "error": "bad"})
            continue
        # Saved again with the same values still counts as saved: `saved` makes a new object.
        names |= {name for name in after if after[name] is not plan.get(name)}
        plan = after
    if errors:
        raise Refused(400, errors=errors)
    return plan, names


# ---- requests ----

class Planner:
    def __init__(self):
        self.plans: list[dict] = [{}]
        self.changed: list[set] = [set()]                   # names of the items each revision changed
        self.drafts: dict[str, dict] = {}                   # key: {"items": {name: item or None}, "base": {…}}

    def request(self, method: str, target: str, body: str = "") -> tuple[int, object, int]:
        before = copy.deepcopy((self.plans, self.changed, self.drafts))
        url = urlsplit(target)
        path = [unquote(part) for part in url.path.split("/")][2:]
        query = {name: values[0] for name, values in parse_qs(url.query, keep_blank_values=True).items()}
        try:
            status, answer = self.answer(method, path, query, body)
        except Refused as refused:
            self.plans, self.changed, self.drafts = before
            status, answer = refused.status, refused.answer
        return status, answer, len(self.plans) - 1

    def change(self, plan: dict, names: set) -> None:
        self.plans.append(plan)
        self.changed.append(names)

    def answer(self, method, path, query, body):
        if path[0] == "undo":
            return self.undo(int(path[1]) if path[1].isdigit() else 0)
        if path[0] == "drafts":
            return self.draft(method, path[1], path[2:], query, body)
        plan = self.plans[-1]
        if "rev" in query:
            if not query["rev"].isdigit() or int(query["rev"]) >= len(self.plans):
                raise Refused(400)
            plan = self.plans[int(query["rev"])]
        status, answer, after, names = on_plan(plan, method, path, body)
        if names is not None:
            self.change(after, names)
        return status, answer

    def undo(self, n: int):
        if not 1 <= n < len(self.plans):
            raise Refused(404)
        self.replace({name: self.plans[n - 1].get(name) for name in self.changed[n]}, self.plans[n])
        return 200, {}

    def replace(self, items: dict, expected: dict) -> None:
        live = self.plans[-1]
        moved = sorted(name for name in items if live.get(name) != expected.get(name))
        if moved:
            raise Refused(409, items=moved)
        plan = overlay(live, items)
        if not sound(plan):
            raise Refused(409, items=[])
        self.change(plan, set(items))

    def draft(self, method, key, rest, query, body):
        if method == "POST" and not rest:
            if not KEY.fullmatch(key):
                raise Refused(400)
            if key in self.drafts:
                raise Refused(409)
            self.drafts[key] = {"items": {}, "base": {}}
            return 200, {}
        if key not in self.drafts:
            raise Refused(404)
        draft, live = self.drafts[key], self.plans[-1]
        if not rest:
            if method == "DELETE":
                del self.drafts[key]
                return 204, None
            return 200, {"key": key, "items": sorted(draft["items"])}
        if rest == ["publish"]:
            self.replace(draft["items"], draft["base"])
            del self.drafts[key]
            return 200, {}
        plan = overlay(live, draft["items"])
        if rest == ["compare"]:
            first, last = (dt.datetime.combine(date_of(query.get(name)), dt.time()) for name in ("from", "to"))
            return 200, compare(live, plan, first, last + DAY)
        status, answer, after, names = on_plan(plan, method, rest, body)
        for name in names or ():
            draft["base"].setdefault(name, live.get(name))
            draft["items"][name] = after.get(name)
        return status, answer


def overlay(plan: dict, items: dict) -> dict:
    return {name: item for name, item in {**plan, **items}.items() if item}


def on_plan(plan: dict, method: str, path: list, body: str) -> tuple[int, object, dict, set]:
    """(status, answer, the plan afterwards, the names of the items changed or None for a mere question)"""
    if path[0] == "import":
        after, names = imported(plan, body)
        return 200, {kind: sum(name.startswith(ONE[kind] + ":") for name in names) for kind in ("shows", "slots")}, after, names
    if path[0] == "day":
        return 200, day(plan, date_of(path[1])), plan, None
    kind = ONE[path[0]]
    if len(path) == 1:
        return 200, sorted((i for name, i in plan.items() if name.startswith(kind + ":")), key=lambda i: i["key"]), plan, None
    name = f"{kind}:{path[1]}"
    if method == "PUT":
        try:
            value = json.loads(body)
        except ValueError:
            raise Refused(400) from None
        after = saved(plan, kind, path[1], value)
        return 200, after[name], after, {name}
    if name not in plan:
        raise Refused(404)
    if method == "GET":
        return 200, plan[name], plan, None
    if kind == "show" and any(item.get("show") == path[1] for item in plan.values()):
        raise Refused(409)
    return 204, None, {other: item for other, item in plan.items() if other != name}, {name}
