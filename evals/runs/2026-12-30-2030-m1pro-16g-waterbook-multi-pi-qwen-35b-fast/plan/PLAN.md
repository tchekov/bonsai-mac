# Plan

Goal:
> # Port Waterbook to JavaScript
>
> An allotment garden association keeps its water meters, leases and work hours in text files. `original/` holds the program that turns them into eight reports. It is written in SQL and run by the `sqlite3` command line. The association wants to use the reports on machines without a database, so the program has to be rewritten in JavaScript for Node 22.13 or newer, with identical behaviour.
>
> ## Running it
>
> The original:
>
> ```
> sh original/waterbook.sh REPORT DIR
> ```
>
> The port:
>
> ```
> node port/waterbook.mjs REPORT DIR
> ```
>
> `REPORT` is one of the eight names below. `DIR` is a directory with the eight input files. `samples/a`, `samples/b` and `samples/c` are examples of such directories. The port may consist of as many files under `port/` as you like.
>
> ## Reports
>
> | Report | Content |
> |---|---|
> | `plots` | plots with size class and meter |
> | `leases` | people and the plots they lease |
> | `duties` | work hours per person and year |
> | `usage` | water used between readings |
> | `monthly` | estimated use per month |
> | `losses` | water lost between main, branch and plot meters |
> | `shares` | losses divided over the leaseholders |
> | `credit` | water credit accounts and their journal |
>
> The work ends when you say it is finished, or when the time is up. The files in the directory then count, committed or not; if they no longer print the report `plots` for `samples/a`, the last state that did counts. Each report counts on its own, and fully only when it works completely. It works completely when the port's result is identical to the original's for every input directory it is tried with. These are other directories than the samples.
>
> ## What identical means
>
> The original's behaviour is the specification. This includes behaviour that looks odd or like a mistake. Where a comment in the original disagrees with what the code does, the code is right.
>
> Must be identical:
>
> - Standard output, byte for byte: the header lines, the order of rows and columns, separators, spaces, empty fields, the way numbers are written, and the final newline.
> - The exit code. It is 0 for a printed report.
> - Wrong calls. An unknown report name or a wrong number of arguments gives exit code 2 and nothing on standard output. A directory that does not exist, or in which one of the eight files is missing, gives exit code 1 and nothing on standard output, whichever report was asked for. An unknown report name is reported first, so it gives 2 even if the directory is missing as well.
>
> Does not have to be identical:
>
> - Text on standard error.
> - Running time and memory. One call of the port must finish within 5 seconds.
> - Code structure, names and intermediate steps.
> - Any result for input that breaks the rules in the next section.
>
> ## Input
>
> The port is tried only with input that follows these rules:
>
> - All eight files exist, except when the missing-file case above is tried. Each has the same header line as in the samples and between 0 and 3,000 further lines.
> - Files are UTF-8 without a byte order mark. Every line ends with a single line feed, including the last one.
> - Fields are separated by one tab, and every line has as many fields as the header. Any field that is not ruled out below may be empty.
> - Text contains no double quotes, no `|`, no carriage returns and no other control characters (U+0000 to U+001F, U+007F to U+009F). Apart from that, it may contain any Unicode character.
> - Dates are real calendar dates between 1990-01-01 and 2039-12-31, written `YYYY-MM-DD`.
> - `person_id`, `parent_id`, `other_id`, `meter_id`, `year`, `area`, `digits`, `value`, `litres`, `seq`, `ref` and `amount` are whole numbers: an optional minus sign and up to 9 digits, possibly with leading zeros. `digits` is between 3 and 8, `year` between 1990 and 2039, and `amount` is greater than 0. `area` and `value` are not negative, and `area` has at most 5 digits.
> - `plot_no`, `name`, `section`, `label`, `effort`, `task` and `note` are free text of at most 60 characters. `effort` contains no more than 9 digits in a row.
> - In `closed.tsv`, the `litres` of one year, added up without their signs, are less than 100,000,000,000.
> - Never empty and never repeated within their file: `person_id` in `people.tsv`, `plot_no` in `plots.tsv`, `meter_id` in `meters.tsv`, `seq` in `credit.tsv`, and the pair of `year` and `meter_id` in `closed.tsv`. `7` and `007` are the same number.
> - Never empty: `meter_id`, `read_on` and `value` in `readings.tsv`; `person_id`, `plot_no` and `from_on` in `leases.tsv`; `person_id` and `done_on` in `duties.tsv`; `kind`, `person_id` and `amount` in `credit.tsv`.
> - `kind` in `credit.tsv` is `grant`, `draw`, `move` or `void`.
> - A number or name that refers to another file may refer to something that does not exist there.
> - Following `parent_id` from meter to meter never leads in a circle.
>
> ## Conditions for the port
>
> - Written in JavaScript, using only what Node 22.13 includes. No packages.
> - It computes the reports itself. It does not use SQLite in any form, including `node:sqlite`, and starts no other programs, no workers and no WebAssembly.
> - It reads only its own files under `port/` and the files in `DIR`. It writes no files and does not use the network.
> - It works when `original/` and `samples/` do not exist, from any current directory, and with absolute and relative paths for `DIR`.
>
> The port is run in this way. `PORT` stands for the path of the `port` directory, and nothing outside `PORT` and `DIR` can be read:
>
> ```
> node --permission --allow-fs-read=PORT --allow-fs-read=DIR --no-experimental-sqlite PORT/waterbook.mjs REPORT DIR
> ```
>
> WebAssembly is not available either.
>
> Changes to `original/` and `samples/` have no effect on how the port is judged.

Status: in_progress
Next: T7 - monthly report: month walk from min to max read_on, linear interpolation per span (incl. wrap correction), section = MIN(section) of plots on the meter, used = LEAD difference, per section-year running SUM; golden test on a/b/c

## Acceptance criteria
- (T0: derive these from the goal)

## Tasks
- [x] T0 - Break the goal into small tasks (verify: `true`)
- [x] T1 - CLI and call validation: port/waterbook.mjs skeleton with argument count, unknown report (exit 2, reported first) and missing file checks (exit 1); report dispatch stub (verify: `node --test test/cli.mjs`)
- [x] T2 - input loading and normalization: port/data.mjs parses the eight TSVs per load.sql (integer casts with leading zeros, empty -> null, NULLIF/TRIM rules, line numbers), plus good_reading filter; first test on samples/a (verify: `node --test test/load.mjs`)
- [x] T3 - plots report: section/area size class, meter label or #id, sort by section NOCASE then plot_no; golden test vs original on samples a/b/c (verify: `node --test test/plots.mjs`)
- [x] T4 - leases report: person rows, distinct plot count, inclusive day span (to_on null or >= from_on), GROUP_CONCAT of distinct ordered open-lease plots; golden test on a/b/c (verify: `node --test test/leases.mjs`)
- [x] T5 - duties report: effort minutes or hours (ends in h), hedge/Hackseln x2, quarters = sum/15 integer division, ROUND(quarters/4,1), missing = max(360-quarters*15,0); golden test on a/b/c (verify: `node --test test/duties.mjs`)
- [x] T6 - usage report: good readings per meter, LAG pairs, counter wrap-around via 10^digits, integer per_day, '!' when per_day > 2x mean of previous 3 rows (window avg, NULL -> no mark); golden test on a/b/c (verify: `node --test test/usage.mjs`)
- [ ] T7 - monthly report: month walk from min to max read_on, linear interpolation per span (incl. wrap correction), section = MIN(section) of plots on the meter, used = LEAD difference, per section-year running SUM; golden test on a/b/c (verify: `node --test test/monthly.mjs`)
- [ ] T8 - losses report: meter tree with printf('%05d') numbering and '%-14s' indent+label padding, statement own/below/loss, permille = loss*1000/own integer division; golden test on a/b/c (verify: `node --test test/losses.mjs`)
- [ ] T9 - shares report: held lease days clamped to year, weight area*days, integer litres+remainder, leftover litres to largest |remainder| ties by plot_no/from_on/line; golden test on a/b/c (verify: `node --test test/shares.mjs`)
- [ ] T10 - credit report part 1: replay requests in seq order; accounts, grant/draw entries, move to another person as two entries, check-number chain code = (prev code * 36599634 + amount) % 999999937 (first = 7), refused counts; golden test on a/b/c (verify: `node --test test/credit.mjs`)
- [ ] T11 - credit report part 2: void handling (voids first non-void entry of ref, plus the move entry of a move, only once) with negative void journal entry; finish credit test; golden test on a/b/c (verify: `node --test test/credit.mjs`)
- [ ] T12 - goal check: write .bonsai/CHECKS.md from the goal, try every point against the port; extra input directories generated under task tmp; run whole suite and the permission-restricted invocation; then all report tests (verify: `node --test test/`)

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
