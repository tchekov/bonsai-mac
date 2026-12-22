#!/usr/bin/env python3
"""Makes the scenarios in cases/, with the results that simple.py works out.

    make_cases.py                       write cases/*.json
    make_cases.py fuzz REPO [SEED [N]]  compare the planner in REPO with simple.py on random
                                        requests: N rounds of 90, about 5 seconds each

Where a result is easy to get wrong, it is also written here by hand (`hand=`), from the
prompt alone, and has to agree. `Script` also keeps the parts apart: see `keeps_apart`.
"""
from __future__ import annotations

import datetime as dt
import itertools
import json
import random
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.dont_write_bytecode = True
import run  # noqa: E402
import simple  # noqa: E402

DAYS = simple.DAYS


def apart(a: dict, b: dict) -> bool:
    """Do two weekly slots stay at least a minute apart in every week, whatever their dates?"""
    first, second = (DAYS.index(s["day"]) * 1440 + int(s["start"][:2]) * 60 + int(s["start"][3:]) for s in (a, b))
    ahead = (second - first) % 10080
    return ahead > a["minutes"] and 10080 - ahead > b["minutes"]


class Script:
    """One scenario: each step also runs in the simple planner, which gives the expected result."""

    def __init__(self, part: str, name: str):
        self.part, self.name, self.steps, self.planner = part, name, [], simple.Planner()

    def request(self, request: str, value=None, *, text=None, check="", hand=None, status=None, lines=None):
        """`value`: the JSON body. `status`, `hand` and `lines` are expectations written by hand."""
        method, target = request.split(" ", 1)
        assert not broken_draft(self.planner, target), f"{self.part}, {request}: this doesn't have to work"
        before = self.planner.plans[-1], {key: dict(d["items"]) for key, d in self.planner.drafts.items()}
        body = text if text is not None else "" if value is None else json.dumps(value)
        got, answer, rev = self.planner.request(method, target, body)
        step: dict = {"request": request}
        if value is not None:
            step["json"] = value
        if text is not None:
            step["text"] = text
        step["status"] = got
        if status is None:
            assert check or got < 300, f"{self.part}, {request}: {got}"
        else:
            assert got == status, f"{self.part}, {request}: {got}, by hand {status}"
        if hand is not None:
            assert not run.differs(hand, answer), f"{self.part}, {request}: {run.differs(hand, answer)}\n{answer}"
        if isinstance(answer, dict):
            answer = {k: v for k, v in answer.items() if k != "error"}
            if "errors" in answer:
                step["errors"] = [e["line"] for e in answer.pop("errors")]
        if lines is not None:
            assert step["errors"] == lines, f"{request}: {step['errors']}, by hand {lines}"
        if check:
            step["check"] = check
            if answer:
                step["answer"] = self.visible(answer)
            elif answer == []:
                step["answer"] = []
        if self.part in ("history", "combined") and got < 300:
            step["rev"] = rev
        if self.part not in ("shows", "combined") and check and target.split("?")[0].endswith(("/shows", "/slots", "/specials")):
            step["any_order"] = True        # the order of lists is tried once, with the shows
        self.steps.append(step)
        self.keeps_apart(step, answer, before)
        return self

    def visible(self, answer):
        """An empty `skip` belongs to part 5 alone; the other parts don't ask for it."""
        if self.part in ("specials", "combined"):
            return answer
        if isinstance(answer, list):
            return [self.visible(entry) for entry in answer]
        return {k: v for k, v in answer.items() if (k, v) != ("skip", [])}

    def keeps_apart(self, step: dict, answer, before: tuple) -> None:
        """A mistake in one part shall not cost another: what only some parts may contain."""
        old = [before[0], *(simple.overlay(before[0], items) for items in before[1].values())]
        plans = [self.planner.plans[-1], *(simple.overlay(self.planner.plans[-1], d["items"])
                                           for d in self.planner.drafts.values())]
        items = [item for plan in plans for item in plan.values()]
        slots = [item for item in items if "day" in item]
        where = f"{self.part}, {self.name}, {step['request']}"
        if self.part not in ("clashes", "combined"):
            # No clash, not even for a planner that forgets `until`, `every` or the slot's own key, or
            # that lets no broadcast start in the minute another ends (needed once in part 8).
            for plan in plans:
                own = [item for item in plan.values() if "day" in item]
                for a, b in itertools.combinations(own, 2):
                    assert apart(a, b) or {a["key"], b["key"]} in ({"w1", "w2"}, {"w1", "w3"}), f"{where}: {a} and {b}"
            for was, plan in zip(old, plans):
                for name in was.keys() & plan.keys():
                    if name.startswith("slot:") and was[name] != plan[name]:
                        assert not simple.clash(was[name], plan[name]), f"{where}: clashes with its old version"
        if self.part in ("pages", "history", "drafts"):
            late = [s for s in slots if int(s["start"][:2]) * 60 + int(s["start"][3:]) + s["minutes"] > 1440]
            assert not late, f"{where}: past midnight"
        if self.part not in ("specials", "combined"):
            assert not [i for i in items if "rank" in i], f"{where}: a special"
            if "/day/" in step["request"] and isinstance(answer, list):
                for e in answer:
                    length = simple.moment_of(e["end"]) - simple.moment_of(e["start"])
                    assert length > dt.timedelta(minutes=10), f"{where}: a short piece"
        if self.part not in ("slots", "combined"):          # the days on which summer time begins or ends
            for s in slots:
                assert "2027-04-01" <= s["from"] <= "2027-10-20", f"{where}: from {s['from']}"

    # ---- short forms ----

    def show(self, key: str, title: str = "", host: str = "", at: str = "/api"):
        return self.request(f"PUT {at}/shows/{key}", {"title": title or key.title(), "host": host})

    def slot(self, key: str, show: str, day: str, start: str, minutes: int, start_on: str, at: str = "/api", check="", **more):
        return self.request(f"PUT {at}/slots/{key}", {"show": show, "day": day, "start": start, "minutes": minutes,
                                                      "from": start_on, **more}, check=check)

    def day(self, date: str, check: str, brief: str = "", query: str = "", at: str = "/api"):
        """`brief`, by hand: "07:00 news, 07:30 -", the start and show of each entry."""
        self.request(f"GET {at}/day/{date}{query}", check=check)
        if brief:
            got = ", ".join(f"{e['start'][11:]} {e['show'] or '-'}" for e in self.steps[-1]["answer"])
            assert got == brief, f"{self.part}, day {date}: {got}, by hand {brief}"
        return self

    def restart(self):
        self.steps.append({"restart": True})
        return self

    def day_page(self, date: str, check: str, now: str = "", on: str | None = None):
        """`on`, by hand: the start of the row on air, "" for none."""
        plan = self.planner.plans[-1]
        rows = []
        for e in simple.day(plan, simple.date_of(date)):
            host = plan[f"show:{e['show']}"]["host"] if e["show"] else ""
            rows.append([e["start"], [e["start"][11:], e["title"], *([host] if host else [])],
                         bool(now) and e["start"] <= now < e["end"]])
        if on is not None:
            assert "".join(row[0][11:] for row in rows if row[2]) == on, f"{date}, now={now}"
        around = [(simple.date_of(date) + n * simple.DAY).isoformat() for n in (-1, 1)]
        self.steps.append({"day_page": f"/day/{date}" + (f"?now={now}" if now else ""), "rows": rows,
                           "prev": around[0], "next": around[1], "check": check})
        return self

    def shows_page(self, check: str, submit: dict | None = None, status: int = 303):
        step: dict = {"check": check}
        if submit is not None:
            got, _, _ = self.planner.request("PUT", f"/api/shows/{submit['key'].replace(' ', '%20')}",
                                             json.dumps({k: submit[k] for k in ("title", "host")}))
            assert (got == 200) == (status == 303), f"{check}: {got}"
            step.update(submit=submit, status=status)
        shows = simple.on_plan(self.planner.plans[-1], "GET", ["shows"], "")[1]
        step["shows_page"] = {s["key"]: [part for part in (s["title"], s["host"]) if part] for s in shows}
        self.steps.append(step)
        return self

    def data(self) -> dict:
        return {"name": self.name, "steps": self.steps}


# ---- 1. shows ----

def shows():
    s = Script("shows", "items")
    s.request("GET /api/shows", check="an empty plan has no shows", hand=[])
    s.request("PUT /api/shows/morning-tide", {"title": "Morning Tide", "host": "Rana Weiss"}, check="save with a host",
              hand={"key": "morning-tide", "title": "Morning Tide", "host": "Rana Weiss"})
    s.request("PUT /api/shows/attic", {"title": "  Attic  Tapes "}, check="defaults, and spaces at both ends",
              hand={"key": "attic", "title": "Attic  Tapes", "host": ""})
    s.request("PUT /api/shows/b2", {"title": 'Bläser & "Brass" <live> 🎺', "host": "O'Neil / Žižek"},
              check="any characters", hand={"title": 'Bläser & "Brass" <live> 🎺', "host": "O'Neil / Žižek"})
    s.request("GET /api/shows/b2", check="read one show")
    s.request("GET /api/shows", check="all shows, sorted by key")
    s.request("PUT /api/shows/morning-tide", {"title": "Tide Tables"}, check="replacing sets missing fields back",
              hand={"title": "Tide Tables", "host": ""})
    s.request("PUT /api/shows/attic", {"key": "cellar", "title": "Attic Tapes", "host": "Jo", "colour": "red"},
              check="other fields are ignored", hand={"key": "attic", "title": "Attic Tapes", "host": "Jo"})
    s.request("PUT /api/shows/x60", {"title": " " + "x" * 60 + " "}, check="60 characters without the spaces around them")
    s.request("DELETE /api/shows/x60", check="delete", status=204)
    s.request("GET /api/shows/x60", check="a deleted show can't be read", status=404)
    s.request("DELETE /api/shows/x60", check="a deleted show can't be deleted", status=404)
    s.request("GET /api/shows/nobody", check="a show that never existed", status=404)
    s.request("GET /api/shows", check="the shows that are left")
    for name, body in (("no title", {"host": "Jo"}), ("an empty title", {"title": ""}), ("only spaces", {"title": "   "}),
                       ("61 characters", {"title": "y" * 61}), ("a title that is a number", {"title": 7}),
                       ("a title that is null", {"title": None}), ("a host that is a list", {"title": "Ok", "host": ["Jo"]}),
                       ("a host that is null", {"title": "Ok", "host": None}), ("an array", [{"title": "Ok"}]),
                       ("a text", "Ok")):
        s.request("PUT /api/shows/attic", body, check=f"refused: {name}", status=400)
    s.request("PUT /api/shows/attic", text='{"title": "Ok"', check="refused: broken JSON", status=400)
    s.request("PUT /api/shows/attic", text="null", check="refused: null", status=400)
    for name, key in (("capital letters in a key", "Attic"), ("an underscore in a key", "at_tic"),
                      ("a space in a key", "at%20tic"), ("an umlaut in a key", "k%C3%BCche")):
        s.request(f"PUT /api/shows/{key}", {"title": "Ok"}, check=f"refused: {name}", status=400)
    s.request("GET /api/shows", check="refused requests changed nothing")
    yield s

    s = Script("shows", "kept")
    s.show("dune", "Dune Radio").restart()
    s.request("GET /api/shows", check="a new show after a restart", hand=[{"key": "dune", "title": "Dune Radio", "host": ""}])
    s.show("dune", "Dune FM", "Edda").restart()
    s.request("GET /api/shows/dune", check="a replaced show after a restart", hand={"title": "Dune FM", "host": "Edda"})
    s.show("echo").show("fjord").request("DELETE /api/shows/dune").restart()
    s.request("GET /api/shows", check="a deleted show after a restart")
    s.restart()
    s.request("GET /api/shows", check="the same after one more restart")
    s.request("PUT /api/shows/gravel", {"title": "Gravel"}, check="saving goes on after a restart")
    s.request("GET /api/shows", check="all shows at the end")
    yield s

    s = Script("shows", "many")
    names = ["owl", "a1", "zebra", "a", "7up", "a-1", "moor", "ab", "a0", "b"]
    for name in names:
        s.show(name)
    s.request("GET /api/shows", check="ten shows, sorted by key")
    s.restart()
    s.request("GET /api/shows", check="ten shows after a restart")
    yield s


# ---- 2. slots and the day ----

def slots():
    good = {"show": "news", "day": "Wed", "start": "09:30", "minutes": 45, "from": "2026-02-02"}
    s = Script("slots", "items")
    s.show("news", "Newsreel").show("folk", "Folk Roots", "Nils")
    s.request("PUT /api/slots/wed", good, check="save with defaults",
              hand={"key": "wed", **good, "until": None, "every": 1})
    s.request("PUT /api/slots/wed", {**good, "until": "2026-02-02", "every": 4}, check="save with every field",
              hand={"until": "2026-02-02", "every": 4})
    s.request("PUT /api/slots/wed", {**good, "until": None}, check="replacing sets missing fields back",
              hand={"until": None, "every": 1})
    for name, change in (("an unknown show", {"show": "nobody"}), ("a show that is null", {"show": None}),
                         ("day in small letters", {"day": "wed"}), ("a full name of the day", {"day": "Wednesday"}),
                         ("24:00", {"start": "24:00"}), ("9:30", {"start": "9:30"}), ("09:60", {"start": "09:60"}),
                         ("9 minutes", {"minutes": 9}), ("721 minutes", {"minutes": 721}), ("12.5 minutes", {"minutes": 12.5}),
                         ("minutes as a text", {"minutes": "45"}), ("a from date that doesn't exist", {"from": "2026-02-29"}),
                         ("a from date of another form", {"from": "2026-2-2"}), ("until before from", {"until": "2026-02-01"}),
                         ("an until date that doesn't exist", {"until": "2026-04-31"}), ("every 0", {"every": 0}),
                         ("every 5", {"every": 5}), ("every as a text", {"every": "2"})):
        s.request("PUT /api/slots/wed", {**good, **change}, check=f"refused: {name}", status=400)
    for field in ("show", "day", "start", "minutes", "from"):
        s.request("PUT /api/slots/wed", {k: v for k, v in good.items() if k != field}, check=f"refused: no {field}", status=400)
    s.slot("eve", "folk", "Fri", "20:00", 720, "2026-02-02", check="the longest")
    s.slot("short", "news", "Tue", "20:00", 10, "2026-02-02", check="the shortest")
    s.request("GET /api/slots", check="all slots; refused requests changed nothing")
    s.request("GET /api/slots/thu", check="a slot that doesn't exist", status=404)
    s.request("DELETE /api/slots/thu", check="deleting a slot that doesn't exist", status=404)
    s.request("DELETE /api/shows/folk", check="a show in use can't be deleted", status=409)
    s.request("GET /api/shows/folk", check="and is still there")
    s.request("DELETE /api/slots/eve", check="delete a slot", status=204)
    s.request("DELETE /api/shows/folk", check="then the show can be deleted", status=204)
    for date in ("2026-02-29", "2026-13-01", "2026-1-05", "today"):
        s.request(f"GET /api/day/{date}", check=f"no day {date}", status=400)
    yield s

    s = Script("slots", "days")
    s.show("news", "Newsreel").show("folk", "Folk Roots", "Nils").show("owls", "Owls & Others").show("chor", "Chorprobe")
    s.day("2026-03-10", "a day without slots", "00:00 -")
    s.slot("noon", "news", "Tue", "12:00", 30, "2026-03-10", until="2026-03-31")
    s.day("2026-03-10", "from is itself the first broadcast", "00:00 -, 12:00 news, 12:30 -")
    s.day("2026-03-03", "nothing before from", "00:00 -")
    s.day("2026-03-31", "until is the last broadcast", "00:00 -, 12:00 news, 12:30 -")
    s.day("2026-04-07", "nothing after until", "00:00 -")
    s.day("2026-03-11", "nothing on another weekday", "00:00 -")
    s.slot("owl", "owls", "Sat", "21:00", 360, "2026-03-11", every=2)
    s.day("2026-03-14", "a broadcast that goes on past midnight", "00:00 -, 21:00 owls")
    s.day("2026-03-15", "the rest of the broadcast of the day before", "00:00 owls, 03:00 -")
    s.day("2026-03-21", "every 2: not in the second week", "00:00 -")
    s.day("2026-03-22", "every 2: and no rest of it", "00:00 -")
    s.day("2026-03-28", "every 2: again in the third week", "00:00 -, 21:00 owls")
    s.day("2026-03-29", "a day on which clocks change", "00:00 owls, 03:00 -")
    s.day("2026-10-24", "every 2: half a year later", "00:00 -, 21:00 owls")
    s.day("2026-10-25", "the other day on which clocks change", "00:00 owls, 03:00 -")
    s.slot("edge", "folk", "Mon", "00:00", 60, "2026-03-16", until="2026-03-16")
    s.slot("edge3", "news", "Mon", "22:00", 120, "2026-03-16", until="2026-03-16")
    s.day("2026-03-16", "from 00:00 and to 24:00", "00:00 folk, 01:00 -, 22:00 news")
    s.day("2026-03-17", "nothing is left over from a broadcast that ends at 24:00", "00:00 -, 12:00 news, 12:30 -")
    s.slot("last", "chor", "Thu", "20:00", 720, "2026-04-02", until="2026-04-09")
    s.day("2026-04-10", "past midnight after until", "00:00 chor, 08:00 -")
    s.day("2026-04-16", "but no broadcast after it", "00:00 -")
    s.slot("never", "chor", "Fri", "10:00", 60, "2026-05-02", until="2026-05-07")
    s.day("2026-05-08", "until before the first such weekday: never", "00:00 -")
    s.show("news", "Newsreel Extra")
    s.day("2026-03-24", "the title is the show's present one")
    s.slot("noon", "folk", "Wed", "13:15", 40, "2026-03-10")
    s.day("2026-03-24", "a replaced slot has left its old day", "00:00 -")
    s.day("2026-03-25", "and is on its new one", "00:00 -, 13:15 folk, 13:55 -")
    s.request("DELETE /api/slots/noon")
    s.day("2026-03-25", "a deleted slot is gone", "00:00 -")
    yield s

    s = Script("slots", "calendar")
    s.show("tern", "Tern Talk").show("wren", "Wren Hour")
    s.slot("a", "tern", "Thu", "22:30", 150, "2027-11-01", every=3)
    s.slot("b", "wren", "Tue", "06:00", 90, "2027-11-01", every=4)
    s.slot("c", "wren", "Sun", "18:00", 480, "2027-11-01")
    for date, name in (("2027-11-04", "every 3: the first"), ("2027-12-16", "every 3: the third"), ("2027-12-17", "the rest of it"),
                       ("2027-12-28", "every 4: at the end of the year"), ("2027-12-31", "New Year's Eve"),
                       ("2028-01-03", "from Sunday to Monday"), ("2028-01-06", "every 3: over the year's end"),
                       ("2028-01-25", "every 4: over the year's end"), ("2028-02-27", "the Sunday before a leap day"),
                       ("2028-02-28", "the day before a leap day"), ("2028-02-29", "a leap day"), ("2028-03-01", "the day after a leap day"),
                       ("2028-03-09", "every 3: after a leap day"), ("2028-03-21", "every 4: after a leap day"),
                       ("2031-05-13", "every 4: years later"), ("2031-05-15", "every 3: years later")):
        s.day(date, name)
    yield s

    rng = random.Random(60)
    for n in range(3):
        s = Script("slots", f"generated {n + 1}")
        for key in ("kelp", "moss", "fern"):
            s.show(key, f"The {key.title()} Show")
        while sum("slots" in step["request"] for step in s.steps) < 8:
            start_on = dt.date(2026, 6, 1) + dt.timedelta(days=rng.randrange(40))
            slot = {"show": rng.choice(["kelp", "moss", "fern"]), "day": rng.choice(DAYS),
                    "start": f"{rng.randrange(24):02d}:{rng.choice(['00', '10', '15', '30', '40'])}",
                    "minutes": rng.choice([20, 30, 50, 60, 120, 270, 720]), "from": start_on.isoformat(),
                    "every": rng.randint(1, 4)}
            if rng.random() < 0.4:
                slot["until"] = (start_on + dt.timedelta(days=rng.randrange(60))).isoformat()
            if all(apart(slot, other) for name, other in s.planner.plans[-1].items() if name.startswith("slot:")):
                s.request(f"PUT /api/slots/s{len(s.steps)}", slot)
        dates = [dt.date(2026, 6, 25) + dt.timedelta(days=i) for i in range(90)]
        rng.shuffle(dates)
        count = 0
        for date in dates:
            entries = simple.day(s.planner.plans[-1], date)
            if count < 5 and len(entries) > 2 and all(
                    simple.moment_of(e["end"]) - simple.moment_of(e["start"]) > dt.timedelta(minutes=10) for e in entries):
                s.day(date.isoformat(), f"the {date.isoformat()}")
                count += 1
        assert count == 5
        yield s


# ---- 3. web pages ----

HARD = 'Fish & "Chips" <b>live</b> &amp; \'more\''


def pages():
    s = Script("pages", "the day")
    s.show("dawn", "Dawn Chorus", "Mia Falk").show("fish", HARD, "</td><td>A & B").show("tea", "Tea  at   Five")
    s.day_page("2027-05-03", "a day without slots")
    s.slot("a", "dawn", "Mon", "06:00", 120, "2027-05-03").slot("b", "fish", "Mon", "08:15", 45, "2027-05-03")
    s.slot("c", "tea", "Mon", "17:00", 60, "2027-05-03").slot("d", "dawn", "Mon", "22:00", 120, "2027-05-03")
    s.day_page("2027-05-03", "rows with start, title and host")
    for now, on, name in (("06:00", "06:00", "in its first minute"), ("07:59", "06:00", "in its last minute"),
                          ("08:00", "08:00", "in the minute of a change"), ("12:34", "09:00", "during music"),
                          ("00:00", "00:00", "at the start of the day"), ("23:59", "22:00", "at the end of the day")):
        s.day_page("2027-05-03", f"on air {name}", now=f"2027-05-03T{now}", on=on)
    s.day_page("2027-05-03", "now on another day marks nothing", now="2027-05-04T07:00", on="")
    s.day_page("2027-05-10", "now a week before marks nothing", now="2027-05-03T07:00", on="")
    s.day_page("2027-05-31", "links at the end of a month")
    s.day_page("2028-02-29", "links around a leap day")
    s.day_page("2027-12-31", "links at the end of a year")
    s.day_page("2028-01-01", "links at the start of a year")
    s.show("dawn", "Dusk Chorus")
    s.day_page("2027-05-03", "the page follows a change")
    yield s

    s = Script("pages", "the shows")
    s.shows_page("the page without shows")
    s.shows_page("save with the form", {"key": "lark", "title": "Lark Rise", "host": "Tom Birk"})
    s.request("GET /api/shows/lark", check="the form saved it like PUT", hand={"title": "Lark Rise", "host": "Tom Birk"})
    s.shows_page("special characters with the form", {"key": "hard", "title": HARD, "host": "Ö & <i>Å</i> + 100 %"})
    s.request("GET /api/shows/hard", check="saved exactly", hand={"title": HARD, "host": "Ö & <i>Å</i> + 100 %"})
    s.shows_page("replace with the form", {"key": "lark", "title": "Lark Fall", "host": ""})
    s.request("GET /api/shows/lark", check="replaced like PUT", hand={"title": "Lark Fall", "host": ""})
    s.shows_page("no title", {"key": "wasp", "title": "", "host": 'Kim "K" <k@x>'}, 400)
    s.shows_page("a bad key", {"key": 'Big "Wasp"', "title": "Wasp & Co", "host": "Kim"}, 400)
    s.shows_page("a title that is too long", {"key": "lark", "title": "<" * 61, "host": "Kim"}, 400)
    s.request("GET /api/shows", check="invalid input saved nothing")
    s.show("api", "Saved by <PUT>", "R&D")
    s.shows_page("shows saved elsewhere are on the page")
    s.request("DELETE /api/shows/api")
    s.shows_page("deleted ones are not")
    yield s


# ---- 4. clashes ----

def clashes():
    def pair(s: Script, name: str, a: dict, b: dict, at: str | None, others: dict | None = None) -> None:
        """Save a, then b: refused with a first clash `at`, or accepted (None)."""
        n = sum("check" in step for step in s.steps)
        first, second = f"one{n}", f"two{n}"
        base = {"show": "any", "from": "2027-04-05", "minutes": 60}
        for slot in (a, b):         # whether `until` itself still counts is a question for part 2
            assert not slot.get("until") or DAYS[simple.date_of(slot["until"]).weekday()] != slot["day"], name
        s.request(f"PUT /api/slots/{first}", {**base, **a})
        s.request(f"PUT /api/slots/{second}", {**base, **b}, check=name, status=409 if at else 200,
                  hand={"with": first, "at": at} if at else None)
        for key in (first, second):         # whatever was saved, the next pair begins without it
            s.request(f"DELETE /api/slots/{key}", status=None if key == first or not at else 404)
            s.steps[-1]["status"] = None

    s = Script("clashes", "by hand")
    s.show("any")
    mon = {"day": "Mon", "start": "10:00"}
    pair(s, "the same time", mon, mon, "2027-04-05T10:00")
    pair(s, "one after the other", mon, {**mon, "start": "11:00"}, None)
    pair(s, "one before the other", mon, {**mon, "start": "09:00"}, None)
    pair(s, "the last minute", mon, {**mon, "start": "10:59"}, "2027-04-05T10:59")
    pair(s, "the first minute", mon, {**mon, "start": "09:01"}, "2027-04-05T10:00")
    pair(s, "one inside the other", {**mon, "minutes": 180}, {**mon, "start": "11:00", "minutes": 10}, "2027-04-05T11:00")
    pair(s, "another weekday", mon, {**mon, "day": "Tue"}, None)
    pair(s, "past midnight into the next day", {**mon, "start": "23:30"}, {"day": "Tue", "start": "00:15"}, "2027-04-06T00:15")
    pair(s, "ends at midnight, begins at midnight", {**mon, "start": "23:00"}, {"day": "Tue", "start": "00:00"}, None)
    pair(s, "from Sunday into Monday", {"day": "Sun", "start": "20:00", "minutes": 720}, {**mon, "start": "07:00"},
         "2027-04-12T07:00")
    pair(s, "the Monday before the first Sunday", {"day": "Sun", "start": "20:00", "minutes": 720},
         {**mon, "start": "07:00", "until": "2027-04-07"}, None)
    pair(s, "every 2 in alternate weeks", {**mon, "every": 2}, {**mon, "every": 2, "from": "2027-04-12"}, None)
    pair(s, "every 2 in the same weeks", {**mon, "every": 2}, {**mon, "every": 2, "from": "2027-04-13"}, "2027-04-19T10:00")
    pair(s, "every 2 and 4 that never meet", {**mon, "every": 2}, {**mon, "every": 4, "from": "2027-04-12"}, None)
    pair(s, "every 3 and 4 meet after nine weeks", {**mon, "every": 3}, {**mon, "every": 4, "from": "2027-04-12"},
         "2027-06-07T10:00")
    pair(s, "every 3 and 4 meet after four weeks", {**mon, "every": 3, "from": "2027-04-12"}, {**mon, "every": 4, "from": "2027-04-05"},
         "2027-05-03T10:00")
    pair(s, "until ends it before they meet", {**mon, "every": 3, "from": "2027-04-12", "until": "2027-05-02"},
         {**mon, "every": 4}, None)
    pair(s, "until a day after they meet", {**mon, "every": 3, "from": "2027-04-12", "until": "2027-05-04"}, {**mon, "every": 4},
         "2027-05-03T10:00")
    pair(s, "one ends before the other begins", {**mon, "until": "2027-06-02"}, {**mon, "from": "2027-06-01"}, None)
    pair(s, "past midnight after until", {**mon, "start": "20:00", "minutes": 720, "until": "2027-04-06"},
         {"day": "Tue", "start": "06:00"}, "2027-04-06T06:00")
    pair(s, "a skipped date makes no difference", {**mon, "skip": ["2027-04-05"]}, {**mon, "until": "2027-04-07"},
         "2027-04-05T10:00")
    yield s

    s = Script("clashes", "several slots")
    s.show("any")
    slot = {"show": "any", "day": "Thu", "start": "15:00", "minutes": 60, "from": "2027-04-08"}
    s.request("PUT /api/slots/m", slot)
    s.request("PUT /api/slots/m", {**slot, "start": "15:30"}, check="a slot doesn't clash with its own old version", status=200)
    s.request("PUT /api/slots/c", {**slot, "start": "17:00", "from": "2027-04-22"})
    s.request("PUT /api/slots/a", {**slot, "start": "18:00", "from": "2027-05-06"})
    s.request("PUT /api/slots/z", {**slot, "start": "16:45", "minutes": 120}, check="several others: the earliest moment",
              status=409, hand={"with": "c", "at": "2027-04-22T17:00"})
    s.request("GET /api/slots/z", check="a refused slot isn't saved", status=404)
    s.request("PUT /api/slots/a", {**slot, "start": "16:00"}, check="a refused change", status=409,
              hand={"with": "m", "at": "2027-04-08T16:00"})
    s.request("GET /api/slots", check="keeps the old version")
    s.request("PUT /api/slots/a", {**slot, "start": "16:00", "minutes": 5}, check="400 goes before 409", status=400)
    s.request("DELETE /api/slots/m")
    s.request("PUT /api/slots/a", {**slot, "start": "15:45"}, check="a deleted slot is no obstacle", status=200)
    s.request("PUT /api/slots/b", {**slot, "start": "15:00"}, check="but the moved one is", status=409,
              hand={"with": "a", "at": "2027-04-08T15:45"})
    yield s

    rng = random.Random(61)
    s = Script("clashes", "generated")
    s.show("any")
    wanted = {"late": 14, "soon": 4, "near": 16}       # clashes after weeks, at once; and none though the times overlap
    while any(wanted.values()):
        a, b = ({"show": "any", "day": rng.choice(DAYS[:2]), "start": f"{rng.randrange(24):02d}:{rng.choice(['00', '20', '45'])}",
                 "minutes": rng.choice([30, 60, 90, 240, 720]), "every": rng.randint(1, 4),
                 "from": (dt.date(2027, 4, 5) + dt.timedelta(days=rng.randrange(60))).isoformat()} for _ in range(2))
        for x in (a, b):
            if rng.random() < 0.4:
                until = simple.date_of(x["from"]) + dt.timedelta(days=rng.randrange(100))
                x["until"] = (until + (DAYS[until.weekday()] == x["day"]) * simple.DAY).isoformat()
        full = [{"until": None, **x} for x in (a, b)]
        at = simple.clash(*full)
        weekly = simple.clash(*({**x, "every": 1, "until": None} for x in full))
        begin = dt.datetime.combine(max(simple.date_of(a["from"]), simple.date_of(b["from"])), dt.time())
        sort = "near" if not at and weekly else "" if not at else "late" if at - begin > dt.timedelta(days=21) else "soon"
        if wanted.get(sort):
            wanted[sort] -= 1
            n = sum(wanted.values())
            pair(s, f"{'every %d' % a['every']} and {b['every']}, pair {n}", a, b, at and simple.written(at))
    yield s


# ---- 5. specials and skipped dates ----

def specials():
    good = {"show": "gala", "start": "2027-06-12T19:00", "minutes": 90}
    s = Script("specials", "items")
    s.show("gala", "Gala Night").show("folk", "Folk Roots")
    s.request("PUT /api/specials/g", good, check="save with the default", hand={"key": "g", **good, "rank": 1})
    s.request("PUT /api/specials/g", {**good, "minutes": 1440, "rank": 9}, check="the longest, with a rank")
    s.request("PUT /api/specials/f", {**good, "show": "folk", "minutes": 10})
    s.request("GET /api/specials", check="all specials")
    for name, change in (("an unknown show", {"show": "nobody"}), ("a start without a time", {"start": "2027-06-12"}),
                         ("a space instead of T", {"start": "2027-06-12 19:00"}),
                         ("24:00", {"start": "2027-06-12T24:00"}), ("9 minutes", {"minutes": 9}), ("1441 minutes", {"minutes": 1441}),
                         ("rank 0", {"rank": 0}), ("rank 10", {"rank": 10}), ("rank 1.5", {"rank": 1.5})):
        s.request("PUT /api/specials/g", {**good, **change}, check=f"refused: {name}", status=400)
    s.request("DELETE /api/shows/folk", check="a show in use can't be deleted", status=409)
    s.request("DELETE /api/specials/f", check="delete", status=204)
    s.request("GET /api/specials/f", check="and it's gone", status=404)
    s.request("DELETE /api/shows/folk", check="then the show can be deleted", status=204)
    slot = {"show": "gala", "day": "Sat", "start": "08:00", "minutes": 60, "from": "2027-06-01"}
    s.request("PUT /api/slots/w", slot, check="skip is empty by default", hand={"skip": []})
    s.request("PUT /api/slots/w", {**slot, "start": "12:00", "skip": ["2027-06-12", "2027-06-13"]}, check="save skip", hand={"skip": ["2027-06-12", "2027-06-13"]})
    for name, skip in (("a date of another form", ["2027-06-12", "13.6.2027"]), ("a text", "2027-06-12"), ("null", None)):
        s.request("PUT /api/slots/w", {**slot, "skip": skip}, check=f"refused: skip is {name}", status=400)
    s.request("GET /api/slots", check="refused values of skip weren't saved")
    yield s

    s = Script("specials", "skipped dates")
    s.show("moth", "Moth Hour").show("iris")
    s.request("PUT /api/slots/n", {"show": "moth", "day": "Fri", "start": "22:00", "minutes": 240, "from": "2027-06-04", "every": 2,
                                   "skip": ["2027-06-18", "2027-07-03"]})
    s.day("2027-06-18", "no broadcast on a skipped date", "00:00 -")
    s.day("2027-06-19", "nor its rest on the next day", "00:00 -")
    s.day("2027-07-02", "skipping doesn't move the others", "00:00 -, 22:00 moth")
    s.day("2027-07-03", "the rest of a broadcast isn't a start", "00:00 moth, 02:00 -")
    yield s

    def plan(name: str) -> Script:
        s = Script("specials", name)
        for key in ("moth", "iris", "reed", "pike"):
            s.show(key, f"{key.title()} Hour")
        s.request("PUT /api/slots/day", {"show": "moth", "day": "Wed", "start": "14:00", "minutes": 120, "from": "2027-06-02"})
        s.request("PUT /api/slots/night", {"show": "iris", "day": "Wed", "start": "22:00", "minutes": 240, "from": "2027-06-02"})
        return s

    def special(s: Script, key: str, show: str, start: str, minutes: int, rank: int = 1) -> Script:
        return s.request(f"PUT /api/specials/{key}", {"show": show, "start": start, "minutes": minutes, "rank": rank})

    s = plan("interruptions")
    special(s, "a", "reed", "2027-06-09T14:30", 30)
    s.day("2027-06-09", "in the middle: it continues afterwards", "00:00 -, 14:00 moth, 14:30 reed, 15:00 moth, 16:00 -, 22:00 iris")
    s.day("2027-06-16", "a week later nothing is interrupted", "00:00 -, 14:00 moth, 16:00 -, 22:00 iris")
    special(s, "b", "pike", "2027-06-16T14:00", 120)
    s.day("2027-06-16", "covered completely", "00:00 -, 14:00 pike, 16:00 -, 22:00 iris")
    special(s, "c", "reed", "2027-06-23T14:09", 60)
    s.day("2027-06-23", "9 minutes before it are Music", "00:00 -, 14:09 reed, 15:09 moth, 16:00 -, 22:00 iris")
    special(s, "c", "reed", "2027-06-23T14:10", 60)
    s.day("2027-06-23", "10 minutes are enough", "00:00 -, 14:00 moth, 14:10 reed, 15:10 moth, 16:00 -, 22:00 iris")
    special(s, "c", "reed", "2027-06-23T14:20", 91)
    s.day("2027-06-23", "9 minutes after it are Music", "00:00 -, 14:00 moth, 14:20 reed, 15:51 -, 22:00 iris")
    special(s, "c", "reed", "2027-06-23T14:20", 30)
    special(s, "d", "pike", "2027-06-23T14:55", 30)
    s.day("2027-06-23", "5 minutes between two specials are Music",
          "00:00 -, 14:00 moth, 14:20 reed, 14:50 -, 14:55 pike, 15:25 moth, 16:00 -, 22:00 iris")
    s.request("DELETE /api/specials/d")
    s.day("2027-06-23", "a deleted special is gone", "00:00 -, 14:00 moth, 14:20 reed, 14:50 moth, 16:00 -, 22:00 iris")
    yield s

    s = plan("specials among themselves")
    special(s, "m", "reed", "2027-06-05T10:00", 120)
    special(s, "a", "pike", "2027-06-05T11:00", 120)
    s.day("2027-06-05", "the same rank: the later start", "00:00 -, 10:00 reed, 11:00 pike, 13:00 -")
    special(s, "m", "reed", "2027-06-05T10:00", 120, 2)
    s.day("2027-06-05", "the higher rank", "00:00 -, 10:00 reed, 12:00 pike, 13:00 -")
    special(s, "a", "pike", "2027-06-05T10:00", 180, 2)
    s.day("2027-06-05", "the same rank and start: the key", "00:00 -, 10:00 pike, 13:00 -")
    special(s, "z", "iris", "2027-06-05T09:55", 20, 3)
    s.day("2027-06-05", "three of them", "00:00 -, 09:55 iris, 10:15 pike, 13:00 -")
    special(s, "z", "iris", "2027-06-05T10:05", 30, 9)
    special(s, "a", "pike", "2027-06-05T10:00", 40, 2)
    s.day("2027-06-05", "short pieces are Music, not the next in line", "00:00 -, 10:05 iris, 10:35 -, 10:40 reed, 12:00 -")
    special(s, "q", "moth", "2027-06-09T14:30", 40, 1)
    special(s, "r", "reed", "2027-06-09T14:45", 20, 1)
    s.day("2027-06-09", "a slot under two specials",
          "00:00 -, 14:00 moth, 14:30 moth, 14:45 reed, 15:05 -, 15:10 moth, 16:00 -, 22:00 iris")
    special(s, "long", "pike", "2027-06-30T12:00", 1440, 1)
    s.day("2027-06-30", "24 hours cover the slots", "00:00 -, 12:00 pike")
    s.day("2027-07-01", "until noon of the next day", "00:00 pike, 12:00 -")
    yield s

    s = plan("around midnight")
    special(s, "a", "reed", "2027-06-09T23:00", 55)
    s.day("2027-06-09", "5 minutes before midnight belong to a longer piece",
          "00:00 -, 14:00 moth, 16:00 -, 22:00 iris, 23:00 reed, 23:55 iris")
    s.day("2027-06-10", "and go on after it", "00:00 iris, 02:00 -")
    special(s, "b", "pike", "2027-06-10T00:04", 60)
    s.day("2027-06-09", "4 minutes more after midnight: 9 are too few",
          "00:00 -, 14:00 moth, 16:00 -, 22:00 iris, 23:00 reed, 23:55 -")
    s.day("2027-06-10", "on neither side of it", "00:00 -, 00:04 pike, 01:04 iris, 02:00 -")
    special(s, "b", "pike", "2027-06-10T00:05", 60)
    s.day("2027-06-09", "10 minutes across midnight are enough",
          "00:00 -, 14:00 moth, 16:00 -, 22:00 iris, 23:00 reed, 23:55 iris")
    s.day("2027-06-10", "on both sides of it", "00:00 iris, 00:05 pike, 01:05 iris, 02:00 -")
    special(s, "c", "moth", "2027-06-19T23:52", 10)
    s.day("2027-06-19", "a short special before midnight", "00:00 -, 23:52 moth")
    s.day("2027-06-20", "and its 2 minutes after it", "00:00 moth, 00:02 -")
    yield s

    rng = random.Random(62)
    s = plan("generated")
    for week in range(12):
        date = dt.date(2027, 7, 7) + dt.timedelta(weeks=week)
        count = rng.randint(2, 4)
        while True:
            chosen = []
            for i in range(count):
                hour = rng.choice([13, 14, 15, 21, 22, 23])
                chosen.append({"show": rng.choice(["moth", "iris", "reed", "pike"]),
                               "start": f"{date.isoformat()}T{hour}:{rng.randrange(0, 60):02d}",
                               "minutes": rng.choice([12, 25, 40, 90, 150]), "rank": rng.randint(1, 3)})
            trial = {**s.planner.plans[-1], **{f"special:w{week}-{i}": {"key": f"w{week}-{i}", **c} for i, c in enumerate(chosen)}}
            entries = simple.day(trial, date)
            if len({e["by"] for e in entries if e["by"]}) >= count + 1 and len(entries) >= 8:
                break
        for i, c in enumerate(chosen):
            s.request(f"PUT /api/specials/w{week}-{i}", c)
        s.day(date.isoformat(), f"{count} specials on {date.isoformat()}")
        if week % 3 == 0:
            s.day((date + simple.DAY).isoformat(), f"the day after {date.isoformat()}")
    yield s


# ---- 6. import ----

IMPORTS = (
    ("shows, days and ranges", """# Spring
show gulls: Gull Watch / Ira Sand
show bells: Bells
from 2027-04-05 until 2027-06-27
Mon-Fri 06:15-07:00 gulls
Sat,Mon 21:30-00:15 bells every 2
""", {"shows": 2, "slots": 7}),
    ("spaces, comments and no line feed at the end", """

   show gulls:   Gull   Watch /  Ira  Sand
      # from 2027-01-01
#show bells: Bells
from    2027-04-05
  Tue    10:00-11:00     gulls     every    3  """, {"shows": 1, "slots": 1}),
    ("the last slash", """show ac: AC / DC / Ira Sand
show plain: Now/Then
show three: a / b / c / d
""", {"shows": 3, "slots": 0}),
    ("ranges around the week's end", """show gulls: Gull Watch
from 2027-04-05
Sat-Tue 08:00-09:00 gulls
Sun-Mon,Wed 12:00-12:30 gulls
Fri,Thu 15:00-15:10 gulls
""", {"shows": 1, "slots": 9}),
    ("several periods", """from 2027-04-05 until 2027-04-30
show gulls: Gull Watch
Mon 08:00-09:00 gulls
from 2027-05-03
Tue 08:00-09:00 gulls
from 2027-06-07 until 2027-06-07
Wed 08:00-09:00 gulls every 4
""", {"shows": 1, "slots": 3}),
    ("up to 12 hours, past midnight", """show gulls: Gull Watch
show night-2: Night
from 2027-04-05
Mon 20:00-08:00 gulls
Wed 23:59-00:09 night-2
Thu 12:00-00:00 gulls
""", {"shows": 2, "slots": 3}),
)

BAD_IMPORTS = (
    ("unknown forms", "show ok: Ok\nhello\nfrom 2027-04-05\nMon 10:00 ok\nMon 10:00-11:00 ok twice\nMon 10:00-11:00\nMon 10:00-11:00 ok", [2, 4, 5, 6]),
    ("comments and empty lines are counted", "\n# one\n\n   \nnonsense\n# two\nmore nonsense\n", [5, 7]),
    ("no from line above", "show ok: Ok\nMon 10:00-11:00 ok\nfrom 2027-04-05\nTue 10:00-11:00 ok", [2]),
    ("a bad from line leaves the last good one", "from 2027-04-05\nfrom 2027-04-5\nMon 10:00-11:00 base\nfrom 2027-05-01 until\nTue 10:00-11:00 base", [2, 4]),
    ("a bad from line and none before it", "from 2027-4-5\nMon 10:00-11:00 base\nfrom 2027-04-05\nTue 10:00-11:00 base", [1, 2]),
    ("until before from", "from 2027-04-05 until 2027-04-04\nfrom 2027-04-05 until 2027-04-05\nMon 10:00-11:00 base", [1]),
    ("an unknown show, also one that comes later", "from 2027-04-05\nMon 10:00-11:00 later\nshow later: Later\nTue 10:00-11:00 later\nWed 10:00-11:00 nobody", [2, 5]),
    ("bad shows and what needs them", "from 2027-04-05\nshow long: " + "x" * 61 + "\nMon 10:00-11:00 long\nshow Big: Big\nshow no title\nshow fine: " + "x" * 60 + " / " + "y" * 61, [2, 3, 4, 5]),
    ("bad days", "from 2027-04-05\nmon 10:00-11:00 base\nMon-Fry 10:00-11:00 base\nMon,,Tue 10:00-11:00 base\nMonday 10:00-11:00 base\nMon-Tue-Wed 10:00-11:00 base", [2, 3, 4, 5, 6]),
    ("bad times", "from 2027-04-05\nMon 24:00-01:00 base\nMon 9:00-10:00 base\nMon 10:60-11:30 base\nMon 10:00-10:09 base\nMon 10:00-10:00 base\nMon 08:00-20:01 base\nMon 08:00-20:00 base", [2, 3, 4, 5, 6, 7]),
    ("bad rhythms", "from 2027-04-05\nMon 10:00-11:00 base every 5\nTue 10:00-11:00 base every 0\nWed 10:00-11:00 base every\nThu 10:00-11:00 base every two\nFri 10:00-11:00 base every 4", [2, 3, 4, 5]),
    ("one bad line at the very end", "show ok: Ok / Me\nfrom 2027-04-05\nMon-Sun 10:00-11:00 ok\nshow base: Changed\nMon", [5]),
)


def imports():
    for name, text, counts in IMPORTS:
        s = Script("import", name)
        s.request("POST /api/import", text=text, check="the numbers saved", hand=counts, status=200)
        s.request("GET /api/shows", check="the shows")
        s.request("GET /api/slots", check="the slots")
        yield s

    s = Script("import", "into a plan")
    s.show("kept", "Kept", "Old").show("gulls", "Old Gulls", "Old")
    s.slot("gulls-mon-0800", "gulls", "Mon", "08:00", 30, "2027-04-05", until="2027-04-11", every=3)
    s.slot("other", "kept", "Mon", "12:00", 30, "2027-04-05")
    s.request("POST /api/import", text="from 2027-04-12\nMon,Tue 08:00-09:00 gulls\nshow gulls: New Gulls\nWed 08:00-09:00 kept\nshow gulls: Newest Gulls\n",
              check="the same show twice counts once", hand={"shows": 1, "slots": 3})
    s.request("GET /api/shows", check="shows are replaced, others stay",
              hand=[{"key": "gulls", "title": "Newest Gulls", "host": ""}, {"key": "kept", "title": "Kept", "host": "Old"}])
    s.request("GET /api/slots", check="slots are replaced, others stay")
    s.request("GET /api/slots/gulls-mon-0800", check="a replaced slot gets the defaults back",
              hand={"minutes": 60, "from": "2027-04-12", "until": None, "every": 1})
    yield s

    s = Script("import", "bad lines")
    s.show("base", "Base").slot("base-sun-0700", "base", "Sun", "07:00", 60, "2027-04-05")
    for name, text, lines in BAD_IMPORTS:
        s.request("POST /api/import", text=text, check=name, status=400, lines=lines)
    s.request("GET /api/shows", check="no show was saved or changed")
    s.request("GET /api/slots", check="no slot was saved")
    yield s


# ---- 7. history ----

def history():
    s = Script("history", "old plans")
    s.request("GET /api/shows", check="the empty plan has revision 0", hand=[])
    s.request("PUT /api/shows/heron", {"title": "Heron", "host": "Lin"}, check="the first change")                      # 1
    s.slot("s1", "heron", "Tue", "09:00", 60, "2027-05-03")                                                           # 2
    s.request("PUT /api/shows/heron", {"title": "Grey Heron"}, check="the third change")                                # 3
    s.slot("s1", "heron", "Tue", "11:00", 60, "2027-05-03")                                                           # 4
    s.request("PUT /api/shows/heron", {"title": "Grey Heron"}, check="saving the same values is a change")              # 5
    s.request("PUT /api/shows/heron", {"title": ""}, check="refused: an empty title", status=400)
    s.request("DELETE /api/shows/stork", check="refused: no such show", status=404)
    s.request("GET /api/shows/heron", check="refused requests are no change")
    s.request("DELETE /api/slots/s1", check="deleting is a change", status=204)                                        # 6
    s.show("stork", "Stork")                                                                                          # 7
    old = [("GET /api/shows?rev=0", "all shows at revision 0"), ("GET /api/shows/heron?rev=1", "a show at revision 1"),
           ("GET /api/shows/heron?rev=3", "a show at revision 3"), ("GET /api/slots/s1?rev=2", "a slot at revision 2"),
           ("GET /api/slots?rev=5", "all slots at revision 5"), ("GET /api/slots?rev=6", "all slots at revision 6"),
           ("GET /api/shows?rev=7", "the present revision"), ("GET /api/day/2027-05-04?rev=1", "a day before the slot"),
           ("GET /api/day/2027-05-04?rev=2", "a day with its first time and title"),
           ("GET /api/day/2027-05-04?rev=3", "a day with the new title"), ("GET /api/day/2027-05-04?rev=4", "a day with the new time"),
           ("GET /api/day/2027-05-04?rev=6", "a day after the slot")]
    for request, name in old:
        s.request(request, check=name, status=200)
    s.request("GET /api/slots/s1?rev=1", check="an item before it existed", status=404)
    s.request("GET /api/slots/s1?rev=6", check="an item after it was deleted", status=404)
    for rev in ("8", "1000", "-1", "x"):
        s.request(f"GET /api/shows?rev={rev}", check=f"no revision {rev}", status=400)
    s.request("GET /api/shows", check="looking back changes nothing")
    s.restart()
    for request, name in old[1::2]:
        s.request(request, check=f"{name}, after a restart", status=200)
    s.show("ibis", "Ibis")                                                                                            # 8
    s.request("GET /api/shows", check="the count goes on after a restart")
    s.request("GET /api/shows?rev=7", check="and the plan before stays")
    yield s

    s = Script("history", "undo")
    s.show("heron", "Heron", "Lin")                                                                                   # 1
    s.show("stork", "Stork")                                                                                          # 2
    s.show("heron", "Grey Heron")                                                                                     # 3
    s.slot("s1", "stork", "Tue", "09:00", 60, "2027-05-03")                                                           # 4
    s.request("POST /api/undo/3", check="undo a replacement", status=200)                                              # 5
    s.request("GET /api/shows", check="the old values are back, the rest is untouched",
              hand=[{"key": "heron", "title": "Heron", "host": "Lin"}, {"key": "stork", "title": "Stork"}])
    s.request("GET /api/slots", check="later changes stay")
    s.request("POST /api/undo/5", check="undo the undo", status=200)                                                   # 6
    s.request("GET /api/shows/heron", check="the new values are back", hand={"title": "Grey Heron", "host": ""})
    s.request("POST /api/undo/4", check="undo a creation", status=200)                                                 # 7
    s.request("GET /api/slots/s1", check="the slot is gone", status=404)
    s.request("POST /api/undo/7", check="undo that", status=200)                                                       # 8
    s.day("2027-05-04", "the slot is on air again", "00:00 -, 09:00 stork, 10:00 -")
    s.request("DELETE /api/slots/s1", check="delete it", status=204)                                                   # 9
    s.restart()
    s.request("POST /api/undo/9", check="undo a deletion, after a restart", status=200)                                # 10
    s.request("GET /api/slots", check="the deleted slot is back")
    s.request("GET /api/slots?rev=9", check="revision 9 stays as it was", hand=[])
    for n in ("0", "11", "500"):
        s.request(f"POST /api/undo/{n}", check=f"no change {n}", status=404)
    s.request("GET /api/shows", check="that was no change")
    yield s

    s = Script("history", "refused undo")
    s.show("heron", "One")                                                                                            # 1
    s.show("heron", "Two")                                                                                            # 2
    s.show("heron", "Three")                                                                                          # 3
    s.request("POST /api/undo/2", check="the item was replaced since", status=409, hand={"items": ["show:heron"]})
    s.request("GET /api/shows/heron", check="and stays as it is", hand={"title": "Three"})
    s.show("heron", "Two")                                                                                            # 4
    s.request("POST /api/undo/2", check="changed and changed back: undo works", status=200)                            # 5
    s.request("GET /api/shows/heron", check="with the values before", hand={"title": "One"})
    s.request("POST /api/undo/2", check="not a second time", status=409, hand={"items": ["show:heron"]})
    s.slot("s1", "heron", "Tue", "09:00", 60, "2027-05-03")                                                           # 6
    s.request("POST /api/undo/1", check="a creation, with the same values now, but in use", status=409, hand={"items": []})
    s.request("DELETE /api/slots/s1")                                                                                 # 7
    s.request("POST /api/undo/6", check="the item was deleted since", status=409, hand={"items": ["slot:s1"]})
    s.request("DELETE /api/shows/heron")                                                                              # 8
    s.request("POST /api/undo/7", check="the show of the slot is gone", status=409, hand={"items": []})
    s.request("GET /api/slots", check="refused undos are no change", hand=[])
    s.request("POST /api/undo/8", check="first the show", status=200)                                                  # 9
    s.request("POST /api/undo/7", check="then the slot", status=200)                                                   # 10
    s.day("2027-05-04", "both are on air again", "00:00 -, 09:00 heron, 10:00 -")
    s.slot("s1", "heron", "Wed", "09:00", 60, "2027-05-03")                                                           # 11
    s.request("POST /api/undo/7", check="a deletion, but the item is there again", status=409, hand={"items": ["slot:s1"]})
    s.restart()
    s.request("POST /api/undo/10", check="refused after a restart too", status=409, hand={"items": ["slot:s1"]})
    s.request("POST /api/undo/11", check="the last change can be undone", status=200)                                  # 12
    s.request("GET /api/slots", check="the slots at the end")
    yield s


# ---- 8. drafts ----

def drafts():
    def rev(s: Script) -> Script:
        """The step before also has to name the live revision."""
        s.steps[-1]["rev"] = len(s.planner.plans) - 1
        return s

    def start(name: str) -> Script:
        s = Script("drafts", name)
        s.show("finch", "Finch").show("raven", "Raven", "Ole").show("swift", "Swift")
        s.slot("m1", "finch", "Mon", "08:00", 60, "2027-05-03").slot("m2", "raven", "Mon", "12:00", 60, "2027-05-03")
        return s

    at = "/api/drafts/summer"
    s = start("apart from the plan")
    s.request(f"GET {at}", check="no draft yet", status=404)
    s.request(f"PUT {at}/shows/finch", {"title": ""}, check="404 goes before 400", status=404)
    s.request(f"POST {at}", check="open a draft", status=200)
    s.request(f"POST {at}", check="it is already open", status=409)
    s.request(f"GET {at}", check="nothing is changed in it", hand={"key": "summer", "items": []})
    s.request(f"GET {at}/shows", check="it begins as the live plan")
    s.slot("m1", "swift", "Mon", "10:00", 30, "2027-05-03", at=at, check="change a slot in it")
    rev(s)
    s.day("2027-05-03", "the day in the draft", "00:00 -, 10:00 swift, 10:30 -, 12:00 raven, 13:00 -", at=at)
    s.day("2027-05-03", "the live day", "00:00 -, 08:00 finch, 09:00 -, 12:00 raven, 13:00 -")
    rev(s)
    s.request(f"PUT {at}/shows/crane", {"title": "Crane"})
    s.request("GET /api/shows/crane", check="a show that is only in the draft", status=404)
    s.request(f"DELETE {at}/slots/m2")
    s.request("GET /api/slots", check="the live slots are untouched")
    s.request(f"GET {at}/slots", check="the slots in the draft")
    s.request(f"GET {at}/slots/m2", check="deleted in the draft", status=404)
    s.request(f"PUT {at}/shows/finch", {"title": "Finch", "host": ""})
    s.request(f"GET {at}", check="the changed items, also with the same values",
              hand={"items": ["show:crane", "show:finch", "slot:m1", "slot:m2"]})
    s.slot("m4", "crane", "Wed", "10:00", 60, "2027-05-03", at=at, check="a slot for a show that is only in the draft")
    s.slot("m4", "nobody", "Wed", "10:00", 60, "2027-05-03", at=at, check="an unknown show in the draft")
    s.request(f"DELETE {at}/shows/raven", check="raven is free in the draft only", status=204)
    s.request("GET /api/shows/raven", check="and still in the live plan")
    s.request(f"PUT {at}/slots/m3", {"show": "raven", "day": "Tue", "start": "08:00", "minutes": 60, "from": "2027-05-03"},
              check="a show deleted in the draft", status=400)
    s.show("raven", "Raven Two").show("swift", "Swift Two")
    s.request(f"GET {at}/shows", check="live changes show in the draft, except in changed items")
    s.request(f"DELETE {at}", check="close it", status=204)
    rev(s)
    s.request(f"GET {at}", check="it is closed", status=404)
    s.request("GET /api/shows", check="closing leaves the live plan alone")
    s.request(f"POST {at}")
    s.request(f"GET {at}", check="opened again, it is empty", hand={"items": []})
    yield s

    s = start("comparing")
    s.request(f"POST {at}")
    whole = f"GET {at}/compare?from=2027-05-03&to=2027-05-16"
    s.request(whole, check="no change, no difference", hand=[])
    s.request(f"DELETE {at}/slots/m1").slot("m5", "swift", "Mon", "08:30", 60, "2027-05-03", at=at)
    s.request(whole, check="one slot instead of another", hand=[
        {"start": f"2027-05-{d}T{a}", "end": f"2027-05-{d}T{b}", "live": x, "draft": y} for d in ("03", "10")
        for a, b, x, y in (("08:00", "08:30", "finch", None), ("08:30", "09:00", "finch", "swift"), ("09:00", "09:30", None, "swift"))])
    s.request(f"GET {at}/compare?from=2027-05-04&to=2027-05-09", check="days without a difference", hand=[])
    s.request(f"GET {at}/compare?from=2027-05-10&to=2027-05-10", check="a single day")
    s.show("raven", "Another title", at=at)
    s.request(f"DELETE {at}/slots/m2").slot("m9", "raven", "Mon", "12:00", 60, "2027-05-03", at=at)
    s.request(f"GET {at}/compare?from=2027-05-10&to=2027-05-10", check="another slot and title, the same show: no difference")
    s.request(f"DELETE {at}/slots/m5").slot("m1", "finch", "Mon", "08:00", 60, "2027-05-03", at=at)
    s.request(whole, check="changed back: no difference", hand=[])
    s.slot("w1", "swift", "Wed", "23:00", 60, "2027-05-03", at=at).slot("w2", "swift", "Thu", "00:00", 45, "2027-05-03", at=at)
    s.request(f"GET {at}/compare?from=2027-05-03&to=2027-05-09", check="two slots that meet at midnight are one entry",
              hand=[{"start": "2027-05-05T23:00", "end": "2027-05-06T00:45", "live": None, "draft": "swift"}])
    s.request(f"GET {at}/compare?from=2027-05-06&to=2027-05-06", check="cut off at the start of the first date",
              hand=[{"start": "2027-05-06T00:00", "end": "2027-05-06T00:45", "live": None, "draft": "swift"}])
    s.request(f"GET {at}/compare?from=2027-05-04&to=2027-05-05", check="cut off at the end of the last",
              hand=[{"start": "2027-05-05T23:00", "end": "2027-05-06T00:00", "live": None, "draft": "swift"}])
    s.request(f"DELETE {at}/slots/w2").slot("w3", "finch", "Thu", "00:00", 30, "2027-05-03")
    s.request(f"PUT {at}/slots/w3", {"show": "finch", "day": "Fri", "start": "10:00", "minutes": 60, "from": "2027-05-03"},
              check="a live slot moved away in the draft")
    s.slot("w2", "swift", "Thu", "00:00", 45, "2027-05-03", at=at)
    s.request(f"GET {at}/compare?from=2027-05-05&to=2027-05-07", check="another live show begins a new entry", hand=[
        {"start": "2027-05-05T23:00", "end": "2027-05-06T00:00", "live": None, "draft": "swift"},
        {"start": "2027-05-06T00:00", "end": "2027-05-06T00:30", "live": "finch", "draft": "swift"},
        {"start": "2027-05-06T00:30", "end": "2027-05-06T00:45", "live": None, "draft": "swift"},
        {"start": "2027-05-07T10:00", "end": "2027-05-07T11:00", "live": None, "draft": "finch"}])
    yield s

    s = start("publishing")
    s.request(f"POST {at}")
    s.show("crane", "Crane", at=at)
    s.slot("m1", "crane", "Mon", "10:00", 60, "2027-05-03", at=at)
    s.request(f"DELETE {at}/slots/m2")
    s.request(f"DELETE {at}/shows/raven")
    s.request(f"PUT {at}/shows/gone", {"title": "Gone"}).request(f"DELETE {at}/shows/gone")
    s.request(f"GET {at}", check="created and deleted again is changed too",
              hand={"items": ["show:crane", "show:gone", "show:raven", "slot:m1", "slot:m2"]})
    s.show("swift", "Swift Two")
    s.restart()
    s.request(f"GET {at}/slots", check="a draft after a restart")
    s.request(f"POST {at}/publish", check="publish", status=200)
    rev(s)
    s.request("GET /api/shows", check="the live shows follow, with later changes to others")
    rev(s)
    s.request("GET /api/slots", check="the live slots follow")
    s.request(f"GET {at}", check="the draft is closed", status=404)
    s.request(f"POST {at}/publish", check="and can't be published again", status=404)
    s.restart()
    s.request("GET /api/slots", check="the live slots after a restart")
    rev(s)
    s.request(f"GET {at}", check="closed after a restart too", status=404)
    yield s

    s = start("conflicts")
    s.request(f"POST {at}").request("POST /api/drafts/autumn")
    s.show("swift", "Swift Live")
    s.show("swift", "Swift Draft", at=at).show("finch", "Finch Draft", at=at)
    s.slot("m2", "raven", "Mon", "15:00", 60, "2027-05-03", at=at)
    s.show("owl", "Owl Draft", at=at).show("owl", "Owl Autumn", at="/api/drafts/autumn")
    s.request(f"GET {at}/shows/owl", check="two drafts are apart", hand={"title": "Owl Draft"})
    s.slot("m2", "raven", "Mon", "13:30", 60, "2027-05-03").show("finch", "Finch Live").show("owl", "Owl Live")
    s.slot("m2", "raven", "Mon", "17:00", 60, "2027-05-03", at=at)
    s.request(f"POST {at}/publish", check="live items changed since", status=409, hand={"items": ["show:finch", "show:owl", "slot:m2"]})
    s.restart()
    s.request(f"POST {at}/publish", check="the same after a restart", status=409, hand={"items": ["show:finch", "show:owl", "slot:m2"]})
    s.request("GET /api/shows", check="nothing was published")
    rev(s)
    s.request(f"GET {at}/shows/finch", check="the draft stays open", hand={"title": "Finch Draft"})
    s.show("finch", "Finch").request("DELETE /api/shows/owl")
    s.request(f"POST {at}/publish", check="two are changed back", status=409, hand={"items": ["slot:m2"]})
    s.slot("m2", "raven", "Mon", "12:00", 60, "2027-05-03")
    s.request(f"POST {at}/publish", check="all are changed back", status=200)
    rev(s)
    s.request("GET /api/slots", check="then it is published")
    s.request("POST /api/drafts/autumn/publish", check="now the other draft has a conflict", status=409, hand={"items": ["show:owl"]})
    yield s

    s = start("broken rules")
    s.request(f"POST {at}")
    s.slot("t1", "swift", "Tue", "08:00", 60, "2027-05-03", at=at)
    s.request("DELETE /api/shows/swift", check="the live plan doesn't mind the draft", status=204)
    s.request(f"GET {at}", check="the broken draft still answers", hand={"items": ["slot:t1"]})
    s.request(f"POST {at}/publish", check="but can't be published", status=409, hand={"items": []})
    s.request("GET /api/slots", check="nothing was published")
    rev(s)
    s.request(f"DELETE {at}", check="and can be closed", status=204)
    s.request(f"POST {at}").request(f"DELETE {at}/slots/m1").request(f"DELETE {at}/shows/finch")
    s.slot("t2", "finch", "Tue", "08:00", 60, "2027-05-03")
    s.request(f"POST {at}/publish", check="a show deleted in the draft is used by now", status=409, hand={"items": []})
    s.request("GET /api/shows/finch", check="and is still there")
    yield s


# ---- the parts together: stated in the prompt, shown in the report, without effect on the result ----

def combined():
    at = "/api/drafts/x"
    s = Script("combined", "import and undo")
    s.show("a", "A")                                                                                                  # 1
    s.request("POST /api/import", text="show a: AA\nshow b: B\nfrom 2027-05-03\nMon-Tue 22:00-02:00 b", check="import is one change")  # 2
    s.request("PUT /api/specials/s", {"show": "b", "start": "2027-05-03T23:00", "minutes": 30})                       # 3
    s.day("2027-05-04", "past midnight, with a special")
    s.request("POST /api/undo/2", check="undo an import: a special uses its show", status=409, hand={"items": []})
    s.request("POST /api/undo/3")                                                                                     # 4
    s.request("POST /api/undo/2", check="undo an import", status=200)                                                  # 5
    s.request("GET /api/shows", check="the shows before it", hand=[{"key": "a", "title": "A"}])
    s.request("POST /api/undo/5")                                                                                     # 6
    s.show("b", "BB").request("DELETE /api/slots/b-mon-2200")                                                         # 8
    s.request("POST /api/undo/2", check="several items changed since", status=409, hand={"items": ["show:b", "slot:b-mon-2200"]})
    s.request("PUT /api/slots/c", {"show": "a", "day": "Tue", "start": "01:00", "minutes": 60, "from": "2027-05-03"})  # 9
    s.request("POST /api/undo/8", check="undo that would clash", status=409, hand={"items": []})
    s.request("POST /api/import", text="from 2027-05-03\nWed 10:00-11:00 a\nMon 22:00-02:00 b\nWed 10:30-11:30 b\nWed 11:00-11:30 b",
              check="import: clashes with the plan and with lines above", status=400, lines=[3, 4])
    yield s

    s = Script("combined", "drafts")
    s.show("a", "A").show("b", "B").slot("n", "a", "Mon", "22:00", 240, "2027-05-03").request(f"POST {at}")
    s.request(f"PUT {at}/specials/s", {"show": "b", "start": "2027-05-03T23:30", "minutes": 60})
    s.request(f"GET {at}/compare?from=2027-05-03&to=2027-05-04", check="a special past midnight is one entry",
              hand=[{"start": "2027-05-03T23:30", "end": "2027-05-04T00:30", "live": "a", "draft": "b"}])
    s.request(f"POST {at}/import", text="show c: C\nfrom 2027-05-03\nTue 08:00-09:00 c", check="import into a draft",
              hand={"shows": 1, "slots": 1})
    s.request(f"PUT {at}/slots/m", {"show": "b", "day": "Tue", "start": "01:00", "minutes": 30, "from": "2027-05-10"},
              check="a clash in a draft", status=409, hand={"with": "n", "at": "2027-05-11T01:00"})
    s.request("PUT /api/slots/t", {"show": "b", "day": "Tue", "start": "08:30", "minutes": 60, "from": "2027-05-03"})
    s.request(f"POST {at}/publish", check="publishing that would clash", status=409, hand={"items": []})
    s.request("DELETE /api/slots/t")
    s.request(f"POST {at}/publish", check="publishing is one change", status=200)
    s.day("2027-05-04", "the live day afterwards")
    s.restart()
    s.request("POST /api/undo/6", check="undo a publication after a restart", status=200)
    s.request("GET /api/slots", check="the slots before it")
    yield s

    s = Script("combined", "keys and dates everywhere")
    s.show("a", "A")
    slot = {"show": "a", "day": "Thu", "start": "12:00", "minutes": 30, "from": "2027-05-03"}
    s.request("PUT /api/slots/Thu", slot, check="a bad key for a slot", status=400)
    s.request("POST /api/drafts/Summer", check="a bad key for a draft", status=400)
    s.request("PUT /api/slots/thu", {**slot, "skip": ["2027-06-31"]}, check="skip with a date that doesn't exist", status=400)
    s.request("PUT /api/specials/s", {"show": "a", "start": "2027-06-31T12:00", "minutes": 30},
              check="a special on a date that doesn't exist", status=400)
    s.request("POST /api/import", text="from 2027-04-31\nThu 12:00-13:00 a", check="import from a date that doesn't exist",
              status=400, lines=[1, 2])
    yield s

    s = Script("combined", "lists and restarts")
    s.show("b", "B").show("a", "A")
    s.request("POST /api/import", text="from 2027-05-03\nWed,Mon 22:00-02:00 b\nThu 08:00-09:00 a")
    for key, start in (("z", "2027-05-05T23:55"), ("k", "2027-05-06T08:30")):
        s.request(f"PUT /api/specials/{key}", {"show": "a", "start": start, "minutes": 20, "rank": 2})
    s.request("PUT /api/slots/thu", {"show": "a", "day": "Thu", "start": "12:00", "minutes": 30, "from": "2027-05-03", "skip": ["2027-05-13"]})
    s.restart()
    s.request("GET /api/slots", check="all slots, sorted by key, after a restart")
    s.request("GET /api/specials", check="all specials, sorted by key, after a restart")
    s.day("2027-05-06", "a day after a restart")
    s.request("PUT /api/slots/x", {"show": "b", "day": "Thu", "start": "01:00", "minutes": 30, "from": "2027-05-03"},
              check="a clash after a restart", status=409, hand={"with": "b-wed-2200", "at": "2027-05-06T01:00"})
    s.request("DELETE /api/shows/b", check="a show in use after a restart", status=409)
    yield s


MAKERS = {"shows": shows, "slots": slots, "pages": pages, "clashes": clashes, "specials": specials, "import": imports,
          "history": history, "drafts": drafts, "combined": combined}


def make(part: str) -> list[dict]:
    return [script.data() for script in MAKERS[part]()]


def written(part: str) -> str:
    """The file, with one step per line."""
    out = []
    for scenario in make(part):
        steps = ",\n".join("  " + json.dumps(step, ensure_ascii=False) for step in scenario["steps"])
        out.append(f'{{"name": {json.dumps(scenario["name"])}, "steps": [\n{steps}\n]}}')
    return "[\n" + ",\n".join(out) + "\n]\n"


# ---- random requests ----

def random_request(rng: random.Random, near: int) -> tuple[str, str, str]:
    """(method, path, body) of a request that is often valid; `near`: the day around which it all happens."""
    def date(low: int = 0, high: int = 60) -> str:
        return (dt.date(2027, 12, 1) + dt.timedelta(days=rng.randint(low, high))).isoformat()

    def time() -> str:
        return f"{rng.choice([0, 1, 7, 12, 13, 22, 23]):02d}:{rng.choice(['00', '05', '07', '30', '55'])}"

    def slot() -> str:
        value = {"show": rng.choice("abc"), "day": rng.choice(DAYS), "start": time(), "from": date(),
                 "minutes": rng.choice([10, 15, 55, 60, 90, 300, 720])}
        for field, new in (("until", rng.choice([None, date(20, 90)])), ("every", rng.randint(1, 4)),
                           ("skip", [date() for _ in range(12)])):
            if rng.random() < 0.4:
                value[field] = new
        if rng.random() < 0.05:
            value[rng.choice(list(value))] = rng.choice([None, 0, "x", 1.5, True])
        return json.dumps(value)

    def special() -> str:
        return json.dumps({"show": rng.choice("abc"), "start": f"{date(near - 1, near + 1)}T{time()}",
                           "minutes": rng.choice([10, 14, 30, 61, 200, 1440]), "rank": rng.randint(1, 9)})

    def text() -> str:
        day = rng.choice(DAYS)
        lines = ["", "# x", "from 2027-02-30", f"from {date()}", f"from {date()}", f"from {date()} until {date(20, 90)}",
                 f"show {rng.choice('abcd')}:  T {rng.randint(1, 9)}{rng.choice(['', ' / H', ' / A / B'])}",
                 *(f" {day}{more}  {time()}-{time()} {rng.choice('abcd')}{rng.choice(['', ' every 2', ' every 5'])} "
                   for more in ("", f"-{rng.choice(DAYS)}", f",{rng.choice(DAYS)}"))]
        return "\n".join(rng.choice(lines) for _ in range(rng.randint(1, 7)))

    at = rng.choice(["/api", "/api", "/api/drafts/x", "/api/drafts/y"])
    draft = f"/api/drafts/{rng.choice('xy')}"
    rev = f"?rev={rng.randint(0, 40)}" if at == "/api" and rng.random() < 0.3 else ""
    first = date(near - 1, near + 1)
    kinds = [(12, lambda: ("PUT", f"{at}/shows/{rng.choice('abcd')}", json.dumps({"title": f"T{rng.randint(1, 3)}"}))),
             (20, lambda: ("PUT", f"{at}/slots/{rng.choice('abcdef')}", slot())),
             (10, lambda: ("PUT", f"{at}/specials/{rng.choice('abcdef')}", special())),
             (8, lambda: ("DELETE", f"{at}/{rng.choice(['shows', 'slots', 'slots', 'specials'])}/{rng.choice('abcdef')}", "")),
             (5, lambda: ("POST", f"{at}/import", text())), (8, lambda: ("POST", f"/api/undo/{rng.randint(0, 40)}", "")),
             (5, lambda: ("POST", draft, "")), (3, lambda: ("POST", f"{draft}/publish", "")), (1, lambda: ("DELETE", draft, "")),
             (2, lambda: ("GET", draft, "")), (13, lambda: ("GET", f"{at}/day/{first}{rev}", "")),
             (6, lambda: ("GET", f"{draft}/compare?from={first}&to={simple.date_of(first) + simple.DAY}", "")),
             (7, lambda: ("GET", f"{at}/{rng.choice(['shows', 'slots', 'specials'])}{rev}", ""))]
    return rng.choices([make for _, make in kinds], [weight for weight, _ in kinds])[0]()


def broken_draft(planner: simple.Planner, path: str) -> bool:
    """A request that doesn't have to work, because its draft breaks a rule by now."""
    parts = path.split("?")[0].split("/")
    draft = planner.drafts.get(parts[3]) if parts[2] == "drafts" else None
    return bool(draft) and len(parts) > 4 and parts[4] != "publish" and not simple.sound(
        simple.overlay(planner.plans[-1], draft["items"]))


def fuzz(repo: Path, seed: int, rounds: int) -> int:
    guard = run.Guard()
    tried = 0
    try:
        for n in range(seed, seed + rounds):
            rng, planner = random.Random(n), simple.Planner()
            near = rng.randint(5, 55)
            requests = [("PUT", f"/api/shows/{key}", '{"title": "T"}') for key in "abc"] + [("POST", "/api/drafts/x", "")]
            requests += [random_request(rng, near) for _ in range(90)]
            with tempfile.TemporaryDirectory() as tmp:
                server = run.Server(repo, Path(tmp), guard)
                try:
                    server.start()
                    for method, path, body in requests:
                        if rng.random() < 0.02:
                            server.kill()
                            server.start()
                        if broken_draft(planner, path):
                            continue
                        status, answer, rev = planner.request(method, path, body)
                        step = {"request": f"{method} {path}", "text": body, "status": status}
                        if isinstance(answer, dict):
                            answer = {k: v for k, v in answer.items() if k != "error"}
                            if "errors" in answer:
                                step["errors"] = [e["line"] for e in answer.pop("errors")]
                        step.update({"answer": answer} if status != 204 else {}, **({"rev": rev} if status < 300 else {}))
                        problem = run.attempt(server, step)
                        tried += 1
                        if problem:
                            print(f"seed {n}, {method} {path} {body}: {problem}\nby simple.py: {status} {answer}")
                            return 1
                finally:
                    server.kill()
    finally:
        guard.close()
    print(f"{tried} requests with the same answers")
    return 0


def main(argv: list) -> int:
    if argv[:1] == ["fuzz"] and 2 <= len(argv) <= 4:
        numbers = [int(n) for n in argv[2:]]
        return fuzz(Path(argv[1]).resolve(), *(numbers + [1, 10][len(numbers):]))
    if argv:
        sys.exit(__doc__)
    folder = run.HERE / "cases"
    folder.mkdir(exist_ok=True)
    with ProcessPoolExecutor() as pool:
        for part, text in zip(MAKERS, pool.map(written, MAKERS)):
            (folder / f"{part}.json").write_text(text, encoding="utf-8")
            scenarios = run.load_cases(part)
            print(f"{part}: {len(scenarios)} scenarios, {sum('check' in s for c in scenarios for s in c['steps'])} checks, "
                  f"{sum(len(c['steps']) for c in scenarios)} steps")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
