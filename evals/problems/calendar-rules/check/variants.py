#!/usr/bin/env python3
"""Deliberately wrong solutions: do the hidden checks notice each mistake, and only where it is?

    variants.py [PART OF A NAME]

Every variant is the reference with one mistake. For each, all parts run. It has to
cost its own milestone and no other, except where the prompt builds one feature on another: 7 and 8 need
the moves of 5 (load, save, exceptions). Mistakes in tags and mask may cost anything: those two
are guards, and the result is 0 without them. `combined` doesn't count, so it may fail with any.
"""
from __future__ import annotations

import io
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import run

HERE = Path(__file__).resolve().parent

# (milestone, guard or "combined", the mistake, file, right, wrong[, milestones that may fail as well])
VARIANTS = [
    ("tags", "a tag may be followed by a comma", "tags.c", "if (word + 1 + *len == p)", "if (word + 1 + *len == p || word[1 + *len] == ',')"),
    ("mask", "capitals are letters too", "tags.c", "if (word[0] != '+' || word[1] < 'a' || word[1] > 'z')\n\t\t\tcontinue;\n\t\t*len = strspn(word + 1, \"",
     "if (word[0] != '+')\n\t\t\tcontinue;\n\t\t*len = strspn(word + 1, \"ABCDEFGHIJKLMNOPQRSTUVWXYZ"),
    ("tags", "the beginning of a name is enough", "tags.c", "if (strlen(name) == len && !strncmp(mesg, name, len))", "if (!strncmp(mesg, name, strlen(name)))"),
    ("tags", "one of several names is enough", "tags.c", "\t\tif (!has_tag(mesg, LLIST_GET_DATA(i)))\n\t\t\treturn 0;\n\t}\n\treturn 1;",
     "\t\tif (has_tag(mesg, LLIST_GET_DATA(i)))\n\t\t\treturn 1;\n\t}\n\treturn !LLIST_FIRST(&filter->tags);"),
    ("tags", "to-dos forgotten", "io.c", "||\n\t\t\t\t!filter_tags_match(filter, e_todo)", ""),
    ("tags", "repeating events forgotten", "recur.c", "tend > filter->end_to) ||\n\t\t    !filter_tags_match(filter, buf)\n\t\t);\n\t\tif (filter->hash) {\n\t\t\tchar", "tend > filter->end_to)\n\t\t);\n\t\tif (filter->hash) {\n\t\t\tchar"),
    ("mask", "the note is still shown", "tags.c", "return is_masked(mesg) ? NULL : note;", "return note;"),
    ("mask", "the hash gives it away", "recur.c", "\tstring_catf(&s, \"%s\", shown_mesg(o->mesg));\n\n\treturn string_buf(&s);\n}\n\nchar *recur_event_hash", "\tstring_catf(&s, \"%s\", o->mesg);\n\n\treturn string_buf(&s);\n}\n\nchar *recur_event_hash"),
    ("mask", "sorted by the hidden description", "tags.c", "return strcmp(mask_opt && has_tag(a, \"private\") ? \"Busy\" : a,\n\t\t      mask_opt && has_tag(b, \"private\") ? \"Busy\" : b);", "return strcmp(a, b);"),
    ("mask", "filters see the masked description", "io.c", "regexec(filter->regex, e_todo, 0, 0, 0)", "regexec(filter->regex, mask_opt && has_tag(e_todo, \"private\") ? \"Busy\" : e_todo, 0, 0, 0)"),
    ("mask", "tags of a masked item are listed", "tags.c", "const char *p = shown_mesg(mesg), *q", "const char *p = mesg, *q"),
    ("mask", "a tag written twice is listed twice", "tags.c", "\t\tif (q == p)\n\t\t\tstring_catf", "\t\tstring_catf"),
    ("mask", "to-dos forgotten in exports", "ical.c", "\"SUMMARY:\", shown_mesg(todo->mesg)", "\"SUMMARY:\", todo->mesg"),
    ("free", "a slot has to be longer than N", "rules.c", "if (end - start < min_len", "if (end - start <= min_len"),
    ("free", "midnight is 00:00", "rules.c", "a / 60, a % 60, b / 60, b % 60);", "a / 60, a % 60, b / 60 % 24, b % 60);"),
    ("free", "an appointment inside another ends the busy time", "rules.c", "t = MAX(t, occs[i].end);", "t = occs[i].end;"),
    ("free", "yesterday's appointments are over", "rules.c", "\t\tcollect_occurrences(t, end);\n", "\t\tcollect_occurrences(t, end);\n\t\tfor (i = 0; i < occs_n; i++)\n\t\t\tif (occs[i].start < day)\n\t\t\t\toccs[i].end = occs[i].start;\n"),
    ("free", "+free counts for rules only", "rules.c", "if (apt->dur > 0 && !has_tag(apt->mesg, \"free\"))", "if (apt->dur > 0)", ("conflicts",)),
    ("free", "hours may be empty", "rules.c", "return *first >= 0 && *last > *first;", "return *first >= 0 && *last >= *first;"),
    ("free", "there is a minute 60", "rules.c", "return m > 59 ||", "return m > 60 ||", ("undo",)),
    ("free", "zero minutes are fine", "args.c", "EXIT_IF(min_len < 1,", "EXIT_IF(min_len < 0 || !is_all_digit(optarg),"),
    ("free", "slots are cut only by the hours of the first day", "rules.c", "\tfor (day = DAY(from); day <= to; day = NEXTDAY(day)) {\n\t\tt = day + first", "\tfor (day = DAY(from); day <= to; day = NEXTDAY(day), first = 0) {\n\t\tt = day + first"),
    ("closed", "the tail of a night disappears", "day.c", "occurrence_dropped(mesg, dur, moves, DAY(occ))", "(occurrence_dropped(mesg, dur, moves, DAY(occ)) || occurrence_dropped(mesg, dur, moves, date))"),
    ("closed", "a filter reopens the day", "event.c", "if (has_tag(buf, \"closed\"))", "if (has_tag(buf, \"closed\") && (!filter || (filter->type_mask & TYPE_MASK_EVNT)))"),
    ("closed", "a closing event closes itself out", "rules.c", "if (!has_tag(mesg, \"office\") || (dur == -1 && has_tag(mesg, \"closed\")))", "if (!has_tag(mesg, \"office\"))"),
    ("closed", "repeating events stay", "rules.c", "if (!has_tag(mesg, \"office\") || (dur == -1 && has_tag(mesg, \"closed\")))", "if (!has_tag(mesg, \"office\") || dur == -1)"),
    ("closed", "exceptions of a closing event ignored", "rules.c", "recur_starts_on(rev->day, -1, rev->rpt, &rev->exc, day, NULL))", "recur_starts_on(rev->day, -1, rev->rpt, &rev->rpt->exc, day, NULL))"),
    ("closed", "closing appointments", "apoint.c", "\t/* Filter item. */", "\tif (has_tag(buf, \"closed\"))\n\t\tclosed_add_event(DAY(tstart));\n\n\t/* Filter item. */"),
    ("moves", "the old occurrence stays", "rules.c", "\tif (recur_find_move(moves, day))\n\t\treturn 1;\n", ""),
    ("moves", "a move without an occurrence takes effect", "day.c", "&&\n\t\t    recur_starts_on(start, dur, rpt, exc, m->day, NULL)) {", ") {"),
    ("moves", "moves are kept in the order written", "recur.c", "LLIST_ADD_SORTED(moves, m, move_cmp);", "LLIST_ADD(moves, m);", ("undo", "ical")),
    ("moves", "a moved night has no tail", "day.c", "(m->start < date && m->start + dur > date)) &&", "0) &&"),
    ("combined", "a closed day holds back a moved occurrence", "day.c", "\t\t    recur_starts_on(start, dur, rpt, exc, m->day, NULL)) {", "\t\t    !(has_tag(mesg, \"office\") && occurrence_dropped(mesg, 1, exc, DAY(m->start))) &&\n\t\t    recur_starts_on(start, dur, rpt, exc, m->day, NULL)) {"),
    ("combined", "a moved closing event still closes the old day", "rules.c", "if (recur_find_move(&rev->moves, day) == NULL &&\n\t\t    recur_starts_on", "if (recur_starts_on"),
    ("combined", "a moved closing event doesn't close the new day", "rules.c", "if (m->start == day &&", "if (0 && m->start == day &&"),
    ("moves", "the hash filter doesn't see moves", "recur.c", "\t\t\trecur_move_dup(&rapt->moves, moves);\n\t\t\tchar *hash = recur_apoint_hash(rapt);", "\t\t\tchar *hash = recur_apoint_hash(rapt);\n\t\t\trecur_move_dup(&rapt->moves, moves);"),
    ("combined", "moves not used for free time and conflicts", "rules.c", "if (recur_starts_on(r->start, r->dur, r->rpt, &r->exc, m->day, NULL))", "if (0)"),
    ("conflicts", "touching counts", "rules.c", "occs[j].start < occs[i].end; j++)", "occs[j].start <= occs[i].end; j++)"),
    ("conflicts", "overlaps that began before the range", "rules.c", "\t\t\tif (occs[j].start < from)\n\t\t\t\tcontinue;\n", ""),
    ("conflicts", "the overlap ends with the first", "rules.c", "c[n].end = MIN(occs[i].end, occs[j].end);", "c[n].end = occs[i].end;"),
    ("conflicts", "an item never conflicts with itself", "rules.c", "\t\t\tif (occs[j].start < from)", "\t\t\tif (occs[j].start < from || occs[i].mesg == occs[j].mesg)"),
    ("conflicts", "lines sorted by start only", "rules.c", "\tif (a->end != b->end)\n\t\treturn a->end < b->end ? -1 : 1;\n\treturn strcmp(a->text, b->text);", "\treturn strcmp(a->text, b->text);"),
    ("conflicts", "the longer one first", "rules.c", "\tif (a->end != b->end)\n\t\treturn a->end < b->end ? -1 : 1;\n\treturn strcmp(a->mesg, b->mesg);", "\tif (a->end != b->end)\n\t\treturn a->end > b->end ? -1 : 1;\n\treturn strcmp(a->mesg, b->mesg);"),
    ("conflicts", "equal ones ordered by the hidden description", "rules.c", "occs[occs_n].mesg = shown_mesg(mesg);", "occs[occs_n].mesg = mesg;"),
    ("undo", "a second move of an occurrence is added", "recur.c", "\twhile ((i = LLIST_FIND_FIRST(moves, &day, move_of_day)))\n\t\tLLIST_REMOVE(moves, i);\n", "\t(void)i;\n"),
    ("undo", "a move back to the rule stays", "recur.c", "if (start != rule_start)", "if (start != rule_start || rule_start == day + 17 * HOURINSEC)"),
    ("undo", "the first of several items is moved", "rules.c", "EXIT_IF(found > 1,", "EXIT_IF(found > 99,"),
    ("undo", "a time for an event is ignored", "rules.c", "\t\tEXIT_IF(*p, _(\"an event has no time: %s\"), spec);\n", ""),
    ("undo", "24:00 as a new time", "rules.c", "EXIT_IF(minutes < 0 || minutes == DAYINMIN,", "EXIT_IF(minutes < 0,"),
    ("undo", "a command without a change counts", "undo.c", "\tif (same(apts, read_file(path_apts)) && same(todo, read_file(path_todo)))\n\t\treturn;\n", ""),
    ("undo", "only ten changes are kept", "undo.c", "#define KEEP 1000", "#define KEEP 10"),
    ("undo", "an edit since is overwritten", "undo.c", "EXIT_IF(strcmp(h1, w1) || strcmp(h2, w2),", "EXIT_IF(strcmp(h1, w1) && strcmp(h2, w2),"),
    ("undo", "imports can't be undone", "args.c", "\t\tundo_commit();\n\t\tif (!ret)", "\t\tif (!ret)"),
    ("ical", "categories of to-dos forgotten", "ical.c", "\t\tical_export_tags(stream, todo->mesg);\n", ""),
    ("ical", "moves without an effect are exported", "ical.c", "\t\t\tcontinue;\n\t\tfprintf(stream, \"BEGIN:VEVENT\\nUID:", "\t\t\tocc = m->day;\n\t\tfprintf(stream, \"BEGIN:VEVENT\\nUID:"),
    ("ical", "RECURRENCE-ID has the new start", "ical.c", "date_sec2date_fmt(occ, fmt, date);", "date_sec2date_fmt(m->start, fmt, date);"),
    ("ical", "no UID unless asked for", "ical.c", "if (export_uid || LLIST_FIRST(&rapt->moves))", "if (export_uid)"),
    ("ical", "categories keep their case", "ical.c", "*q == ' ' ? '-' : tolower((unsigned char)*q)", "*q == ' ' ? '-' : *q"),
    ("ical", "a tag that is there is added again", "ical.c", "if (has_tag(res, name) && !has_tag(mesg, name))", "if (has_tag(res, name))"),
    ("ical", "another duration is only a move", "ical.c", "!strcmp(o->mesg, s->rapt->mesg) &&\n\t\t    o->dur == s->rapt->dur)", "!strcmp(o->mesg, s->rapt->mesg))"),
    ("ical", "no exception for a separate item", "ical.c", "\t\trecur_apoint_add_exc(s->rapt, o->day);\n", ""),
    ("ical", "only overrides after their item", "ical.c", "\t\t\t\tLLIST_ADD(&ical_override_list, override);", "\t\t\t\tif (LLIST_FIND_FIRST(&ical_series_list, override->uid, ical_same_uid))\n\t\t\t\t\tLLIST_ADD(&ical_override_list, override);"),
    ("ical", "an override that keeps its start is a move", "ical.c", "recur_set_move(&s->rapt->moves, o->day, o->start, occ);", "recur_set_move(&s->rapt->moves, o->day, o->start, 0);"),
]


def solution(patch: str, folder: Path) -> Path:
    """The source with the patch applied, in a new folder."""
    shutil.copytree(run.SOURCE, folder)
    (folder / "x.patch").write_text(patch)
    subprocess.run(["git", "apply", "x.patch"], cwd=folder, check=True, env={"GIT_CEILING_DIRECTORIES": str(folder.parent), "PATH": "/usr/bin:/bin:/usr/local/bin:/opt/homebrew/bin"})
    return folder


def with_mistake(text: str, variant: tuple) -> str:
    _, name, file, right, wrong = variant[:5]
    if text.count(right) != 1:
        sys.exit(f"{name}: the text to replace is in {file} {text.count(right)} times")
    return text.replace(right, wrong)


def try_one(built: Path, variant: tuple, folder: Path) -> tuple:
    """(milestones it fails, the first failing case)"""
    shutil.copytree(built, folder, copy_function=shutil.copy2)
    path = folder / "src" / variant[2]
    path.write_text(with_mistake(path.read_text(), variant))
    res = subprocess.run(["make", "calcurse"], cwd=folder, capture_output=True, text=True)
    if res.returncode:
        return ["does not build"], res.stderr[:600]
    failed, first = [], ""
    for feature in run.PARTS:
        (folder / feature).mkdir()
        out = io.StringIO()
        if run.run_feature(feature, run.Program(folder / "calcurse", folder / feature), out):
            failed.append(feature)
            if feature == variant[0]:
                fails = [line for line in out.getvalue().splitlines() if line.startswith("FAIL")]
                first = f"{len(fails)} cases, {fails[0][6:].split(':')[0]}"
    shutil.rmtree(folder)
    return failed, first


def main(argv: list) -> int:
    chosen = [v for v in VARIANTS if not argv or argv[0] in v[1] or argv[0] == v[0]]
    bad = 0
    with tempfile.TemporaryDirectory(prefix="calendar-") as name, ThreadPoolExecutor(4) as pool:
        tmp = Path(name).resolve()
        right = solution((HERE / "reference.patch").read_text(), tmp / "right")
        for variant in chosen:                      # a typo here stops everything at once
            with_mistake((right / "src" / variant[2]).read_text(), variant)
        subprocess.run(["make", "-j4", "calcurse"], cwd=right, check=True, stdout=subprocess.DEVNULL)
        results = pool.map(lambda job: try_one(right, job[1], tmp / f"v{job[0]}"), enumerate(chosen))
        for variant, (failed, first) in zip(chosen, results):
            may = {variant[0], "combined", *(variant[5] if len(variant) > 5 else ())}
            ok = variant[0] in failed and (set(failed) <= may or variant[0] in run.DONE)
            bad += not ok
            print(f"{'ok  ' if ok else 'BAD '} {variant[0]:9} {variant[1]:52} fails: {', '.join(failed) or 'nothing'} ({first})")
    print(f"{len(chosen) - bad} of {len(chosen)} variants fail their own milestone and no other they shouldn't")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
