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
> The work ends when you say it is finished, after 16 hours at the latest. The files in the directory then count, committed or not; if they no longer print the report `plots` for `samples/a`, the last state that did counts. Each report counts on its own, and only when it works completely. It works completely when the port's result is identical to the original's for every input directory it is tried with. These are other directories than the samples.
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

Status: done
Next: (none)

## Acceptance criteria
- `node port/waterbook.mjs REPORT DIR` prints the same eight reports as `sh original/waterbook.sh REPORT DIR`, byte for byte on stdout, exit 0, for every valid input directory (samples a, b, c and generated ones via test/fuzz.sh).
- Wrong calls: unknown report or wrong argument count → exit 2, empty stdout; unknown report checked before the directory. Missing directory or missing file → exit 1, empty stdout.
- Port uses only Node 22.13+ built-ins: no packages, no SQLite (incl. node:sqlite), no spawning, workers, WASM or network; reads only PORT and DIR; writes nothing; runs under `node --permission --allow-fs-read=...` from any cwd with absolute or relative DIR; under 5 s per call.
- Whole suite green: `sh test/cli.sh && node --test test/ && sh test/compare.sh all && sh test/fuzz.sh && sh test/env.sh`.

## Handoff
- Output is `sqlite3 -batch` `.mode list` `.separator "|"`: fields joined with `|`, no quoting, NULL prints as empty, one header string per report, exactly one trailing newline.
- Numbers print without leading zeros. Integer `/` truncates toward zero. `ROUND(x,1)`. `printf('%-14s')` pads left to 14; `printf('%05d')`.
- load.sql: empty field → NULL; integers via CAST (leading zeros ok); `section` is TRIMmed in plots only; `line`/`rowid` = 1-based file position after the header.
- good_reading view: reading's meter exists AND COALESCE(note,'') NOT LIKE 'void%'. statement view: DISTINCT years in closed.tsv × all meters; own = own closed litres, below = SUM of closed litres of meters whose parent_id = m.
- Ordering: plots uses `section COLLATE NOCASE, plot_no`; other reports order as the SQL says (numeric ids, BINARY text compare). Ties: check `line` when present.
- test/compare.sh takes REPORT or `all` and diffs samples a, b, c against the original; test/gen.mjs makes random valid directories per the goal's input rules.
- Dates: julianday differences via port/dates.mjs; CAST to INTEGER truncates toward zero.

## Tasks
- [x] T0 - Break the goal into small tasks (verify: `true`)
- [x] T1 - port/waterbook.mjs: argument and report-name check (exit 2 first), eight-file check (exit 1), report dispatch stub; test/cli.sh (verify: `sh test/cli.sh`)
- [x] T2 - port/data.mjs: read the eight TSV files and apply the load.sql conversions (empty field to null, integer parse, TRIM section, line numbers); test/data.test.mjs (verify: `node --test test/data.test.mjs`)
- [x] T3 - plots report in port/reports/plots.mjs plus test/compare.sh (diff port vs original on samples a, b, c, stdout bytes and exit codes); wire into waterbook.mjs (verify: `sh test/compare.sh plots`)
- [x] T4 - leases report in port/reports/leases.mjs with port/dates.mjs (julianday-style date arithmetic: day differences, month start/+n months, truncating integer cast) (verify: `sh test/compare.sh leases`)
- [x] T5 - duties report in port/reports/duties.mjs (effort parsing with h suffix, task double count, quarter rounding, missing hours) (verify: `sh test/compare.sh duties`)
- [x] T6 - usage report in port/reports/usage.mjs with good_reading filter (note not void%), per-meter pairing, counter rollover by digits, three-row moving average mark (verify: `sh test/compare.sh usage`)
- [x] T7 - monthly report in port/reports/monthly.mjs (month grid per whole dataset, linear interpolation, first-of-month anchors, section totals) (verify: `sh test/compare.sh monthly`)
- [x] T7b - test/monthly.test.mjs: smoke test for monthly.mjs (interpolation, first-of-month anchor, RANGE-peer totals, NULL-section-first order) (verify: `node --test test/monthly.test.mjs`)
- [x] T8 - losses report in port/reports/losses.mjs with the statement view (own/below per year per meter) and the meter tree (printf %-14s padding, path ordering, permille) (verify: `sh test/compare.sh losses`)
- [x] T9 - shares report in port/reports/shares.mjs (year-clamped lease days, area*days weights, truncating litre split, largest-remainder top-up with tie order) (verify: `sh test/compare.sh shares`)
- [x] T10 - credit report in port/reports/credit.mjs (replay requests by seq, account balances and refused counts, journal with chained check codes, move double entry, void rules), both output sections (verify: `sh test/compare.sh credit`)
- [x] T11 - test/fuzz.sh with test/gen.mjs: generate random valid input directories per the goal's input rules and diff all eight reports against the original for several directories (verify: `sh test/fuzz.sh`)
- [x] T11b - fix port/reports/usage.mjs: port prints used/lost values where the original prints empty fields, plus a stray trailing character on one row (verify: `sh test/fuzz.sh`)
- [x] T11c - fix row ordering in port/reports/losses.mjs: same-year rows print in a different order than the original on fuzz dir dir2 (tie-break) (verify: `sh test/fuzz.sh`)
- [x] T12 - test/env.sh: port complies with the runtime conditions (no sqlite/spawn/worker/Wasm/net imports, runs under node --permission from another cwd with absolute and relative DIR, writes nothing, finishes in 5 s) (verify: `sh test/env.sh`)
- [x] T13 - goal check: every report byte-identical on samples a, b, c and generated directories; wrong-call exit codes in the stated precedence; full test suite green; add a fix task for each mismatch found (verify: `sh test/cli.sh && node --test test/ && sh test/compare.sh all && sh test/fuzz.sh && sh test/env.sh`)
- [x] T13b - fix credit report void handling: voiding a move's counter entry (journal_void row) must append a raw row on the voided person's account with balance+code even when that account opens late / a refusal would occur; port's post() runs journal_check instead (refused+1, entry dropped). Add failing test first, then fix; repro dirs were cleaned, regenerate a small credit dir (verify: `node --test test/credit.test.mjs && sh test/compare.sh credit`)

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
