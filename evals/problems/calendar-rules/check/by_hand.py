"""The handwritten cases of make_cases.py: calendars and commands. The results are the model's.

A case with `today` uses nothing new: the untouched calcurse 4.9.1 has to agree as well. `needs`
names earlier features, without which run.py skips the case.
"""
from __future__ import annotations

import model
import run

RANDOM = {"tags": 14, "mask": 14, "free": 14, "closed": 14, "moves": 14, "conflicts": 14, "undo": 10, "ical": 14}
CASES: dict = {feature: [] for feature in run.FEATURES}
TAGS = [a for kind in ("apt", "recur-apt", "event", "recur-event", "todo") for a in (f"--format-{kind}", f"{kind} [%(tags)] %m\n")]
HASHES = [a for kind in ("apt", "recur-apt", "event", "recur-event", "todo") for a in (f"--format-{kind}", "%(hash) %m\n")]
NOTE = ">1f0c5d7e1c9c6b7f0a4fba9f7a3f2a7b6f6f6c1e"


def add(feature: str, name: str, apts: list, *steps, todo=(), needs=(), today=False) -> None:
    case = {"name": name, "apts": list(apts), "todo": list(todo), "steps": [s if isinstance(s, dict) else {"args": s} for s in steps]}
    if needs:
        case["needs"] = list(needs)
    if today:
        case["today"] = True
    CASES[feature].append(case)


def fails(*args) -> dict:
    return {"args": list(args), "status": 1}


def hash_of(line: str) -> str:
    kind = "todo" if line.startswith("[") else "apts"
    return model.Data({"apts": "", "todo": "", kind: line + "\n"}).items[0].hash()


def shortest(line: str, lines: list) -> str:
    """The shortest beginning of the line's hash that no other line's hash has."""
    others = [hash_of(x) for x in lines if x != line]
    mine = hash_of(line)
    return next(mine[:n] for n in range(1, 41) if not any(o.startswith(mine[:n]) for o in others))


def ics(*entries: list) -> list:
    return ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//made up//EN", *(line for e in entries for line in e), "END:VCALENDAR"]


def vevent(*lines) -> list:
    return ["BEGIN:VEVENT", *lines, "END:VEVENT"]


def imports(*entries: list, **more) -> dict:
    return {"args": ["-q", "-i", "-"], "stdin": ics(*entries), **more}


# ------------------------------------------------------------------ 1 tags

KINDS = ["03/03/2031 @ 09:00 -> 03/03/2031 @ 10:00 {1W} |Watering +garden",
         "03/05/2031 [1] {1M} Compost collection +garden",
         "03/04/2031 @ 18:00 -> 03/04/2031 @ 19:30|Choir +club",
         "03/06/2031 @ 14:00 -> 03/06/2031 @ 15:00|Seed swap +garden +club",
         "03/07/2031 [1] Open garden day +garden",
         "03/07/2031 [1] Public holiday"]
KINDS_TODO = ["[1] Sharpen shears +garden", "[2] Pay fee +club", "[4] Read", "[-3] Order bulbs +garden"]
add("tags", "all five kinds of item", KINDS, ["-G", "--filter-tag", "garden"], ["-G", "--filter-tag", "club"], ["-G", "--filter-tag", "zoo"], todo=KINDS_TODO)
add("tags", "what is a tag and what is not",
    [f"03/{d:02}/2031 @ 10:00 -> 03/{d:02}/2031 @ 11:00|{text}" for d, text in enumerate(
        ("+bike at the start", "in the +bike middle", "at the end +bike", "+bike", "two  blanks  +bike  here", "+Bike", "+bike, comma", "(+bike)", "++bike", "e+bike",
         "+bikes", "+bike-2", "+bike_2", "+2bike", "+ bike", "bike", "+BIKE", "+bi", "+-bike", "-bike", "+bike. dot", "+bike+rain"), 1)],
    ["-G", "--filter-tag", "bike"], ["-G", "--filter-tag", "bikes"], ["-G", "--filter-tag", "bike-2"], ["-G", "--filter-tag", "bi"])
add("tags", "digits, hyphens and one letter",
    ["04/01/2031 [1] Form +q4-2031", "04/02/2031 [1] Form +q4", "04/03/2031 [1] Form +a", "04/04/2031 [1] Form +a-", "04/05/2031 [1] Form +a--1", "04/06/2031 [1] Form +q4-20"],
    ["-G", "--filter-tag", "q4-2031"], ["-G", "--filter-tag", "a"], ["-G", "--filter-tag", "a-"], ["-G", "--filter-tag", "a--1"])
add("tags", "several names: an item needs all of them", KINDS + ["03/08/2031 @ 08:00 -> 03/08/2031 @ 09:00|+club Fair +stall +garden"],
    ["-G", "--filter-tag", "garden", "--filter-tag", "club"], ["-G", "--filter-tag", "club", "--filter-tag", "garden", "--filter-tag", "stall"],
    ["-G", "--filter-tag", "garden", "--filter-tag", "garden"], ["-G", "--filter-tag", "stall", "--filter-tag", "zoo"], todo=KINDS_TODO)
add("tags", "a tag written twice", ["05/01/2031 [1] +x and +x again", "05/02/2031 [1] +x and +y"], ["-G", "--filter-tag", "x"], ["-G", "--filter-tag", "x", "--filter-tag", "y"])
add("tags", "together with the other filters", KINDS, ["-G", "--filter-tag", "garden", "--filter-type", "apt,recur-event"],
    ["-G", "--filter-pattern", "^[SW]", "--filter-tag", "garden"], ["-G", "--filter-tag", "garden", "--filter-start-from", "03/05/2031"],
    ["-G", "--filter-type", "todo", "--filter-tag", "garden", "--filter-uncompleted"], todo=KINDS_TODO)
add("tags", "turned around with --filter-invert", KINDS, ["-G", "--filter-tag", "garden", "--filter-invert"],
    ["-G", "--filter-invert", "--filter-tag", "garden", "--filter-tag", "club"], ["-G", "--filter-type", "event", "--filter-tag", "garden", "--filter-invert"], todo=KINDS_TODO)
add("tags", "days and to-dos with -Q", KINDS, ["-Q", "--from", "03/03/2031", "--to", "03/10/2031", "--filter-tag", "garden"],
    ["-Q", "--from", "03/03/2031", "--days", "5", "--filter-tag", "club", "--filter-type", "cal"], todo=KINDS_TODO)
add("tags", "the older commands -d and -t", KINDS, ["-d", "03/07/2031", "--filter-tag", "garden"], ["-t", "--filter-tag", "garden"], todo=KINDS_TODO)
add("tags", "-P deletes what has the tag", KINDS, ["-P", "--filter-tag", "garden"], ["-P", "--filter-tag", "garden"], ["-G"], todo=KINDS_TODO)
add("tags", "-F keeps what has the tag", KINDS, ["-F", "--filter-tag", "garden"], ["-F", "--filter-tag", "club"], todo=KINDS_TODO)
add("tags", "exports only what has the tag", [line for line in KINDS if "{" not in line], ["--export=pcal", "--filter-tag", "garden"],
    ["--export=pcal", "--filter-tag", "garden", "--filter-tag", "club"], todo=KINDS_TODO)
add("tags", "notes and alarms stay with the item", [f"03/04/2031 @ 18:00 -> 03/04/2031 @ 19:30{NOTE} !Concert +club", f"03/07/2031 [1] {NOTE} Fair +club", "03/08/2031 [1] Rest"],
    ["-G", "--filter-tag", "club"], ["-F", "--filter-tag", "club"], todo=[f"[1]{NOTE} Tickets +club"])
add("tags", "today's filters work as before", KINDS, ["-G", "--filter-pattern", "garden"], ["-G", "--filter-type", "recur", "--filter-pattern", "W"], ["-G", "--filter-hash", "!0"],
    ["-Q", "--from", "03/01/2031", "--days", "14", "--filter-type", "cal"], ["-F", "--filter-pattern", "[+]club"], todo=KINDS_TODO, today=True)

# ------------------------------------------------------------------ 2 masking

SECRET = [f"03/03/2031 @ 09:00 -> 03/03/2031 @ 10:00 {{1W -> 04/30/2031 !03/17/2031}} {NOTE} |Therapy +private",
          "03/05/2031 [1] {1M} Rent day +private +money",
          f"03/04/2031 @ 18:00 -> 03/04/2031 @ 19:30{NOTE} !Date with Kim +private",
          "03/06/2031 @ 14:00 -> 03/06/2031 @ 15:00|Team lunch +team",
          f"03/07/2031 [1] {NOTE} +private Birthday", "03/07/2031 [1] Fair"]
SECRET_TODO = [f"[1]{NOTE} Buy ring +private", "[2] Book room +team", "[-3] Test results +private"]
add("mask", "every kind of item in its raw form", SECRET, ["-G", "--mask"], ["-G", "--mask", "--filter-type", "todo"], ["-G"], todo=SECRET_TODO)
add("mask", "days with -Q", SECRET, ["-Q", "--mask", "--from", "03/03/2031", "--to", "03/10/2031"], ["-Q", "--from", "03/03/2031", "--mask", "--filter-type", "cal"], todo=SECRET_TODO)
add("mask", "hash and raw form don't tell either", SECRET, ["-G", "--mask", *HASHES], ["-G", *HASHES],
    ["-Q", "--mask", "--from", "03/03/2031", "--days", "5", "--format-apt", "%(raw)", "--format-recur-apt", "%(raw)", "--format-event", "%(raw)", "--format-recur-event", "%(raw)%(hash)\n"],
    todo=SECRET_TODO)
add("mask", "only the exact tag counts", [f"04/{d:02}/2031 [1] {text}" for d, text in enumerate(
    ("Swim +private", "Swim +Private", "Swim +privates", "Swim private", "Swim +private.", "+private", "Swim +club +private +sea", "Swim +private-2", "Swim +not-private"), 1)],
    ["-G", "--mask"], ["-Q", "--mask", "--from", "04/01/2031", "--days", "9"], needs=["tags"])
add("mask", "filters see the real description", SECRET, ["-G", "--mask", "--filter-pattern", "Therapy|Kim|ring"], ["-G", "--mask", "--filter-pattern", "Busy"],
    ["-G", "--mask", "--filter-hash", hash_of(SECRET[0])[:10]], ["-G", "--mask", "--filter-pattern", "private", "--filter-invert"], todo=SECRET_TODO)
add("mask", "filters see the real tags", SECRET, ["-G", "--mask", "--filter-tag", "private"], ["-G", "--mask", "--filter-tag", "money"], needs=["tags"])
add("mask", "%(tags) for all five kinds", SECRET, ["-G", *TAGS], ["-G", "--mask", *TAGS], ["-Q", *TAGS, "--from", "03/03/2031", "--days", "5"], todo=SECRET_TODO)
add("mask", "%(tags) in order, each once, without what isn't a tag",
    ["05/01/2031 [1] +zoo +ape and +bee", "05/02/2031 [1] +x +y +x +z +y", "05/03/2031 [1] No tag", "05/04/2031 [1] +A +3 b+c +d, +e +f-1", "05/05/2031 [1] +one  +two", "05/06/2031 [1] +ab +a +abc +ab"],
    ["-G", "--format-event", "%(tags)\n"], ["-Q", "--from", "05/01/2031", "--days", "6", "--format-event", "<%(tags)> %m|%(tags)\n"], needs=["tags"])
PLAIN = [line.replace(" +money", "").replace(" +team", "") for line in SECRET]
PLAIN_TODO = [line.replace(" +team", "") for line in SECRET_TODO]
add("mask", "iCalendar", PLAIN, {"args": ["-x", "--mask"], "ical": True}, {"args": ["--export=ical", "--mask", "--export-uid"], "ical": True}, todo=PLAIN_TODO)
add("mask", "pcal", [line for line in PLAIN if "{" not in line], ["--export=pcal", "--mask"], ["--export=pcal", "--mask", "--filter-pattern", "Birthday"], todo=PLAIN_TODO)
add("mask", "the order on a day", ["06/02/2031 [1] Aerobics", "06/02/2031 [1] Cinema", "06/02/2031 [1] Zebra crossing +private", "06/03/2031 @ 10:00 -> 06/03/2031 @ 11:00|Alms",
                                   "06/03/2031 @ 10:00 -> 06/03/2031 @ 12:00|Zoo +private", "06/03/2031 @ 10:00 -> 06/03/2031 @ 13:00|Dance"],
    ["-Q", "--from", "06/02/2031", "--days", "2"], ["-Q", "--mask", "--from", "06/02/2031", "--days", "2"])
add("mask", "alarm, times and rule stay visible", ["03/04/2031 @ 18:00 -> 03/06/2031 @ 09:30!Trip +private", "03/10/2031 @ 00:00 -> 03/10/2031 @ 00:30 {2W !03/24/2031} !Pill +private"],
    ["-G", "--mask"], ["-Q", "--mask", "--from", "03/04/2031", "--days", "30"])
add("mask", "nothing to mask", KINDS, ["-G", "--mask"], ["-Q", "--mask", "--from", "03/03/2031", "--days", "7"], todo=KINDS_TODO)
add("mask", "output without --mask as before", PLAIN[2:4] + PLAIN[5:], ["-G", "--format-apt", "%(raw)%(hash) %S %E %d %m\n"], ["-Q", "--from", "03/03/2031", "--days", "7", *HASHES],
    ["--export=pcal"], todo=PLAIN_TODO[1:], today=True)

# ------------------------------------------------------------------ 3 free time

WEEK = ["06/02/2031 @ 09:00 -> 06/02/2031 @ 10:00 {1W} |Stand-up", "06/02/2031 @ 09:30 -> 06/02/2031 @ 11:15|Dentist", "06/02/2031 @ 11:15 -> 06/02/2031 @ 12:00|Bank",
        "06/02/2031 @ 14:00 -> 06/02/2031 @ 17:00|Workshop", "06/02/2031 @ 15:00 -> 06/02/2031 @ 15:30|Call", "06/03/2031 @ 08:00 -> 06/03/2031 @ 08:45|Bus"]
add("free", "a day with overlaps, neighbours and a call inside a workshop", WEEK, ["--free", "60", "--hours", "08:00-18:00", "--from", "06/02/2031"], ["--free", "1", "--from", "06/02/2031"])
add("free", "exactly long enough", WEEK, ["--free", "120", "--hours", "08:00-18:00", "--from", "06/02/2031"], ["--free", "121", "--hours", "08:00-18:00", "--from", "06/02/2031"],
    ["--free", "60", "--hours", "17:00-18:00", "--from", "06/02/2031"], ["--free", "61", "--hours", "17:00-18:00", "--from", "06/02/2031"])
add("free", "a whole day is 1440 minutes", WEEK, ["--free", "1440", "--from", "06/01/2031", "--to", "06/05/2031"], ["--free", "1441", "--from", "06/01/2031", "--to", "06/05/2031"], ["--free", "100000", "--from", "06/05/2031"])
add("free", "no slot crosses midnight", ["07/01/2031 @ 20:00 -> 07/01/2031 @ 22:00|Film", "07/02/2031 @ 02:00 -> 07/02/2031 @ 03:00|Alarm test"],
    ["--free", "90", "--from", "07/01/2031", "--days", "2"], ["--free", "121", "--from", "07/01/2031", "--days", "2"])
add("free", "still running from an earlier day", ["07/01/2031 @ 22:00 -> 07/02/2031 @ 06:30|Night train", "07/03/2031 @ 12:00 -> 07/06/2031 @ 09:00|Trip"],
    ["--free", "30", "--from", "07/02/2031"], ["--free", "30", "--from", "07/04/2031"], ["--free", "30", "--from", "07/06/2031"], ["--free", "30", "--hours", "06:00-12:30", "--from", "07/01/2031", "--to", "07/06/2031"])
add("free", "a night shift on every day", ["07/01/2031 @ 22:00 -> 07/02/2031 @ 06:00 {1D -> 07/05/2031 !07/03/2031} |Night shift"],
    ["--free", "60", "--from", "07/01/2031", "--days", "7"], ["--free", "60", "--from", "07/04/2031", "--hours", "05:00-23:00"])
add("free", "what takes no time", ["08/04/2031 @ 09:00 -> 08/04/2031 @ 10:00|Radio +free", "08/04/2031 @ 11:00 -> 08/04/2031 @ 11:00|Reminder", "08/04/2031 @ 12:00 -> 08/04/2031 @ 13:00 {1D} |Lunch +free",
                                      "08/04/2031 @ 14:00 -> 08/04/2031 @ 15:00|Visit +Free", "08/04/2031 @ 16:00 -> 08/04/2031 @ 17:00|free call", "08/04/2031 [1] Holiday", "08/04/2031 [1] {1W} Bins"],
    ["--free", "10", "--from", "08/04/2031", "--days", "2"], todo=["[1] Iron shirts"])
add("free", "ends at midnight, starts at midnight", ["08/05/2031 @ 21:00 -> 08/06/2031 @ 00:00|Party", "08/07/2031 @ 00:00 -> 08/07/2031 @ 07:00|Sleep"],
    ["--free", "1", "--from", "08/05/2031", "--days", "3"], ["--free", "1", "--hours", "20:00-24:00", "--from", "08/05/2031", "--days", "2"])
add("free", "appointments that reach over the ends of the hours", ["08/05/2031 @ 07:00 -> 08/05/2031 @ 08:20|Run", "08/05/2031 @ 16:50 -> 08/05/2031 @ 18:00|Shop", "08/06/2031 @ 06:00 -> 08/06/2031 @ 20:00|Fair"],
    ["--free", "20", "--hours", "08:00-17:00", "--from", "08/05/2031", "--days", "3"], ["--free", "20", "--hours", "18:00-19:00", "--from", "08/05/2031", "--days", "3"])
add("free", "a rule with an end and exceptions", ["09/01/2031 @ 10:00 -> 09/01/2031 @ 12:00 {2D -> 09/09/2031 !09/05/2031} |Course"], ["--free", "600", "--from", "08/31/2031", "--to", "09/12/2031"])
add("free", "end of February in a leap year", ["01/31/2032 @ 10:00 -> 01/31/2032 @ 12:00 {1M} |Payroll", "02/29/2032 @ 08:00 -> 02/29/2032 @ 09:00 {1Y} |Leap breakfast"],
    ["--free", "60", "--hours", "08:00-13:00", "--from", "02/28/2032", "--to", "03/02/2032"], ["--free", "60", "--hours", "08:00-13:00", "--from", "03/31/2032"])
add("free", "wrong numbers of minutes", WEEK, *(fails("--free", n, "--from", "06/02/2031") for n in ("0", "-5", "ten", "1.5", "30m")), ["--free", "30", "--from", "06/02/2031"])
add("free", "hours that don't exist or end too early", WEEK, *(fails("--free", "30", "--hours", h, "--from", "06/02/2031")
    for h in ("09:00-09:00", "12:00-11:00", "09:00-25:00", "09:60-11:00", "09:00-24:01", "24:00-24:00", "09:00", "nine-ten", "09:00-10:00x")),
    ["--free", "30", "--hours", "09:00-24:00", "--from", "06/02/2031"], ["--free", "1", "--hours", "11:59-12:01", "--from", "06/02/2031"])
add("free", "with filters", WEEK, ["--free", "45", "--hours", "08:00-18:00", "--from", "06/02/2031", "--filter-type", "recur-apt"],
    ["--free", "45", "--hours", "08:00-18:00", "--from", "06/02/2031", "--filter-pattern", "a"], ["--free", "45", "--hours", "08:00-18:00", "--from", "06/02/2031", "--filter-pattern", "a", "--filter-invert"])
add("free", "filtered by tag", ["06/02/2031 @ 09:00 -> 06/02/2031 @ 10:00|Swim +sport", "06/02/2031 @ 12:00 -> 06/02/2031 @ 13:00|Film"],
    ["--free", "30", "--from", "06/02/2031", "--filter-tag", "sport"], needs=["tags"])
add("free", "masked is still busy, or free", ["06/02/2031 @ 09:00 -> 06/02/2031 @ 10:00|Doctor +private", "06/02/2031 @ 12:00 -> 06/02/2031 @ 13:00|Nap +private +free"],
    ["--free", "30", "--mask", "--from", "06/02/2031"], needs=["mask"])

# ------------------------------------------------------------------ 4 closed days

SHOP = ["09/01/2031 @ 09:00 -> 09/01/2031 @ 17:00 {1D -> 09/12/2031} |Counter +office", "09/02/2031 [1] {2D -> 09/12/2031} Newsletter +office",
        "09/01/2031 @ 19:00 -> 09/01/2031 @ 20:00 {1D -> 09/12/2031} |Dinner", "09/04/2031 @ 10:00 -> 09/04/2031 @ 11:00|Audit +office", "09/04/2031 [1] Stocktaking +closed", "09/04/2031 [1] Memo +office"]
add("closed", "one closed day", SHOP, ["-Q", "--from", "09/01/2031", "--days", "7"], ["-Q", "--from", "09/04/2031"])
add("closed", "a closing event that repeats, with an end and an exception", [SHOP[0], "09/02/2031 [1] {1W -> 09/09/2031 !09/02/2031} Council +closed", "09/03/2031 [1] {5D -> 09/07/2031} Cleaning +closed"],
    ["-Q", "--from", "09/01/2031", "--days", "12"])
add("closed", "events that close always occur", ["09/03/2031 [1] {1W} Works outing +closed +office", "09/03/2031 [1] Strike +closed +office", "09/03/2031 [1] {1D -> 09/05/2031} Report +office"],
    ["-Q", "--from", "09/01/2031", "--days", "14"])
add("closed", "appointments and to-dos close nothing", [SHOP[0], "09/03/2031 @ 12:00 -> 09/03/2031 @ 13:00|Till check +closed", "09/05/2031 @ 12:00 -> 09/05/2031 @ 13:00 {2D} |Lights out +closed"],
    ["-Q", "--from", "09/01/2031", "--days", "8", "--filter-type", "cal"], todo=["[1] Sign for the door +closed"])
add("closed", "a night that runs into a closed day", ["09/05/2031 @ 22:00 -> 09/06/2031 @ 05:00 {1W} |Watch +office", "09/06/2031 [1] Fair +closed", "09/12/2031 [1] Storm +closed"],
    ["-Q", "--from", "09/05/2031", "--days", "10"], ["-Q", "--from", "09/06/2031"], ["-Q", "--from", "09/13/2031"])
add("closed", "a filter hides the closing event", SHOP, ["-Q", "--from", "09/03/2031", "--days", "3", "--filter-type", "recur-apt,recur-event"], ["-Q", "--from", "09/03/2031", "--days", "3", "--filter-pattern", "office"])
add("closed", "only the exact tags count", ["10/01/2031 @ 09:00 -> 10/01/2031 @ 10:00 {1D} |Post +offices", "10/01/2031 @ 10:00 -> 10/01/2031 @ 11:00 {1D} |Post +Office", "10/01/2031 @ 11:00 -> 10/01/2031 @ 12:00 {1D} |office post",
                                               "10/01/2031 @ 12:00 -> 10/01/2031 @ 13:00 {1D} |+office", "10/02/2031 [1] Holiday +closed", "10/03/2031 [1] Holiday +Closed", "10/04/2031 [1] closed", "10/05/2031 [1] +closed"],
    ["-Q", "--from", "10/01/2031", "--days", "5"], needs=["tags"])
add("closed", "closed on the first and the last day of the rule", ["09/01/2031 @ 09:00 -> 09/01/2031 @ 10:00 {1W -> 09/22/2031} |Market +office", "09/01/2031 [1] Rain +closed", "09/22/2031 [1] Snow +closed"],
    ["-Q", "--from", "08/31/2031", "--days", "31"])
add("closed", "every month and every year", ["01/31/2031 [1] {1M} Closing the books +closed", "12/24/2030 [1] {1Y} Christmas +closed", "10/30/2031 @ 09:00 -> 10/30/2031 @ 10:00 {1D} |Mail +office"],
    ["-Q", "--from", "10/30/2031", "--days", "5", "--filter-type", "recur-apt"], ["-Q", "--from", "12/23/2031", "--days", "10", "--filter-type", "recur-apt"])
add("closed", "a day closed twice", [SHOP[0], "09/03/2031 [1] Holiday +closed", "09/02/2031 [1] {1D -> 09/03/2031} Works +closed"], ["-Q", "--from", "09/01/2031", "--days", "4"])
add("closed", "files and -G keep the rule", SHOP, ["-G"], ["-F", "--filter-pattern", "office"], ["-Q", "--from", "09/03/2031", "--days", "3"])
add("closed", "free time on a closed day", SHOP, ["--free", "60", "--hours", "08:00-18:00", "--from", "09/03/2031", "--days", "3"],
    ["--free", "60", "--hours", "08:00-18:00", "--from", "09/03/2031", "--days", "3", "--filter-type", "recur-apt"], needs=["free"])
add("closed", "a watch every night, free time", ["09/01/2031 @ 22:00 -> 09/02/2031 @ 06:00 {1D} |Watch +office", "09/03/2031 [1] Holiday +closed"], ["--free", "60", "--from", "09/01/2031", "--days", "5"], needs=["free"])
add("closed", "masked closing and office items", ["09/01/2031 @ 09:00 -> 09/01/2031 @ 10:00 {1D} |Case +office +private", "09/02/2031 [1] Funeral +closed +private"], ["-Q", "--mask", "--from", "09/01/2031", "--days", "3"], needs=["mask"])
add("closed", "without closed days as before", [line for line in SHOP if "+closed" not in line], ["-Q", "--from", "09/01/2031", "--days", "13"], today=True)

# ------------------------------------------------------------------ 5 moved occurrences

YOGA = "10/06/2031 @ 18:00 -> 10/06/2031 @ 19:30 {1W -> 12/01/2031 !10/20/2031%s} |Yoga"
BINS = "10/07/2031 [1] {2W -> 12/16/2031%s} Bins"
ALL = ["-Q", "--from", "10/01/2031", "--to", "12/31/2031"]
add("moves", "one appointment moved to the next day", [YOGA % " ~10/27/2031=10/28/2031@17:15"], ALL, ["-Q", "--from", "10/27/2031"], ["-Q", "--from", "10/28/2031"])
add("moves", "one event moved", [BINS % " ~10/21/2031=10/23/2031"], ALL)
add("moves", "another time on the same day", [YOGA % " ~10/13/2031=10/13/2031@07:00"], ALL)
add("moves", "onto a day with another occurrence", [YOGA % " ~10/13/2031=10/27/2031@09:00 ~11/10/2031=11/17/2031@20:00", BINS % " ~10/21/2031=11/04/2031"], ALL)
add("moves", "before the first day and after the last", [YOGA % " ~10/06/2031=10/02/2031@18:00 ~12/01/2031=12/30/2031@18:00", BINS % " ~11/18/2031=10/01/2031 ~12/16/2031=12/31/2031"], ALL)
add("moves", "moves that have no effect", [YOGA % " ~10/14/2031=10/15/2031@18:00 ~10/20/2031=10/21/2031@18:00 ~12/08/2031=12/09/2031@18:00", BINS % " ~10/08/2031=10/09/2031"], ALL, ["-G"])
add("moves", "two occurrences change places", [YOGA % " ~10/27/2031=11/03/2031@10:00 ~11/03/2031=10/27/2031@10:00"], ALL)
add("moves", "in and out of the range", [YOGA % " ~10/27/2031=11/20/2031@08:00"], ["-Q", "--from", "10/26/2031", "--days", "3"], ["-Q", "--from", "11/20/2031"], ["-Q", "--from", "11/19/2031"])
add("moves", "a night moved, seen from the day after", ["10/03/2031 @ 21:00 -> 10/04/2031 @ 04:00 {1W ~10/10/2031=10/14/2031@22:30} |Night flight"], ["-Q", "--from", "10/09/2031", "--days", "8"], ["-Q", "--from", "10/15/2031"], ["-Q", "--from", "10/11/2031"])
add("moves", "a rule with nothing else in its braces", ["10/01/2031 @ 08:00 -> 10/01/2031 @ 08:30 {1D ~10/03/2031=10/03/2031@12:00} |Feed cat", "10/01/2031 [1] {1M ~11/01/2031=11/03/2031} Rent"], ["-Q", "--from", "10/01/2031", "--days", "36"])
add("moves", "saved again, sorted by first date", [YOGA % " ~11/17/2031=11/18/2031@18:00 ~10/13/2031=10/14/2031@18:00 ~10/27/2031=10/26/2031@18:00", BINS % " ~11/04/2031=11/05/2031 ~10/07/2031=10/08/2031", "10/09/2031 [1] Fair"],
    ["-F", "--filter-pattern", "Yoga|Bins"], ["-G"])
add("moves", "-P and -i keep them too", [YOGA % " ~10/13/2031=10/14/2031@18:00", BINS % " ~10/08/2031=10/09/2031", "10/09/2031 [1] Fair"], ["-P", "--filter-pattern", "Fair"],
    imports(vevent("DTSTART:20311102T120000", "DURATION:PT1H", "SUMMARY:Brunch")), ALL)
add("moves", "raw form and hash include the moves", [YOGA % " ~10/13/2031=10/14/2031@18:00", BINS % " ~10/21/2031=10/22/2031"], ["-G", "--format-recur-apt", "%(hash) %(raw)", "--format-recur-event", "%(hash) %(raw)"],
    ["-G", "--filter-hash", hash_of(YOGA % " ~10/13/2031=10/14/2031@18:00")[:12]])
add("moves", "filters on start and end ignore them", [YOGA % " ~10/06/2031=10/01/2031@18:00", BINS % " ~10/07/2031=10/20/2031"], ["-Q", "--from", "10/01/2031", "--days", "21", "--filter-start-from", "10/05/2031"],
    ["-Q", "--from", "10/01/2031", "--days", "21", "--filter-start-to", "10/06/2031"], ["-G", "--filter-end-from", "10/07/2031"])
add("moves", "moved on or off a closed day", ["10/06/2031 @ 09:00 -> 10/06/2031 @ 10:00 {1W ~10/13/2031=10/15/2031@09:00 ~10/20/2031=10/21/2031@09:00} |Briefing +office", "10/15/2031 [1] Holiday +closed", "10/20/2031 [1] Strike +closed",
                                                 "10/27/2031 [1] Storm +closed"], ALL[:3] + ["--to", "11/03/2031"], needs=["closed"])
add("moves", "a closing event that is moved", ["10/01/2031 [1] {1W ~10/08/2031=10/09/2031} Cleaning +closed", "10/01/2031 @ 09:00 -> 10/01/2031 @ 10:00 {1D -> 10/16/2031} |Desk +office"], ALL[:3] + ["--to", "10/16/2031"], needs=["closed"])
add("moves", "free time", [YOGA % " ~10/13/2031=10/14/2031@08:00"], ["--free", "60", "--from", "10/13/2031", "--days", "2"], needs=["free"])
WHEN = "%(start:%F %H:%M) %(end:%F %H:%M) %s %e %S %E\n"
add("moves", "start and end in other formats", [YOGA % " ~10/13/2031=10/14/2031@17:15"], ["-Q", "--from", "10/13/2031", "--days", "8", "--format-recur-apt", WHEN])
add("moves", "old files are saved as before", [YOGA % " !11/03/2031", YOGA.replace("1W", "3D") % "", BINS % " !11/04/2031", "10/09/2031 @ 23:00 -> 10/11/2031 @ 00:00!Trip", "10/09/2031 [3] Fair"],
    ["-F", "--filter-pattern", "."], ["-P", "--filter-pattern", "Fair"], ["-Q", "--from", "10/01/2031", "--days", "40"], ["-G", *HASHES], todo=["[1] A", "[-2] B"], today=True)

# ------------------------------------------------------------------ 6 conflicts

NOVEMBER = ["--from", "11/01/2031", "--to", "11/30/2031"]
add("conflicts", "overlap, contained, touching", ["11/03/2031 @ 09:00 -> 11/03/2031 @ 10:00|Swim", "11/03/2031 @ 09:30 -> 11/03/2031 @ 11:00|Bank", "11/03/2031 @ 11:00 -> 11/03/2031 @ 12:00|Bus",
                                                     "11/04/2031 @ 09:00 -> 11/04/2031 @ 17:00|Fair", "11/04/2031 @ 12:00 -> 11/04/2031 @ 12:30|Lunch"], ["--conflicts", *NOVEMBER], ["--conflicts", "--from", "11/04/2031"])
add("conflicts", "three at once", ["11/05/2031 @ 09:00 -> 11/05/2031 @ 12:00|Alpha", "11/05/2031 @ 10:00 -> 11/05/2031 @ 13:00|Beta", "11/05/2031 @ 11:00 -> 11/05/2031 @ 11:30|Gamma"], ["--conflicts", *NOVEMBER])
add("conflicts", "who comes first", ["11/06/2031 @ 09:00 -> 11/06/2031 @ 12:00|Aerobics", "11/06/2031 @ 09:00 -> 11/06/2031 @ 11:00|Zumba", "11/07/2031 @ 09:00 -> 11/07/2031 @ 10:00|apple", "11/07/2031 @ 09:00 -> 11/07/2031 @ 10:00|Zoo",
                                        "11/08/2031 @ 09:00 -> 11/08/2031 @ 10:00|Twins", "11/08/2031 @ 09:00 -> 11/08/2031 @ 10:00|Twins", "11/09/2031 @ 09:00 -> 11/09/2031 @ 12:00|Early", "11/09/2031 @ 10:00 -> 11/09/2031 @ 11:00|Black"],
    ["--conflicts", *NOVEMBER])
add("conflicts", "the order of the lines", ["11/10/2031 @ 08:00 -> 11/10/2031 @ 12:00|Main", "11/10/2031 @ 09:00 -> 11/10/2031 @ 11:00|Yes", "11/10/2031 @ 09:00 -> 11/10/2031 @ 10:00|No", "11/10/2031 @ 09:00 -> 11/10/2031 @ 11:00|Maybe"],
    ["--conflicts", *NOVEMBER])
add("conflicts", "the range counts where the overlap begins", ["11/11/2031 @ 20:00 -> 11/13/2031 @ 08:00|Trip", "11/12/2031 @ 23:00 -> 11/13/2031 @ 09:00|Night bus", "11/13/2031 @ 07:00 -> 11/13/2031 @ 07:30|Coffee", "11/13/2031 @ 23:30 -> 11/14/2031 @ 01:00|Late film",
                                                                  "11/13/2031 @ 23:45 -> 11/14/2031 @ 02:00|Taxi"],
    ["--conflicts", "--from", "11/12/2031"], ["--conflicts", "--from", "11/13/2031"], ["--conflicts", "--from", "11/14/2031"], ["--conflicts", "--from", "11/11/2031"])
add("conflicts", "over midnight and up to midnight", ["11/14/2031 @ 22:00 -> 11/15/2031 @ 00:00|Concert", "11/14/2031 @ 21:00 -> 11/15/2031 @ 03:00|Party", "11/15/2031 @ 00:00 -> 11/15/2031 @ 01:00|Snack"], ["--conflicts", *NOVEMBER])
add("conflicts", "an item against itself", ["11/16/2031 @ 08:00 -> 11/17/2031 @ 10:00 {1D -> 11/19/2031} |Guard duty"], ["--conflicts", *NOVEMBER], ["--conflicts", "--from", "11/18/2031"])
add("conflicts", "rules, ends and exceptions", ["11/03/2031 @ 09:00 -> 11/03/2031 @ 10:00 {1W -> 11/24/2031 !11/10/2031} |Stand-up", "11/03/2031 @ 09:30 -> 11/03/2031 @ 10:30 {1D} |Gym"], ["--conflicts", *NOVEMBER], ["--conflicts", "--from", "11/20/2031", "--days", "10"])
add("conflicts", "what takes no time has no conflicts", ["11/18/2031 @ 09:00 -> 11/18/2031 @ 12:00|Exam", "11/18/2031 @ 10:00 -> 11/18/2031 @ 10:00|Reminder", "11/18/2031 @ 10:00 -> 11/18/2031 @ 11:00|Radio +free", "11/18/2031 [1] Holiday",
                                                            "11/18/2031 @ 11:00 -> 11/18/2031 @ 11:30|Fire drill"], ["--conflicts", *NOVEMBER], needs=["free"])
add("conflicts", "with filters", ["11/19/2031 @ 09:00 -> 11/19/2031 @ 12:00 {1W} |Class", "11/19/2031 @ 10:00 -> 11/19/2031 @ 11:00|Call", "11/19/2031 @ 10:30 -> 11/19/2031 @ 13:00|Walk"],
    ["--conflicts", *NOVEMBER, "--filter-type", "apt"], ["--conflicts", *NOVEMBER, "--filter-pattern", "^C"], ["--conflicts", *NOVEMBER, "--filter-pattern", "Class", "--filter-invert"], ["--conflicts", *NOVEMBER, "--filter-pattern", "Walk"])
add("conflicts", "filtered by tag", ["11/19/2031 @ 09:00 -> 11/19/2031 @ 12:00|Class +school", "11/19/2031 @ 10:00 -> 11/19/2031 @ 11:00|Call", "11/19/2031 @ 10:30 -> 11/19/2031 @ 13:00|Walk +school"], ["--conflicts", *NOVEMBER, "--filter-tag", "school"], needs=["tags"])
add("conflicts", "closed days", ["11/20/2031 @ 09:00 -> 11/20/2031 @ 10:00 {1D -> 11/23/2031} |Desk +office", "11/20/2031 @ 09:30 -> 11/20/2031 @ 10:30 {1D -> 11/23/2031} |Gym", "11/21/2031 [1] Holiday +closed"], ["--conflicts", *NOVEMBER], needs=["closed"])
add("conflicts", "moved occurrences", ["11/24/2031 @ 09:00 -> 11/24/2031 @ 10:00 {1D -> 11/27/2031 ~11/25/2031=11/26/2031@09:30} |Desk", "11/25/2031 @ 09:00 -> 11/25/2031 @ 10:00|Doctor"], ["--conflicts", *NOVEMBER], needs=["moves"])
add("conflicts", "masked descriptions decide the order", ["11/28/2031 @ 09:00 -> 11/28/2031 @ 10:00|Zoo +private", "11/28/2031 @ 09:00 -> 11/28/2031 @ 10:00|Cinema", "11/29/2031 @ 09:00 -> 11/29/2031 @ 10:00|Ale +private", "11/29/2031 @ 09:00 -> 11/29/2031 @ 10:00|Bank"],
    ["--conflicts", "--mask", *NOVEMBER], ["--conflicts", *NOVEMBER], needs=["mask"])

# ------------------------------------------------------------------ 7 moving and undoing

SKATING_LINE = "12/01/2031 @ 17:00 -> 12/01/2031 @ 18:00 {1W -> 01/26/2032 !12/22/2031} |Skating"
LAUNDRY_LINE = "12/02/2031 [1] {1W} Laundry"
RINK = [LAUNDRY_LINE, "12/06/2031 [1] {1Y} Anniversary", SKATING_LINE, "12/05/2031 @ 20:00 -> 12/05/2031 @ 23:00 {1M} |Quiz night",      # in calcurse's order
        "12/03/2031 @ 09:00 -> 12/03/2031 @ 10:00|Haircut", "12/04/2031 [1] Market"]
RINK_TODO = ["[1] Wax skis", "[-2] Gifts"]
SKATING, LAUNDRY = hash_of(SKATING_LINE), hash_of(LAUNDRY_LINE)
UNDO, NO_UNDO = {"args": ["--undo"]}, fails("--undo")


def moves(line: str, *days) -> list:
    """--move for the same item several times: its hash changes each time."""
    steps = []
    for day in days:
        steps.append({"args": ["--move", f"{hash_of(line)}~{day}"]})
        line = model.run({"apts": line + "\n", "todo": ""}, steps[-1]["args"])[2]["apts"][:-1]
    return steps


add("undo", "an appointment", RINK, *moves(SKATING_LINE, "12/08/2031=12/09/2031@16:30", "01/05/2032=01/05/2032@07:00"), UNDO, UNDO, NO_UNDO, todo=RINK_TODO)
add("undo", "an event", RINK, *moves(LAUNDRY_LINE, "12/16/2031=12/18/2031", "12/02/2031=11/30/2031"), UNDO, UNDO, NO_UNDO)
add("undo", "moved again: the new move replaces the old", RINK, *moves(SKATING_LINE, "12/08/2031=12/09/2031@16:30", "12/15/2031=12/16/2031@17:00", "12/08/2031=12/11/2031@10:00"), UNDO)
add("undo", "back to where the rule has it", RINK, *moves(SKATING_LINE, "12/08/2031=12/09/2031@16:30", "12/08/2031=12/08/2031@17:00"), *moves(LAUNDRY_LINE, "12/09/2031=12/10/2031", "12/09/2031=12/09/2031"))
CROWD = RINK + ["12/07/2031 [1] Advent", "12/08/2031 [1] Fog", "12/09/2031 [1] Ice", "12/10/2031 [1] Thaw", "12/11/2031 [1] Hail", "12/12/2031 [1] Sleet", "12/13/2031 [1] Frost", "12/14/2031 [1] Mist"]
prefix = shortest(SKATING_LINE, CROWD + RINK_TODO)
assert len(prefix) > 1, "another item has to share the beginning"
add("undo", "the beginning of a hash, and too little of it", CROWD, fails("--move", f"{prefix[:-1]}~12/08/2031=12/09/2031@16:30"), ["--move", f"{prefix}~12/08/2031=12/09/2031@16:30"], UNDO, todo=RINK_TODO)
add("undo", "no such item, or one that doesn't repeat", RINK, *(fails("--move", f"{h}~12/08/2031=12/09/2031@16:30") for h in ("ffffffffffff", SKATING[:-1] + "x", hash_of(RINK[4]), hash_of(RINK_TODO[0]))), fails("--move", f"{hash_of(RINK[5])}~12/04/2031=12/05/2031"),
    ["--move", f"{SKATING}~12/08/2031=12/09/2031@16:30"], todo=RINK_TODO)
add("undo", "no occurrence on that date", RINK, *(fails("--move", f"{SKATING}~{d}=12/09/2031@16:30") for d in ("12/09/2031", "12/22/2031", "02/02/2032", "11/24/2031")), fails("--move", f"{LAUNDRY}~12/10/2031=12/11/2031"),
    ["--move", f"{SKATING}~01/26/2032=02/02/2032@17:00"], ["--move", f"{LAUNDRY}~12/09/2031=12/10/2031"])
add("undo", "dates and times that don't exist", RINK, *(fails("--move", f"{SKATING}~{m}") for m in ("12/08/2031=02/30/2032@10:00", "12/08/2031=13/01/2031@10:00", "12/08/2031=12/09/2031@24:00", "12/08/2031=12/09/2031@10:60", "12/32/2031=12/09/2031@10:00",
                                                                                                   "12/08/2031=02/29/2031@10:00", "12/08/2031", "12/08/2031=12/09/2031@10:00 more")),
    ["--move", f"{SKATING}~12/08/2031=02/29/2032@23:59"])
add("undo", "a time where there must be none, none where there must be one", RINK, fails("--move", f"{SKATING}~12/08/2031=12/09/2031"), fails("--move", f"{LAUNDRY}~12/09/2031=12/10/2031@10:00"),
    ["--move", f"{SKATING}~12/08/2031=12/09/2031@00:00"], ["--move", f"{LAUNDRY}~12/09/2031=12/10/2031"])
add("undo", "closed days don't matter", ["12/01/2031 @ 09:00 -> 12/01/2031 @ 10:00 {1D} |Desk +office", "12/03/2031 [1] Holiday +closed", "12/05/2031 [1] Strike +closed"],
    ["--move", f"{hash_of('12/01/2031 @ 09:00 -> 12/01/2031 @ 10:00 {1D} |Desk +office')}~12/03/2031=12/05/2031@12:00"], ["-F", "--filter-type", "recur-apt"], UNDO, UNDO)
add("undo", "every changing command, and back", RINK, ["-P", "--filter-type", "todo"], ["-F", "--filter-pattern", "a"], imports(vevent("DTSTART;VALUE=DATE:20311224", "SUMMARY:Goose"), ["BEGIN:VTODO", "PRIORITY:3", "SUMMARY:Pluck it", "END:VTODO"]),
    ["--move", f"{LAUNDRY}~12/09/2031=12/10/2031"], UNDO, UNDO, UNDO, UNDO, NO_UNDO, todo=RINK_TODO)
add("undo", "nothing changed is nothing to undo", RINK, ["-F", "--filter-pattern", "."], ["-P", "--filter-pattern", "Zebra"], ["-Q", "--from", "12/01/2031"], ["-G"], NO_UNDO, ["-P", "--filter-pattern", "Market"], ["-P", "--filter-pattern", "Market"],
    fails("--move", "ffffffffffff~12/08/2031=12/09/2031@16:30"), UNDO, NO_UNDO, todo=RINK_TODO)
add("undo", "the very bytes of an untidy file", ["12/06/2031 [1] {1Y} Anniversary", "12/04/2031 [1] Market", "12/01/2031 @ 17:00 -> 12/01/2031 @ 18:00 {1W !12/22/2031 !12/15/2031} |Skating"], ["-P", "--filter-pattern", "Market"], UNDO, NO_UNDO, todo=["[4] Late", "[1] Early"])
add("undo", "somebody edited a file since", RINK, ["-P", "--filter-pattern", "Market"], {**NO_UNDO, "edit": {"apts": ["12/01/2031 [1] Something else"]}}, {**UNDO, "edit": {"apts": [line for line in RINK if "Market" not in line]}}, todo=RINK_TODO)
add("undo", "somebody edited the other file since", RINK, ["-P", "--filter-pattern", "Market"], {**NO_UNDO, "edit": {"todo": ["[1] Wax skis", "[-2] Gifts", "[3] New"]}}, {**UNDO, "edit": {"todo": RINK_TODO}}, todo=RINK_TODO)
add("undo", "changed again after an undo", RINK, ["-P", "--filter-pattern", "Market"], ["-P", "--filter-pattern", "Haircut"], UNDO, ["-P", "--filter-pattern", "Quiz"], UNDO, UNDO, NO_UNDO, todo=RINK_TODO)
LETTERS = [f"12/{d:02}/2031 [1] Door {chr(96 + d)}" for d in range(1, 25)]
add("undo", "twenty-two changes and all the way back", LETTERS + ["12/28/2031 [1] {1W} Bins"], *(["-P", "--filter-pattern", f"Door {chr(96 + d)}"] for d in range(1, 22)), {"args": ["--move", f"{hash_of('12/28/2031 [1] {1W} Bins')}~01/04/2032=01/05/2032"]}, *[UNDO] * 22, NO_UNDO)
add("undo", "filters and imports save as before", RINK, ["-F", "--filter-type", "recur,todo"], imports(vevent("DTSTART:20311224T180000", "DTEND:20311224T200000", "SUMMARY:Goose", "RRULE:FREQ=YEARLY")), ["-P", "--filter-pattern", "Goose"], todo=RINK_TODO, today=True)

# ------------------------------------------------------------------ 8 iCalendar

EXPORT = {"args": ["-x"], "ical": True}
BAND = "01/06/2032 @ 19:00 -> 01/06/2032 @ 21:00 {1W -> 02/24/2032 !01/20/2032%s} |Band practice%s"
RENT = "01/01/2032 [1] {1M%s} Rent%s"
add("ical", "categories of all five kinds", [BAND % ("", " +music +band"), RENT % ("", " +home"), "01/08/2032 @ 10:00 -> 01/08/2032 @ 11:00|+work Review +q1", "01/09/2032 [1] Fair +x +y +x", "01/10/2032 [1] Tea"], EXPORT, todo=["[1] Strings +music", "[2] Nothing"])
add("ical", "what is no category", ["01/10/2032 [1] C++ +Not +3 a+b +ok", "01/11/2032 [1] +no, +Music"], EXPORT, needs=["tags"])
add("ical", "a moved appointment", [BAND % (" ~01/13/2032=01/14/2032@18:30 ~02/03/2032=01/02/2032@20:00", " +music")], EXPORT, {"args": ["-x", "--export-uid"], "ical": True})
add("ical", "a moved event", [RENT % (" ~02/01/2032=02/02/2032", "")], EXPORT)
add("ical", "only moves with an effect are written", [BAND % (" ~01/14/2032=01/15/2032@18:30 ~01/20/2032=01/21/2032@19:00 ~03/02/2032=03/03/2032@19:00", ""), RENT % (" ~02/01/2032=02/02/2032 ~02/03/2032=02/04/2032", "")], EXPORT)
add("ical", "closed days stay out of exports", ["01/05/2032 @ 09:00 -> 01/05/2032 @ 10:00 {1D ~01/07/2032=01/08/2032@09:00} |Desk +office", "01/08/2032 [1] Holiday +closed"], EXPORT)
add("ical", "masked", [BAND % (" ~01/13/2032=01/14/2032@18:30", " +music +private"), "01/08/2032 @ 10:00 -> 01/08/2032 @ 11:00|Review +q1 +private", "01/09/2032 [1] Fair +x"], {"args": ["-x", "--mask"], "ical": True}, needs=["mask"])
add("ical", "exports without tags and moves as before", [BAND % ("", ""), RENT % (" !03/01/2032", ""), "01/08/2032 @ 10:00 -> 01/08/2032 @ 11:00!Review; late, long", "01/09/2032 [1] Fair"], ["-x"], ["-x", "--export-uid"], ["--export=pcal", "--filter-type", "event,apt"], todo=["[1] Strings", "[-3] Done"], today=True)


def band(*more, start="20320106T190000", text="Band practice", length="DURATION:PT2H", uid="band-1") -> list:
    return vevent(*([f"UID:{uid}"] if uid else []), f"DTSTART:{start}", length, f"SUMMARY:{text}", *more)


WEEKLY = "RRULE:FREQ=WEEKLY;UNTIL=20320224T190000"
add("ical", "categories read", [], imports(
    vevent("DTSTART;VALUE=DATE:20320110", "SUMMARY:Fair", "CATEGORIES:Work"), vevent("DTSTART;VALUE=DATE:20320111", "SUMMARY:Fair +work", "CATEGORIES:WORK,Family Time,q1"),
    vevent("DTSTART;VALUE=DATE:20320112", "SUMMARY:Fair", "CATEGORIES:3rd,Über,a.b,-x,ok-2,,Ok-2"), vevent("CATEGORIES:first", "DTSTART;VALUE=DATE:20320113", "SUMMARY:Fair"),
    vevent("DTSTART:20320114T100000", "DTEND:20320114T110000", "SUMMARY:Visit work", "CATEGORIES:work"), ["BEGIN:VTODO", "PRIORITY:2", "SUMMARY:Call", "CATEGORIES:Family Time", "END:VTODO"]), todo=["[1] Old +thing"])
add("ical", "an override after its item", [], imports(band(WEEKLY), band("RECURRENCE-ID:20320113T190000", start="20320114T183000")), imports(vevent("UID:rent", "DTSTART;VALUE=DATE:20320101", "SUMMARY:Rent", "RRULE:FREQ=MONTHLY"),
    vevent("UID:rent", "RECURRENCE-ID;VALUE=DATE:20320201", "DTSTART;VALUE=DATE:20320202", "SUMMARY:Rent"), empty=True))
add("ical", "overrides before their item", [], imports(band("RECURRENCE-ID:20320127T190000", start="20320126T190000"), band("RECURRENCE-ID:20320113T190000", start="20320113T080000"), band(WEEKLY)))
add("ical", "an override that keeps its start", [], imports(band(WEEKLY), band("RECURRENCE-ID:20320113T190000", start="20320113T190000"), band("RECURRENCE-ID:20320127T190000", start="20320127T200000")))
add("ical", "another description or duration: an item of its own", [], imports(band(WEEKLY), band("RECURRENCE-ID:20320113T190000", start="20320114T183000", text="Band concert"),
    band("RECURRENCE-ID:20320127T190000", start="20320127T190000", length="DURATION:PT3H"), band("RECURRENCE-ID:20320203T190000", start="20320204T190000", length="DTEND:20320204T210000")))
add("ical", "categories count when descriptions are compared", [], imports(band(WEEKLY, "CATEGORIES:music"), band("RECURRENCE-ID:20320113T190000", "CATEGORIES:Music", start="20320114T183000"), band("RECURRENCE-ID:20320127T190000", start="20320128T190000"),
    band("RECURRENCE-ID:20320203T190000", start="20320204T190000", text="Band practice +music")))
add("ical", "overrides without an item or an occurrence", [], imports(band(WEEKLY, "EXDATE:20320120T190000"), band("RECURRENCE-ID:20320113T190000", start="20320114T183000", uid="other"), band("RECURRENCE-ID:20320120T190000", start="20320121T190000"),
    band("RECURRENCE-ID:20320122T190000", start="20320123T190000"), band("RECURRENCE-ID:20320302T190000", start="20320303T190000"), band("RECURRENCE-ID:20320127T190000", start="20320128T190000")))
add("ical", "each override finds its own item", [], imports(band(WEEKLY), band("RECURRENCE-ID:20320113T190000", start="20320115T190000", uid="band-2", text="Choir"), band(WEEKLY, uid="band-2", text="Choir"), band("RECURRENCE-ID:20320113T190000", start="20320114T190000")))
add("ical", "items that are already there are left alone", [BAND % ("", "")], imports(band("RECURRENCE-ID:20320113T190000", start="20320114T183000", uid=hash_of(BAND % ("", ""))), ), ["-Q", "--from", "01/13/2032", "--days", "2"])
add("ical", "import without tags and overrides as before", ["01/02/2032 [1] Old"], imports(band(WEEKLY), band("RRULE:FREQ=DAILY;COUNT=5", "EXDATE:20320108T190000", start="20320107T190000", uid="n"), vevent("DTSTART;VALUE=DATE:20320110", "SUMMARY:Fair\\, big")), todo=["[1] Old"], today=True)
add("ical", "there and back", [BAND % (" ~01/13/2032=01/14/2032@18:30 ~02/03/2032=01/02/2032@20:00", " +music"), RENT % (" ~02/01/2032=02/02/2032", " +home"), "01/08/2032 @ 10:00 -> 01/08/2032 @ 11:00!+work Review; q1, q2"], EXPORT, {"args": ["-q", "-i", "-"], "pipe": 0, "empty": True}, ["-G"])
