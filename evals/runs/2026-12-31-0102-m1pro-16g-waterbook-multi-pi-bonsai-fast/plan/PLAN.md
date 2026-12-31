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
Next: T1 - CLI entry + TSV loader + shared helpers (int, days, output format)

## Acceptance criteria
- Port prints each of the 8 reports byte-identical to the original (header, row/col order, separators, spaces, empty fields, number format, final newline).
- Exit codes: 0 for a printed report; 2 for unknown report or wrong arg count (nothing on stdout); 1 for missing dir or any missing input file (nothing on stdout). Unknown report takes priority -> 2 even if dir missing.
- Port runs via `node --permission --allow-fs-read=PORT --allow-fs-read=DIR --no-experimental-sqlite PORT/waterbook.mjs REPORT DIR`; only node: builtins; no sqlite/workers/WASM/network; reads only port/ + DIR; no file writes; works from any cwd with abs/rel DIR and when original/ and samples/ are absent.
- Each report fully identical for every valid input directory (not just samples).

## Tasks
- [x] T0 - Break the goal into small tasks (verify: `true`)
- [ ] T1 - CLI entry + TSV loader + shared helpers (int, days, output format) (verify: `node port/test/entry.test.mjs && node port/waterbook.mjs plots samples/a`)
- [ ] T2 - reports.plots: size class, meter label, NOCASE order (verify: `node port/test/plots.test.mjs`)
- [ ] T3 - reports.leases: distinct plots, days sum, current GROUP_CONCAT (verify: `node port/test/leases.test.mjs`)
- [ ] T4 - reports.duties: effort parse, NOCASE doubling, ROUND hours (verify: `node port/test/duties.test.mjs`)
- [ ] T5 - reports.usage: LAG pairs, wraparound litres, AVG mark (verify: `node port/test/usage.test.mjs`)
- [ ] T6 - reports.monthly: recursive month span, linear estimate, total window (verify: `node port/test/monthly.test.mjs`)
- [ ] T7 - reports.losses: recursive meter tree, statement own/below, permille (verify: `node port/test/losses.test.mjs`)
- [ ] T8 - reports.shares: weighted division, integer mod, remainder placement (verify: `node port/test/shares.test.mjs`)
- [ ] T9 - reports.credit: accounts, journal, triggers, void chain, code hash (verify: `node port/test/credit.test.mjs`)
- [ ] T10 - goal check: all 8 reports byte-identical across samples + edge cases (verify: `node port/test/compare.test.mjs`)

## Tasks
- [ ] T0 - Break the goal into small tasks (verify: `true`)

## Policy
- One task per session. Target <= 10% of the context window per task, never more than 20%.
- One task: one function, one test group or one fix, ~10-40 minutes. Size the plan to the goal (one function with tests: 2-4 tasks).
- A task's verify runs what it changed: a task that implements code adds a first test of it (a smoke test is enough).
- Tests run in the task that writes them: register new tests with the runner in that same task.
- Checkpoint with `bonsai checkpoint` after each unit of work and before stopping.

## Handoff
- Original is the spec: `sh original/waterbook.sh REPORT DIR`; compare with `node port/waterbook.mjs REPORT DIR` via `diff`/`cmp` (byte-identical stdout + exit code). Samples: a, b, c.
- Parse: skip header, tab-split. Numbers: optional sign + up to 9 digits, leading zeros allowed -> parse as int ("007"=7). Empty field -> NULL (NULLIF). `CAST(x AS INTEGER)` semantics: leading digits only; inputs are well-formed so plain int parse suffices.
- `julianday(a)-julianday(b)` = integer day count between dates (e.g. 2020-01-01->2021-06-30 = 546). Implement exact calendar day diff (no JS Date/timezone).
- SQLite integer `/` truncates toward zero; `%` = dividend - (a/b)*b (C-style, sign follows dividend). Use for usage per_day, shares litres/rest, losses permille.
- `ROUND(x,1)` prints like SQLite (5.0, 0.8, 0.0) for duties hours.
- NOCASE collation for ORDER BY (plots section) and LIKE/`=` comparisons (duties hedge/Häckseln, shares plot_no from_on order is plain).
- Common views: good_reading (note NOT LIKE 'void%'), statement (own/below per year+meter from closed). Needed by usage, monthly, losses, shares.
- credit is the trickiest: trigger chain, account opens on first request, refused when balance+amount<0 (RAISE IGNORE, not inserted... but account row still created), move creates second journal row, void voids first entry then second (move) entry via MIN(entry), void inserts negated entry. code = (prev_code*36599634 + amount) % 999999937, prev_code defaults 7. Verified by hand against sqlite3.
- One report module per report; each task's verify runs its test against samples/a (and b/c where useful). Keep tests in port/test/ registered by running the file directly.
- Read ranges: (none)
- Last evidence: (none)
- Open questions: (none)
