"""What a run's checks add up to.

A check in problem.json may have a `kind`; a problem uses one kind at most, next to guards:

    milestone   one part of a large job. It counts on its own, and only complete (exit 0).
    requirement one thing that the user needs from a small job. It counts like a milestone.
    levels      one measured number against thresholds: the check ends with a line
                `level 2 of 5: 2.27 bytes per reading, 48% of the way` and exits 0 once it
                could measure.
    guard       something that works before the agent starts. It brings no point, because doing
                nothing passes it; when it breaks, nothing else counts either.

Next to milestones and levels stands a share in percent, so that a near miss shows: how many
hidden tests pass. Every milestone weighs the same, however many tests it has, and those that
pass before any work ("free" in problem.json) don't count. For levels the check says it.
Results from before v2.1 of the problems have none.

Checks without a kind, next to some with one, are shown but don't count. In a problem
without kinds every check counts, as in all problems before v2.0.
"""
from __future__ import annotations

import re

KINDS = ("milestone", "levels", "requirement", "guard")
EARLY_SECS = 3 * 3600      # reports of longer runs say how far they were by then: as long as a job in 16g-medium has
CASES = re.compile(r"(\d+) passed(?:, (\d+) failed)?")
LEVEL = re.compile(r"^level (\d+) of (\d+)\b", re.M)
WAY = re.compile(r"\b(\d+)% of the way\b")


def problems_with(checks: list[dict]) -> str:
    """What is wrong with the kinds in a problem's checks ('' if nothing)."""
    kinds = {c["kind"] for c in checks if "kind" in c}
    unknown = sorted(str(k) for k in kinds if k not in KINDS)
    if unknown:
        return f"unknown check kind {', '.join(unknown)} (one of {', '.join(KINDS)})"
    if kinds == {"guard"}:
        return "guards alone: a problem needs checks that give points too"
    kinds -= {"guard"}
    if len(kinds) > 1:
        return f"checks of different kinds ({', '.join(sorted(kinds))}): a problem uses one"
    if kinds == {"levels"} and sum(1 for c in checks if c.get("kind")) > 1:
        return "two checks with levels: a problem has one measured number"
    return ""


def kind(checks: list[dict]) -> str:
    return next((c["kind"] for c in checks if c.get("kind") and c["kind"] != "guard"), "")


def counted(checks: list[dict]) -> list[dict]:
    """The checks that give the points: those with a kind, or all if none has one."""
    return [c for c in checks if c.get("kind") and c["kind"] != "guard"] or checks


def broken(checks: list[dict]) -> list[dict]:
    """The guards that failed: what worked before the agent came and doesn't any more."""
    return [c for c in checks if c.get("kind") == "guard" and not c.get("passed")]


def cases(check: dict) -> tuple[int, int] | None:
    """(passed, total) from a summary like `11 passed, 1 failed`."""
    m = CASES.search(check.get("summary") or "")
    return (int(m.group(1)), int(m.group(1)) + int(m.group(2) or 0)) if m else None


def level(check: dict) -> tuple[int, int]:
    """(level reached, levels there are); (0, 0) if the check could not measure."""
    m = LEVEL.search(check.get("summary") or "")
    return (int(m.group(1)), int(m.group(2))) if m and check.get("passed") else (0, 0)


def measured(check: dict) -> str:
    """What a check with levels measured: "2.27 bytes per reading"."""
    return re.sub(r"^level \d+ of \d+:?\s*|, \d+% of the way\b", "", check.get("summary") or "")


def reached(checks: list[dict]) -> tuple[int, int]:
    """(reached, possible): milestones, levels, requirements or plain checks; 0 reached with a broken guard."""
    ours = counted(checks)
    got, of = level(ours[0]) if kind(checks) == "levels" else (sum(1 for c in ours if c.get("passed")), len(ours))
    return (0 if broken(checks) else got), of


def share(checks: list[dict]) -> int | None:
    """The percentage next to the milestones or the level; None in results that don't have one."""
    ours = counted(checks)
    if kind(checks) == "levels":
        way = WAY.search(ours[0].get("summary") or "")
        part = int(way.group(1)) / 100 if way else None
    elif kind(checks) == "milestone" and all("free" in c for c in ours):
        part = sum(_part(c) for c in ours) / len(ours)
    else:
        return None
    if part is None or broken(checks):
        return None if part is None else 0
    return round(100 * part) if full(checks) else min(99, round(100 * part))


def _part(check: dict) -> float:
    """How much of one milestone is there, from 0 to 1. A check that didn't get to its tests found nothing."""
    if check.get("passed"):
        return 1
    passed, total = cases(check) or (0, 0)
    return max(0, passed - check["free"]) / (total - check["free"]) if total > check["free"] else 0


def allowed_longer(info: dict) -> bool:
    """May this run take longer than EARLY_SECS? If not, its result says how far it was by then."""
    return not info.get("max_minutes") or info["max_minutes"] * 60 > EARLY_SECS


def reached_within(checks: list[dict], seconds: float) -> int:
    """How many milestones, or which level, were reached in the first `seconds` of the run."""
    ours = counted(checks)
    if kind(checks) == "levels":
        return max((n for s, n in ours[0].get("first") or [] if s <= seconds), default=0)
    return sum(1 for c in ours if c.get("first") and c["first"][0][0] <= seconds)


def full(checks: list[dict]) -> bool:
    """Everything that counts was reached, and no guard broke."""
    got, of = reached(checks)
    return bool(of) and got == of


def text(checks: list[dict]) -> str:
    """`2/6 milestones, 53%`, `level 2/5, 48%`, `4/7 requirements`, `2/3 pass`."""
    got, of = reached(checks)
    what, part = kind(checks), share(checks)
    more = "" if part is None else f", {part}%"
    if what == "milestone":
        return f"{got}/{of} milestones{more}"
    if what == "levels":
        return f"level {got}/{of}{more}" if of else "not measured"
    if what == "requirement":
        return f"{got}/{of} requirements"
    return f"{got}/{of} pass"


def hidden(checks: list[dict]) -> dict | None:
    """The hidden tests of a problem without kinds: its last check, unless that is the project's own."""
    return next((c for c in reversed(checks) if c.get("name") != "make test"), None)


def points(checks: list[dict]) -> tuple[int, int] | None:
    """(got, of) for tables: the milestones, levels or requirements reached, else the hidden
    tests passed. None if nothing could be counted."""
    if kind(checks):
        got, of = reached(checks)
        return (got, of) if of else None
    last = hidden(checks)
    return cases(last) if last else None


def unit(checks: list[dict]) -> str:
    """What points() counts: "milestones", "levels", "requirements" or "tests"."""
    return {"milestone": "milestones", "levels": "levels", "requirement": "requirements"}.get(kind(checks), "tests")


def words(checks: list[dict]) -> str:
    """The result as the start of a sentence: "2 of 6 milestones and 53% of the hidden tests",
    "Level 2 of 5, 48% of the way", "4 of 7 requirements met", "16 of 20 hidden tests passed"."""
    what, found, part = kind(checks), points(checks), share(checks)
    if what == "levels":
        return "Level {} of {}".format(*found) + (f", {part}% of the way" if part is not None else "") if found else "Not measured"
    if what:
        result = "{} of {} ".format(*found) + ("milestones" if what == "milestone" else "requirements met")
        result += f" and {part}% of the hidden tests" if part is not None else ""
        lost = ", ".join(c["name"] for c in broken(checks))
        return result + (f", because this broke: {lost}" if lost else "")
    failed = [c["name"] for c in checks if not c.get("passed")]
    if not found:
        return f"Failed: {', '.join(failed)}" if failed else "Every check passed"
    others = [name for name in failed if name != hidden(checks)["name"]]
    return "{} of {} hidden tests passed".format(*found) + (f", but {', '.join(others)} failed" if others else "")


def missing(checks: list[dict]) -> list[dict]:
    """What broke, and what counts and wasn't reached. For levels only the first: how far it got is the result."""
    return broken(checks) + ([] if kind(checks) == "levels" else [c for c in counted(checks) if not c.get("passed")])
