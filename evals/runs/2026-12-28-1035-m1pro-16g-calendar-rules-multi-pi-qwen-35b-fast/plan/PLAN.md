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
Next: T10 - --free N and --hours: parsing, validation errors (stderr, exit 1, files untouched), single-appointment slots over 00:00-24:00

## Acceptance criteria
- (T0: derive these from the goal)

## Tasks
- [x] T0 - Break the goal into small tasks (verify: `true`)
- [!] T1 - Tags: parse +tag words on load into items; --filter-tag NAME (all-names AND, invert, all commands) (verify: `make && make check`)
- [x] T2 - %(tags) format placeholder in all five print helpers (ordered, deduped, comma-separated; empty when none) (verify: `make && make check`)
- [x] T3 - --mask for -Q: private items shown as Busy, no note, masked hash/raw, masked sort; filters use real description (verify: `make && make check`)
- [x] T4 - --mask for -G: io_dump_apts/io_dump_todo print masked form (verify: `make && make check`)
- [x] T5 - --mask for -x (ical and pcal): masked items printed Busy, no note, no CATEGORIES (verify: `make && make check`)
- [x] T6 - Closed days: events tagged closed close days; -Q drops office recurring occurrences starting on closed day (even if filters hide the event) (verify: `make && make check`)
- [x] T6b - Closed-day set (no -Q behavior change): day.c closed-day list + closed-rule copies + day_mark_closed_day/day_is_closed/day_free_closed; recur_rule_occurrence wrapper for static find_occurrence; mark closed days at tags_extract in event_scan/recur_event_scan BEFORE filter logic (filters must not hide the close); clear lists in io_load_app; test/closed-000.sh (verify: `make && make check`)
- [x] T6ba - test/closed-000.sh: smoke test for the closed-day set (no -Q behavior change yet): a +closed event loads without error, -Q output on example/ is unchanged from the pre-T6 baseline, and a run whose filter hides the closing event still exits 0 and does not crash (verify: `make check`)
- [x] T6c - -Q drops office recurring occurrences starting on a closed day: hook day_store_recur_apoints/day_store_recur_events (only the occurrence's start day; closed events themselves still shown; earlier-into-closed-day occurrences unaffected); test/closed-001.sh on example/ (verify: `make && make check`)
- [x] T7 - Moves: parse ~old=new[start] inside braces on load into recur items (store, dup, free); no behavior change yet (verify: `make && make check`)
- [x] T8 - Moves on output: sorted serialize in tostr/write; -G prints as in file; %(hash) of whole line incl. moves (verify: `make && make check`)
- [x] T9 - -Q uses moved occurrences: new start replaces rule start; closed days do not affect moves (day.c done; fix moved-002.sh test2 awk and drop the end-filter test, which moves to T9b) (verify: `make && make check`)
- [x] T9b - start/end filters ignore moves: recur filter compares rule end, not first-occurrence end; re-add end-filter test (verify: `make && make check`)
- [ ] T10 - --free N and --hours: parsing, validation errors (stderr, exit 1, files untouched), single-appointment slots over 00:00-24:00 (verify: `make && make check`)
- [ ] T11 - --free complete: recurring incl. earlier-day spans, moves, closed days, +free tag, filters; never cross midnight; 24:00 end (verify: `make && make check`)
- [ ] T12 - --conflicts: overlapping pairs printed once when overlap starts in range; ordering/sorting; mask + filters; same-item pairs (verify: `make && make check`)
- [ ] T13 - --move HASH~date=...: hash-prefix match (0 or >1 = error), validation errors, replace existing move, drop when equal to rule start, save (verify: `make && make check`)
- [ ] T14 - --undo: snapshot apts+todo bytes before -P/-F/-i/--move; keep >=20; restore exact bytes; errors when empty or files changed (verify: `make && make check`)
- [ ] T15 - ical export: CATEGORIES for tagged items; UID + RECURRENCE-ID VEVENTs for effective moves even without --export-uid (verify: `make && make check`)
- [ ] T16 - ical import: CATEGORIES -> tags (lowercase, blanks as '-', append if valid new); RECURRENCE-ID -> move/exception/standalone rules, order-independent (verify: `make && make check`)
- [ ] T17 - Round-trip: export then import into empty dir reproduces identical -G output (appointments, events w/o notes, [1] events, all moves effective) (verify: `make && make check`)
- [ ] T18 - Goal check: walk goal sentence by sentence vs actual behavior; mismatches become fix tasks T18b, T18c... (verify: `make && make check`)

## Policy
- One task per session. Target <= 10% of the context window per task, never more than 20%.
- One task: one function, one test group or one fix, ~10-40 minutes. Size the plan to the goal (one function with tests: 2-4 tasks).
- A task's verify runs what it changed: a task that implements code adds a first test of it (a smoke test is enough).
- Tests run in the task that writes them: register new tests with the runner in that same task.
- Checkpoint with `bonsai checkpoint` after each unit of work and before stopping.

## Handoff
- Read ranges: (none)
- Last evidence: (none)
- Open questions: (none)

## Acceptance criteria
- `make` builds ./calcurse; `make check` passes; `-Q example/` still works (regression floor).
- Tags: `+a-z0-9-` words only, parsed on load; `--filter-tag NAME` (multiple = all names) works for all 5 item kinds, combines with filters/invert.
- `%(tags)` on all 5 kinds; `--mask` affects -Q/-G/-x/--free/--conflicts output incl. hash/raw/sort, never files or tag logic.
- `--free N`/`--hours`: max-length slots in range, never cross midnight, 24:00 end; validation errors exit 1, files untouched.
- `closed` events close days for `office` recurrences in -Q/--free/--conflicts; moves (`~` in braces, `--move`) override rule start; `--undo` restores exact bytes (>=20 deep); ical CATEGORIES/UID/RECURRENCE-ID export+import round-trips.

## Handoff
- Build: `make` (~3s); tests: `make check` (~17s); new tests: `test/NAME-001.sh` picked up by test/check.sh (any pattern `*-[0-9][0-9][0-9].sh`), use `. test-init.sh`-style scripts or direct `TZ=UTC ./calcurse -D DIR`.
- Data dirs: `example/` (with +office/+private/+closed), `example-moved/` (has a move on line 1). Tests may add fixtures under test/.
- Key files: args.c (options, dispatch at ~850-994, filter struct fill ~416), io.c (load/scanners ~480-760, save ~283-335, dump ~248-335), recur.c (brace scan ~490-640, tostr/write/hash ~640-780, expand ~862+), day.c (day_store_items ~455, day_cmp ~152, day_write_stdout ~559), utils.c (print helpers ~1690-1945), ical.c (export ~78-230, import ~300+).
- Item kinds: apoint, recur_apoint, event, recur_event, todo; filter struct in calcurse.h:484.
- Every session: run `make && make check` before marking done. Existing behavior/bytes must not change.
