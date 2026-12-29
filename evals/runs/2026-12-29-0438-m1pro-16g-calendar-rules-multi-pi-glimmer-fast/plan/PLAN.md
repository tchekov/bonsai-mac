# Plan

Goal:
> # Calendar rules for calcurse
>
> This directory holds the source of calcurse 4.9.1, a calendar program in C. `make` builds `./calcurse`, `make check` runs the existing tests, and `doc/` has the man page. Add the eight features below. All are used from the command line; the interactive screens are out of scope.
>
> The work ends when you say it is finished, after 16 hours at the latest. The files in the directory then count, committed or not; if the program no longer builds or can no longer answer `-Q` for `example/`, the last state that did both counts. Each of the eight features counts on its own, and only when it works completely.
>
> General rules:
>
> - Whatever calcurse does today without the new options, tags and moves stays the same, including the exact bytes of its output and data files.
> - Only `src/` is judged. It is built as it is now: all `src/*.c` with clang, the flags in `Makefile`, the present `config.h` and the system's ncurses.
> - The program is always run with `TZ=UTC` and `-D DIR`.
> - "Range" means the days chosen with the existing options `--from`, `--to` and `--days`, exactly as for `-Q`. First and last day are included.
> - "Item" means an appointment, an event (whole day, no time), a repeating appointment, a repeating event or a to-do.
> - On an error in the use of a new option, write a message to stderr, exit with status 1 and leave the data files `apts` and `todo` as they were.
>
> The examples use this `apts` file (in `example/`):
>
> ```
> 04/06/2026 @ 09:00 -> 04/06/2026 @ 10:00 {1W -> 05/04/2026 !04/13/2026} |Stand-up +office
> 04/06/2026 @ 09:30 -> 04/06/2026 @ 11:00|Dentist +private
> 04/21/2026 @ 13:00 -> 04/21/2026 @ 14:30|Budget review +work +q3
> 04/27/2026 [1] Spring holiday +closed
> ```
>
> ## 1. Tags
>
> A tag is a blank-separated word in an item's description that consists of `+`, one letter `a`-`z`, and then any number of `a`-`z`, `0`-`9` and `-`. `+work` and `+q3` are tags; `+Work`, `+3`, `+work,` and `C++` are not. The tag's name is the word without `+`. Tags stay part of the description and are displayed with it.
>
> `--filter-tag NAME` keeps only items with that tag. Given several times, an item needs all the names. It works for all five kinds of item and combines with the other filters, `--filter-invert` and all commands that accept filters, just as the existing filters do.
>
> ## 2. Masking
>
> With `--mask`, the commands `-Q`, `-G`, `-x` (in both formats), `--free` and `--conflicts` show every item tagged `private` as if its description were `Busy` and it had no note. This covers everything they print about the item, including its hash and raw form, and the order in which items are sorted. Filters, and all rules in this document that depend on tags, still use the real description. No file is changed.
>
> Also add `%(tags)` to the format strings of all five kinds of item: the tag names in order of appearance, each once, separated by commas. It is empty for an item without tags and for a masked item.
>
> ## 3. Free time
>
> `--free N` prints the free slots of at least N minutes in the range, one per line in order of time:
>
> ```
> $ calcurse -D example --free 60 --hours 08:00-17:00 --from 04/06/2026
> 2026-04-06 08:00-09:00
> 2026-04-06 11:00-17:00
> ```
>
> `--hours HH:MM-HH:MM` limits the search to these hours of each day; the default is `00:00-24:00`. Slots are as long as possible but never cross midnight. A slot that reaches the end of the day ends at `24:00`. It is an error if N is not a whole number of at least 1, if a time does not exist, or if the hours do not end later than they start.
>
> Time is taken by appointments, repeating or not, from their start up to but not including their end. This includes appointments that began on an earlier day and are still running. Events, to-dos, appointments without a duration and appointments tagged `free` take no time. If filters are given, only appointments that pass them take time.
>
> ## 4. Closed days
>
> An event tagged `closed`, repeating or not, closes the days on which it occurs. A repeating appointment or repeating event tagged `office` has no occurrence starting on a closed day. In the example, there is no stand-up on 04/27/2026.
>
> - Events tagged `closed` always occur themselves, even if also tagged `office`.
> - An occurrence that starts earlier and runs into a closed day is not affected.
> - A day is closed even if filters hide the event that closes it.
> - This applies to `-Q`, `--free` and `--conflicts`. Data files and exports keep the plain repetition rule.
>
> ## 5. Moved occurrences
>
> Single occurrences of a repeating item can be moved. A move is written inside the braces, after everything else there:
>
> - repeating appointment: `~04/20/2026=04/21/2026@14:00`
> - repeating event: `~04/20/2026=04/21/2026`
>
> The first date is the day on which the rule places the occurrence, the rest is its new start. The duration stays the same. There can be several moves, separated by a blank; when saving, they are sorted by first date. The file in `example-moved/` is the one above with this move in its first line:
>
> ```
> 04/06/2026 @ 09:00 -> 04/06/2026 @ 10:00 {1W -> 05/04/2026 !04/13/2026 ~04/20/2026=04/21/2026@14:00} |Stand-up +office
> ```
>
> - `-Q`, `--free` and `--conflicts` use the new start and no longer the old one. In `example-moved/`, `-Q` shows the stand-up on 04/21/2026 from 14:00 to 15:00 and none on 04/20/2026.
> - The new start may be on the same day, on a day that has another occurrence of the item (then both take place), before the item's first day or after its last.
> - A move has no effect if the rule has no occurrence on its first date or that date is an exception (`!`). It still stays in the file.
> - Closed days do not affect moved occurrences, whether the old or the new day is closed.
> - Every command that saves the data files keeps all moves. `-G` prints them as in the file, and `%(hash)` remains the hash of the item's whole line in the file, now including its moves.
> - The existing filters on start and end ignore moves.
>
> ## 6. Conflicts
>
> `--conflicts` prints every pair of appointment occurrences that overlap, one pair per line: start and end of the overlap, then both descriptions.
>
> ```
> $ calcurse -D example-moved --conflicts --mask --from 04/01/2026 --to 04/30/2026
> 2026-04-06 09:30 2026-04-06 10:00 Stand-up +office | Busy
> 2026-04-21 14:00 2026-04-21 14:30 Budget review +work +q3 | Stand-up +office
> ```
>
> - A pair is printed once, if its overlap begins on a day in the range. The occurrences themselves may have begun earlier.
> - Appointments that only touch, one ending when the other starts, do not overlap.
> - The same appointments count as for `--free`, including the effect of filters.
> - Two occurrences of the same item can also conflict.
> - Within a line, the occurrence that starts first comes first; if equal, the one that ends first; if equal, the one whose printed description is smaller in byte order.
> - Lines are sorted by start of the overlap, then end of the overlap, then the rest of the line in byte order.
>
> ## 7. Moving and undoing
>
> `--move 'HASH~04/20/2026=04/22/2026@08:30'` adds a move to the repeating item whose hash, as printed by `%(hash)`, begins with HASH, and saves. Dates and times are written as in the file; for a repeating event the time is left out. If the occurrence already has a move, the new one replaces it. If the new start equals the start given by the rule, the occurrence ends up without a move.
>
> It is an error if no item or more than one matches HASH, the item does not repeat, the rule has no occurrence on the first date, that date is an exception, a date or time is invalid, or the time is missing for an appointment or given for an event. Closed days are no error.
>
> `--undo` takes back the latest change that `--move`, `-P`, `-F` or `-i` made to the files `apts` and `todo`: both get back exactly the bytes they had before that command. Used repeatedly it goes further back, for at least 20 changes. A command that left both files as they were is not a change. It is an error if there is nothing left to undo, or if either file is no longer as the change to be undone left it.
>
> ## 8. iCalendar
>
> Export (`-x`, format `ical`):
>
> - An item with tags gets a line `CATEGORIES:` with the names as in `%(tags)`. The summary stays unchanged. Masked items get no such line.
> - A repeating item with moves gets a `UID` line even without `--export-uid`. Each move that has an effect is written as a further `VEVENT` with the same `UID`, a `RECURRENCE-ID` with the start given by the rule, a `DTSTART` with the new start, and the item's duration, summary and categories, but no repetition rule. `RECURRENCE-ID` is written in the same form as the item's `DTSTART`.
>
> Import (`-i`):
>
> - Each name in `CATEGORIES` is put in lower case, with blanks replaced by `-`. If `+` and the result form a tag that the description does not have yet, a blank and the tag are appended to the description. Other names are ignored.
> - A `VEVENT` with a `RECURRENCE-ID` becomes a move of the repeating item with the same `UID` in the same file. It may come before or after that item. If it keeps the start given by the rule, no move is needed and none is added.
> - If its description (after adding tags) or duration differs from that item's, it is imported as a separate item that does not repeat, and the repeating item gets an exception on that date instead.
> - If there is no such repeating item, or it has no occurrence on that date (or an exception), it is imported as a separate item that does not repeat, and nothing else changes.
>
> Take appointments and events without notes, events with the number `[1]`, in which every move has an effect. Exporting them and importing the result into an empty data directory gives the same `-G` output as before.

Status: in_progress
Next: T11c - --free filters + closed days: pass item_filter into free_arg and apply it to plain/recur appointments (start/end filters ignore moves), suppress +office recur occurrences starting on a closed day unless moved (mirror day.c:446-520), closed detection via day_is_closed filter-independent; test free-003.sh

## Acceptance criteria
- All eight features work completely on the command line only: (1) `--filter-tag` AND-semantics for all five item kinds incl. invert/other filters; (2) `--mask` Busy/no-note for -Q/-G/-x/--free/--conflicts incl. hash/raw/sort order, plus `%(tags)` for all five kinds; (3) `--free N`/`--hours` with exact slot rules and error cases; (4) closed days suppress `office` occurrences in -Q/--free/--conflicts only; (5) `~` moves parsed/saved sorted, applied in -Q/--free/--conflicts, start/end filters ignore them; (6) `--conflicts` pair format and ordering; (7) `--move` validation/replace/remove and `--undo` restoring exact prior bytes for >=20 changes; (8) ical CATEGORIES + move VEVENTs export, and CATEGORIES/RECURRENCE-ID import incl. round-trip to identical -G.
- Without new options/tags/moves, behaviour and exact output/data-file bytes are unchanged; `make` and `make check` pass.
- New options' errors: message to stderr, exit 1, `apts`/`todo` unchanged.

## Tasks
- [x] T0 - Break the goal into small tasks (verify: `true`)
- [x] T1 - Tag helpers: validate +name word, has_tag, collect ordered unique tags (utils.c/calcurse.h) (verify: `make`)
- [x] T2 - --filter-tag plumbing: repeatable option, item_filter tag list, AND semantics, applied in apoint/event/recur/todo scans incl. --filter-invert; first test filter-tag-001.sh (verify: `make check`)
- [!] T3 - Tests for --filter-tag: recur items, todos, multiple tags, invert, combined filters, non-tags (+Work, +3, C++) (verify: `make check`)
- [x] T4 - %(tags) format token for all five kinds in print helpers; first test format-tags-001.sh (verify: `make check`)
- [x] T5 - --mask for -Q/-G: private items show as Busy with no note in description, note, hash and raw form, and sort by masked form; filters still use real description; first test mask-001.sh (verify: `make check`)
- [x] T6 - --mask for -x exports (ical+pcal): Busy, no note; masked items get no CATEGORIES (hook for T19); first test mask-002.sh (verify: `make check`)
- [x] T7 - Moves data model (core, already committed): parse ~old=new inside braces in io.c/recur_move_scan, sorted occ_move list in recur_apoint/recur_event, dup/free in *_new/*_dup/*_free, recur_move_append in *_tostr (write+hash). Verified by -G round-trip on example-moved. (verify: `make && TZ=UTC ./calcurse -D example-moved -G | grep -qF '~04/20/2026=04/21/2026@14:00'`)
- [x] T7b - Fix T7 regression: initialise rpt.moves before recur_*_new frees it (ical_read_rrule + ical_store_event tmp + ui-day.c rpt); makes ical-003/005/014 pass (verify: `make check`)
- [!] T7c - Add test/move-parse-001.sh: -G round-trip on example-moved (appointment move with time), sorted multiple moves + event move without time via a temp apts, %(hash) stable across -G (verify: `make check`)
- [x] T8 - Effective-occurrence helper: move lookup by rule start, no effect if no occurrence/exception; start filters ignore moves; first test via -Q moved occurrence (move-apply-001.sh) (verify: `make check`)
- [x] T9 - -Q uses moved starts (old day gone, new day shown with same duration); tests move-apply-002.sh (same-day, duplicate-day, before-first/after-last) (verify: `make check`)
- [x] T9b - Add test/move-apply-002.sh only: -Q moved starts for same-day, duplicate-day (both occurrences shown), before-first and after-last moves, for a repeating appointment and a repeating event; follow test/move-apply-001.sh harness pattern (actual/expected, run-test) and use the manually verified expected output (implementation already in T8: recur_*_effective_occurrences in src/recur.c + day.c expansion; no source edits unless a probe fails, then stop and report) (verify: `make check`)
- [x] T10 - Closed days for -Q: events tagged closed close their days (filters ignored); office recur occurrences starting on closed day suppressed, closed events themselves always shown; first test closed-001.sh (verify: `make check`)
- [!] T11 - --free/--hours args wiring: OPT_FREE/OPT_HOURS, validation (N>=1 all-digit integer; HH:MM-HH:MM, 24:00 only as end, end>start), dispatch gating (query_range/filter/--mask allowed, --hours without --free is error) calling existing free_arg() in utils.c; test free-001.sh (goal example + validation errors, exit 1, stderr) (verify: `make check`)
- [x] T11b - --free spanning/edges hardening in free_arg: recur occurrences starting >1 day earlier spanning into the window, hours sub-window clipping, 24:00 end printing, no-duration/+free appointments and events/todos excluded; test free-002.sh (verify: `make check`)
- [ ] T11c - --free filters + closed days: pass item_filter into free_arg and apply it to plain/recur appointments (start/end filters ignore moves), suppress +office recur occurrences starting on a closed day unless moved (mirror day.c:446-520), closed detection via day_is_closed filter-independent; test free-003.sh (verify: `make check`)
- [ ] T12 - --free moves + multi-day range: moved occurrences busy at new start only (example-moved: stand-up 04/21 14:00-15:00, none 04/20), range spanning several days; test free-004.sh (verify: `make check`)
- [ ] T13 - --conflicts core: enumerate overlapping appointment occurrence pairs (incl. same item), overlap-start in range, touch!=overlap, ordering rules; first test conflicts-001.sh (verify: `make check`)
- [ ] T14 - --conflicts integration: filters, closed days, moves, --mask descriptions, tie-break sorting; tests conflicts-002.sh, conflicts-003.sh (goal example-moved example) (verify: `make check`)
- [ ] T15 - --move command: parse HASH~date=date[@time], prefix-hash match, replace existing move, remove when equal to rule start, save sorted; first test move-cmd-001.sh (verify: `make check`)
- [ ] T16 - --move error cases: no/multiple hash match, non-repeating, no occurrence, exception, bad date/time, time missing/extra; files unchanged, exit 1; test move-cmd-002.sh (verify: `make check`)
- [ ] T17 - Undo snapshots: before --move/-P/-F/-i, if apts/todo change record prior bytes (depth>=20) plus resulting-file hashes to detect tampering; storage inside -D dir only (verify: `make`)
- [ ] T18 - --undo command: restore latest snapshot for both files, repeatedly; errors on empty stack or tampered files; tests undo-001.sh, undo-002.sh (verify: `make check`)
- [ ] T19 - ical export CATEGORIES: tag names as in %(tags), summary unchanged, masked items get none; test ical-categories-001.sh (verify: `make check`)
- [ ] T20 - ical export moves: UID even without --export-uid for items with moves, extra VEVENT per effective move with RECURRENCE-ID/DTSTART/duration/categories, no RRULE; test ical-moves-001.sh (verify: `make check`)
- [ ] T21 - ical import CATEGORIES: lower-case, blanks->'-', append +tag if valid and not present, ignore others; test ical-import-categories-001.sh (verify: `make check`)
- [ ] T22 - ical import RECURRENCE-ID: order-independent UID match, same-start no-op, description/duration differ -> separate item + exception, no item/no occurrence/exception -> separate item; test ical-import-moves-001.sh (verify: `make check`)
- [ ] T23 - iCal round-trip: export then import into empty dir gives same -G for no-note appointments/events [1] with effective moves and tags; test ical-roundtrip-001.sh (verify: `make check`)
- [ ] T24 - Goal check: run every example in the goal verbatim (filter-tag, mask, free, closed, moves, conflicts, --move, --undo, ical round-trip), make check, confirm unchanged behaviour without new options (verify: `make check`)

## Policy
- One task per session. Target <= 10% of the context window per task, never more than 20%.
- One task: one function, one test group or one fix, ~10-40 minutes. Size the plan to the goal (one function with tests: 2-4 tasks).
- A task's verify runs what it changed: a task that implements code adds a first test of it (a smoke test is enough).
- Tests run in the task that writes them: register new tests with the runner in that same task.
- Checkpoint with `bonsai checkpoint` after each unit of work and before stopping.

## Handoff
- Tests: `test/*.sh` auto-discovered by `test/check.sh` glob `*- [0-9][0-9][0-9].sh` (no runner registration); each script sources `test-init.sh`, uses `$CALCURSE`/`$DATA_DIR`, has `actual`/`expected` branches and ends `./run-test "$0"`. `make check` builds then runs all. Only `src/` is judged; `example/` and `example-moved/` are given fixtures (do not edit).
- Anchors: filter plumbing in `src/args.c` (getopt ~400-900) + per-type `*_scan` cond checks in `apoint.c:199`, `event.c:153`, `recur.c:492,569`, `io.c:764` (todo); `struct item_filter` in `calcurse.h:484`. Format printing in `src/utils.c:1797-1980` (`print_*_helper`, `print_todo`); `-Q` day expansion in `src/day.c:520-600`. Recurrence parse/write in `src/recur.c:490-770` (`*_scan`, `*_tostr`/`_hash`/`_write`), occurrence engine `recur.c:840-1150,1510-1590`. Export in `src/ical.c:293-470` and `src/pcal.c`; import `src/ical.c:1375-1760`. Save/load `src/io.c:248-360,855-940`.
- Decisions left to implementers: `--filter-tag` invalid NAME handling (T2/T3); undo snapshot storage location inside `-D` dir (T17, must not disturb -Q or existing tests); masked hash/raw definition is the masked line as printed (T5). `--free` prints times only, so `--mask` affects it only via option acceptance; tag-based rules always use the real description.
- `bonsai checkpoint` copies the task list to PLAN.md; acceptance/handoff above are hand-written for T0 only.