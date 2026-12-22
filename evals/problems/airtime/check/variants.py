#!/usr/bin/env python3
"""Planners with one deliberate mistake each: every mistake has to cost its own part, and no other.

    variants.py [WORD]      try them all, or those whose name or part contains WORD

Each is the reference with one place changed. A few mistakes cost two or three parts,
because the prompt repeats the rule there; they say so.
"""
from __future__ import annotations

import contextlib
import io
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.dont_write_bytecode = True
import run  # noqa: E402

PLAN, DATES, IMPORT, STORE, PAGES, SERVER = (
    "lib/plan.js", "lib/dates.js", "lib/import.js", "lib/store.js", "lib/pages.js", "server.js")

FIRST_PORT = 4300        # one for each planner, away from those of a check that runs at the same time

# (part or parts it costs, the mistake, file, old, new)
VARIANTS = [
    ("shows", "the title keeps its spaces", PLAN, "return { key, title: trimmed, host };", "return { key, title, host };"),
    ("shows", "60 characters with the spaces", PLAN, "|| trimmed.length > 60", "|| title.length > 60"),
    ("shows", "a host that is no text is accepted", PLAN, "if (typeof host !== 'string') throw invalid('host must be a text');", ""),
    ("shows", "broken JSON gives 500", SERVER, "throw new Refusal(400, 'the request is not valid JSON');", "throw new Error('JSON');"),
    ("shows", "lists in the order of saving", PLAN, ".map((name) => plan[name]).sort(byKey);", ".map((name) => plan[name]);"),
    ("shows", "capital letters in keys", PLAN, "/^[a-z0-9-]+$/", "/^[A-Za-z0-9-]+$/"),
    ("shows history drafts", "changes are saved a little later", STORE, "    appendFileSync(this.file, `${JSON.stringify(event)}\\n`);",
     "    setTimeout(() => appendFileSync(this.file, `${JSON.stringify(event)}\\n`), 400);"),
    ("shows history drafts", "nothing is saved", STORE, "    appendFileSync(this.file, `${JSON.stringify(event)}\\n`);", ""),

    ("slots", "until is not included", PLAN, "parseDate(slot.until) + DAY - 1", "parseDate(slot.until) - 1"),
    ("slots specials", "the day before is forgotten", PLAN, "if (start + slot.minutes <= begin ||",
     "if (start < Math.ceil(begin / DAY) * DAY ||"),
    ("slots", "a show in use can be deleted", PLAN, "...items(plan, 'slot'), ", ""),
    ("slots", "minutes as a text are accepted", PLAN, "if (!Number.isInteger(value) ||", "if (!Number.isInteger(Number(value)) ||"),
    ("slots", "until before from is accepted", PLAN, "if (until < from) throw invalid('until is before from');", ""),
    ("slots", "dates that don't exist roll over", DATES, " || new Date(ms).toISOString().slice(0, 10) !== text", ""),
    ("slots", "weeks are counted from 1970", PLAN, "const before = Math.max(0, Math.floor((begin - slot.minutes - first) / step));",
     "const before = Math.max(0, Math.floor((begin - slot.minutes - first) / step));\n"
     "    if (Math.floor((first / DAY + 3) / 7) % slot.every) continue;"),
    ("slots", "days are counted in local time", PLAN, "({ start, end, on }) => ({\n    start: formatMoment(start),",
     "({ start, end, on }) => ({\n    start: formatMoment(start + (new Date(date * 60000).getTimezoneOffset() "
     "- new Date((date + DAY) * 60000).getTimezoneOffset())),"),

    ("pages", "text isn't escaped", PAGES, "text.replace(/[&<>\"']/g, (c) => ENTITIES[c])", "text"),
    ("pages", "text is escaped twice", PAGES, "(c) => ENTITIES[c]);", "(c) => ENTITIES[c]).replace(/&/g, '&amp;');"),
    ("pages", "on air one minute too long", PAGES, "now < end", "now <= end"),
    ("pages", "the time of day alone decides", PAGES, "start <= now && now < end",
     "start.slice(11) <= now.slice(11) && (now.slice(11) < end.slice(11) || end.endsWith('T00:00'))"),
    ("pages", "the form is empty after invalid input", SERVER, "showsPage(store.plan, entered, error.message)",
     "showsPage(store.plan, {}, error.message)"),
    ("pages", "the form answers 200", SERVER, "return [303, '', { Location: '/shows' }];", "return [200, showsPage(store.plan)];"),
    ("pages", "no host in the day", PAGES, "<td>${esc(host)}</td></tr>`;", "</tr>`;"),

    ("clashes", "only the first broadcasts are compared", PLAN, "+ 13 * 7 * DAY;", "+ 7 * DAY;"),
    ("clashes drafts", "touching is a clash", PLAN, "x < y + b.minutes && y < x + a.minutes", "x <= y + b.minutes && y <= x + a.minutes"),
    ("clashes", "until isn't looked at", PLAN, "while (x <= ra.last && y <= rb.last && ", "while ("),
    ("clashes", "skipped dates don't clash", PLAN, "if (x < y + b.minutes && y < x + a.minutes) return",
     "if (x < y + b.minutes && y < x + a.minutes && !a.skip.includes(formatMoment(x).slice(0, 10)) "
     "&& !b.skip.includes(formatMoment(y).slice(0, 10))) return"),
    ("clashes", "the start of the new slot is given", PLAN, "return Math.max(x, y);", "return x;"),
    ("clashes", "a slot clashes with its old version", PLAN, "if (other.key === slot.key) continue;",
     "if (other === slot) continue;"),
    ("clashes", "the first slot found, not the first moment", PLAN, "(found === null || at < found.at)", "found === null"),

    ("specials", "minutes are counted per day", PLAN, "const [from, to] = [begin - SHORTEST, end + SHORTEST];", "const [from, to] = [begin, end];"),
    ("specials", "short pieces stay", PLAN, "const SHORTEST = 10;", "const SHORTEST = 1;"),
    ("specials", "10 minutes are too few", PLAN, "piece.end - piece.start < SHORTEST", "piece.end - piece.start <= SHORTEST"),
    ("specials", "the earlier start wins", PLAN, "b.start - a.start ||", "a.start - b.start ||"),
    ("specials", "the rank isn't looked at", PLAN, "rank: special.rank, key", "rank: 1, key"),
    ("specials", "the last key wins", PLAN, "b.start - a.start || byKey(a, b);", "b.start - a.start || byKey(b, a);"),
    ("specials", "skipped dates hide what is on air then", PLAN, "skipped.has(Math.floor(start / DAY) * DAY)",
     "skipped.has(Math.floor(Math.max(start, begin + SHORTEST) / DAY) * DAY)"),
    ("specials", "a show in a special can be deleted", PLAN, ", ...items(plan, 'special')].some", "].some"),

    ("import", "the first slash", IMPORT, "lastIndexOf(' / ')", "indexOf(' / ')"),
    ("import", "empty lines aren't counted", IMPORT, "text.split('\\n').forEach", "text.split('\\n').filter((l) => trim(l)).forEach"),
    ("import", "a bad from line ends the last one", IMPORT, "    const [, from, until = null] = match;",
     "    const [, from, until = null] = match;\n    state.period = null;"),
    ("import", "every line is counted, not every slot", IMPORT, "Object.keys(changes).filter((name) => name.startsWith(`${kind}:`)).length;",
     "text.split('\\n').filter((l) => /^ *show /.test(l) === (kind === 'show') && /^ *(show|[A-Z])/.test(l)).length;"),
    ("import", "the end is always on the same day", IMPORT, "end > start ? end - start : end - start + DAY", "end - start"),
    ("import", "good lines are saved although others are bad", SERVER, "const { changes, ...counts } = readImport(target.plan, body);",
     "for (const line of body.split('\\n')) if (/^ *show /.test(line)) { try { target.change(readImport(target.plan, line).changes); }"
     " catch { /* bad */ } }\n    const { changes, ...counts } = readImport(target.plan, body);"),
    ("import", "until isn't kept", IMPORT, "state.period = { from, until };", "state.period = { from, until: null };"),

    ("history", "the same values are no change", SERVER, "change: (changes) => store.change(changes),",
     "change: (changes) => (Object.entries(changes).every(([n, i]) => JSON.stringify(store.plan[n]) === JSON.stringify(i ?? undefined))"
     " ? null : store.change(changes)),"),
    ("history", "undo takes back everything since", STORE, "    const before = this.plans[revision - 1];",
     "    const before = this.plans[revision - 1];\n    for (const n of Object.keys({ ...this.plan, ...before })) if (!names.includes(n)) names.push(n);"),
    ("history", "undo doesn't look for later changes", STORE, "[name, before[name] ?? null])), changes);",
     "[name, before[name] ?? null])), this.plan);"),
    ("history", "any later change stops an undo", STORE, "    const before = this.plans[revision - 1];",
     "    const before = this.plans[revision - 1];\n    const later = names.filter((n) => this.changes.slice(revision + 1).some((c) => n in c));\n"
     "    if (later.length) throw new Refusal(409, 'changed', { items: later });"),
    ("history", "looking back gives 404", STORE, "throw new Refusal(400, 'there is no such revision')", "throw new Refusal(404, 'there is no such revision')"),
    ("history", "X-Rev is the revision asked for", SERVER, "{ 'X-Rev': String(store.revision) }",
     "{ 'X-Rev': url.searchParams.get('rev') ?? String(store.revision) }"),
    ("history", "old days have today's titles", SERVER, "return [200, dayEntries(target.plan, dateOf(second))];",
     "return [200, dayEntries(target.plan, dateOf(second)).map((e) => ({ ...e, title: store.plan[`show:${e.show}`]?.title ?? e.title }))];"),
    ("history drafts", "a result that breaks a rule is saved", STORE, "if (!isSound(apply(this.plan, changes))) throw", "if (false) throw"),

    ("drafts", "a draft is a copy of the plan", STORE, "this.drafts.set(key, { changes: {}, base: {} });",
     "this.drafts.set(key, { changes: {}, base: {}, copy: this.plan });", STORE,
     "return apply(this.plan, this.draft(key).changes);", "return apply(this.draft(key).copy, this.draft(key).changes);"),
    ("drafts", "conflicts count from the opening", STORE, "this.drafts.set(key, { changes: {}, base: {} });",
     "this.drafts.set(key, { changes: {}, base: {}, copy: this.plan });", STORE,
     "draft.base[name] = this.plan[name] ?? null;", "draft.base[name] = draft.copy[name] ?? null;"),
    ("drafts", "conflicts count from the last change", STORE, "if (!Object.hasOwn(draft.base, name)) draft.base", "draft.base"),
    ("drafts", "the same values are no change in the draft", STORE, "changeDraft(key, changes) { ",
     "changeDraft(key, changes) { if (Object.entries(changes).every(([n, i]) => same(this.draftPlan(key)[n], i))) return; "),
    ("drafts", "another slot is a difference", PLAN, "[a[i].on?.show ?? null, b[j].on?.show ?? null];\n    const previous = out.at(-1);\n    if (x !== y) {",
     "[a[i].on?.show ?? null, b[j].on?.show ?? null];\n    const previous = out.at(-1);\n    if (a[i].on?.by !== b[j].on?.by) {"),
    ("drafts", "entries end at midnight", PLAN, "previous && previous.end === at && previous.live",
     "previous && previous.end === at && at % DAY !== 0 && previous.live"),
    ("drafts", "two slots of a show are two entries", PLAN, "if (previous && previous.end === at && previous.live === x && previous.draft === y) previous.end = until;\n      else ", ""),
    ("drafts", "the last date isn't included", SERVER, "from, to + DAY)", "from, to)"),
    ("drafts", "published drafts stay open", STORE, "if (type === 'close' || type === 'publish')", "if (type === 'close')"),
]


def changed(reference: Path, variant: tuple) -> dict:
    """{file: new text}; every old text has to occur exactly once."""
    texts: dict = {}
    edits = variant[2:]
    for file, old, new in zip(edits[::3], edits[1::3], edits[2::3]):
        text = texts.get(file) or (reference / file).read_text(encoding="utf-8")
        if text.count(old) != 1:
            raise ValueError(f"{variant[1]}: {text.count(old)} places in {file}")
        texts[file] = text.replace(old, new)
    return texts


def reference_copy(folder: Path) -> Path:
    """The starting material with reference.patch."""
    repo = folder / "reference"
    shutil.copytree(run.HERE.parent / "source", repo)
    subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
    subprocess.run(["git", "apply", str(run.HERE / "reference.patch")], cwd=repo, check=True)
    shutil.rmtree(repo / ".git")
    return repo


def failed_parts(repo: Path, ports: list[int]) -> tuple[list[str], str]:
    """(the parts that fail, the first failure's line)"""
    run.ports = lambda: ports
    failed, first = [], ""
    for part in run.PARTS:
        out = io.StringIO()
        guard = run.Guard()
        try:
            with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(out):
                code = run.run_part(part, repo, Path(tmp).resolve(), guard)
        finally:
            guard.close()
        if code:
            failed.append(part)
            first = first or next(line for line in out.getvalue().splitlines() if line.startswith("FAIL"))
    return failed, first


def attempt(job: tuple) -> tuple[list[str], str]:
    n, variant, reference = job
    with tempfile.TemporaryDirectory() as tmp:
        repo = Path(tmp) / "repo"
        shutil.copytree(reference, repo)
        for file, text in changed(reference, variant).items():
            (repo / file).write_text(text, encoding="utf-8")
        return failed_parts(repo, [FIRST_PORT + n])


def main(argv: list) -> int:
    chosen = [v for v in VARIANTS if not argv or argv[0] in v[0] or argv[0] in v[1]]
    wrong = 0
    with tempfile.TemporaryDirectory() as tmp:
        reference = reference_copy(Path(tmp))
        with ProcessPoolExecutor(max_workers=4) as pool:
            jobs = [(n, variant, reference) for n, variant in enumerate(chosen)]
            for variant, (failed, first) in zip(chosen, pool.map(attempt, jobs)):
                right = failed == variant[0].split()
                wrong += not right
                print(f"{'ok' if right else 'WRONG'}  {variant[0]}: {variant[1]}"
                      + ("" if right else f"; it costs {', '.join(failed) or 'nothing'}") + (f"\n      {first[:170]}" if first else ""))
    print(f"{len(chosen) - wrong} passed, {wrong} failed")
    return 1 if wrong else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
