"""`bonsai eval list <problem>`: what a problem is, from its own files.

Everything shown is read from what is already there: problem.json, PROMPT.md and the
check/ folder of the problem, the suites that name it, and run.json of the runs that
exist. Nothing is run and nothing is written. A suite is shown by suites.list_suite.
"""
from __future__ import annotations

import re
import statistics
from pathlib import Path

from bonsai import ui
from bonsai.config import Settings, machine_tag_of
from . import names, scoring, suites
from .collection import LEGACY_DIR, EvalError, load_problem, problem_names, read_info, run_dirs

SCORED_BY = {"milestone": "milestones reached", "levels": "level reached",
             "critical": "critical requirements: solved when all of them hold"}
DIFFICULTY = re.compile(r"^(easy|medium|hard|easy-medium|medium-hard|easy to medium|medium to large)\s*:\s*",
                        re.I)


def _wrap(text: str, indent: int = 4) -> None:
    """Prose, indented, in lines of at most 100 columns."""
    for line in ui.wrap(" " * indent + " ".join(text.split()), min(ui.width(), 100)):
        ui.say(line)


def _split_description(text: str) -> tuple[str, str]:
    """'medium: RFC 6901 …' → ('medium', 'RFC 6901 …')."""
    m = DIFFICULTY.match(text or "")
    return (m.group(1).lower(), text[m.end():]) if m else ("", text or "")


def _prompt_lead(path: Path, limit: int = 500) -> tuple[str, int]:
    """The prompt's first paragraphs, up to about `limit` characters, and its length in words."""
    try:
        text = path.read_text(errors="replace")
    except OSError:
        return "", 0
    paragraphs = [p for p in re.split(r"\n\s*\n", text.strip()) if p.strip() and not p.lstrip().startswith("#")]
    lead = ""
    for p in paragraphs:
        if lead and len(lead) + len(p) > limit:
            break
        lead = (lead + " " if lead else "") + " ".join(p.split())
    return (lead if len(lead) <= limit else lead[:limit - 1].rsplit(" ", 1)[0] + " …"), len(text.split())


def _problem_runs(root: Path, name: str, legacy: bool = False) -> list[tuple[Path, dict]]:
    out = []
    for rdir in run_dirs(root, legacy):
        try:
            info = read_info(rdir)
        except (OSError, ValueError):
            continue
        if info.get("problem") == name:
            out.append((rdir, info))
    return out


def _hidden_total(runs: list[tuple[Path, dict]]) -> dict[str, int]:
    """How many tests each check counts, from the newest run whose summary says
    `N passed, M failed` (problem.json doesn't record it)."""
    out: dict[str, int] = {}
    for _, info in runs:
        for c in info.get("checks") or []:
            found = scoring.cases(c)
            if found and c.get("name") not in out:
                out[c["name"]] = found[1]
    return out


def _who(info: dict) -> str:
    who = names.setup(info)
    note = names.problems_note(info)
    return f"{who} · {names.harness_of(info)}" + (f" · {note}" if note else "")


def _passed_all(info: dict) -> bool:
    return scoring.full(info.get("checks") or [])


def _results(runs: list[tuple[Path, dict]]) -> None:
    """One row per machine, mode and setup: runs, how many passed every check, median time."""
    groups: dict[tuple, list[dict]] = {}
    for _, info in runs:
        if info.get("status") not in suites.DONE:
            continue
        machine = info.get("machine_tag") or (machine_tag_of(info["machine"]) if info.get("machine") else "unknown")
        key = (machine, info.get("mode") or "?", _who(info))
        groups.setdefault(key, []).append(info)
    if not groups:
        ui.hint("no finished run yet")
        return
    rows = []
    for (machine, mode, who), infos in sorted(groups.items(), key=lambda kv: (-len(kv[1]), kv[0])):
        ok = sum(1 for i in infos if _passed_all(i))
        secs = [i.get("seconds") or (i.get("metrics") or {}).get("seconds") for i in infos]
        secs = [s for s in secs if s]
        verdict = f"{ok}/{len(infos)}"
        rows.append([machine, mode, who, str(len(infos)),
                     ui.leaf(verdict) if ok == len(infos) else ui.warn_text(verdict) if ok else ui.error_text(verdict),
                     ui.duration(statistics.median(secs)) if secs else "–"])
    ui.table(["machine", "mode", "setup", "runs", "all checks", "median time"], rows[:10], align="lllrrr", indent=4)
    if len(rows) > 10:
        ui.hint(f"and {len(rows) - 10} more setups: bonsai eval list")


def _used_by(root: Path, name: str, settings: Settings) -> list[str]:
    out = []
    for s in suites.names(root):
        try:
            suite = suites.parse(root, s, settings)
        except EvalError:
            continue
        lines = [e for e in suite.entries if e.problem == name]
        if lines:
            out.append(f"{s} {ui.muted('×' + str(len(lines)))}" if len(lines) > 1 else s)
    return out


def problem_info(root: Path, name: str, settings: Settings) -> int:
    """`bonsai eval list <problem>`."""
    pdir, spec = load_problem(root, name)
    level, what = _split_description(spec.get("description", ""))
    ui.title(f"problem {name}" + (f"  {ui.muted(level)}" if level else ""))
    _wrap(what)
    ui.say("")
    runs, older = _problem_runs(root, name), _problem_runs(root, name, legacy=True)
    where = "runs/"
    if name not in problem_names(root):     # a retired problem: its older runs are its results
        runs, older, where = runs + older, [], f"runs/ and runs/{LEGACY_DIR}/"
    repo = spec.get("repo", "")
    if repo and not re.match(r"[a-z]+://|git@", repo):
        folder = pdir / repo
        files = [p for p in folder.rglob("*") if p.is_file()] if folder.is_dir() else []
        source = f"{repo}/ in the problem folder, {len(files)} files, commit {spec.get('commit', '?')}"
    else:
        source = f"{repo} at {spec.get('commit', '?')}"
    totals = _hidden_total(runs + older)   # test counts: any run will do
    checks = [c.get("name", "?") + (ui.muted(f" ({totals[c.get('name')]})") if c.get("name") in totals else "")
              for c in spec.get("checks") or []]
    limit = spec.get("max_minutes")
    rows = [("source", source),
            ("checks", ", ".join(checks) or ui.muted("none")),
            *([("scored by", SCORED_BY[scoring.kind(spec["checks"])])] if scoring.kind(spec.get("checks") or []) else []),
            ("may change", ", ".join(spec.get("allowed_files") or []) or ui.muted("anything")),
            ("sessions", f"at most {spec['max_iter']} in multi mode" if spec.get("max_iter") else "–"),
            *([("local ports", f"{names.port_list(spec['local_ports'])}, open in both sandboxes")]
              if spec.get("local_ports") else []),
            ("time limit", ui.duration(limit * 60) if limit else ui.muted("24 h (the default)"))]
    if (pdir / "check" / "reference.patch").is_file():
        patch = (pdir / "check" / "reference.patch").read_text(errors="replace").splitlines()
        added = sum(1 for line in patch if line.startswith("+") and not line.startswith("+++"))
        rows.append(("reference", f"check/reference.patch, {added} lines added"))
    used = _used_by(root, name, settings)
    if used:
        rows.append(("in suites", ", ".join(used)))
    ui.kv(rows)
    lead, words = _prompt_lead(pdir / (spec.get("prompt") or "PROMPT.md"))
    if lead:
        prompt_file = spec.get("prompt") or "PROMPT.md"
        ui.heading("The prompt  " + ui.muted(f"{words} words, {prompt_file}"))
        for line in ui.wrap(lead, min(ui.width(), 100) - 6):
            ui.say("    " + ui.muted("│ ") + line)
    ui.heading(f"Results  {ui.muted(f'{len(runs)} runs in {where}')}" if runs else "Results")
    _results(runs)
    if older:
        ui.hint(f"and {len(older)} older ones: runs/{LEGACY_DIR}/README.md")
    ui.say("")
    ui.hint(f"try it:  bonsai eval run {name} --dry-run      validate its checks:  bonsai eval check {name}")
    ui.say("")
    return 0
