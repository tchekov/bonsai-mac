# Plan

Goal:
Work in this repository. Since we told people they can bring their bank
statements into ledger, the import has become the main complaint: it falls
over on most of the files people actually have. Two of them are in samples/.
Please sort out the import so people can use it with their real exports.
They should be able to just run `python3 ledger.py import <file>`, without
options.

Status: done
Next: (none)

## Acceptance criteria
- `python3 ledger.py import samples/bank.csv` succeeds (no options): UTF-8 BOM,
  semicolon delimiter, title-case headers (`Date;Amount;Description`), no
  Category column, dates `DD.MM.YYYY`, EU amounts (`-4,80`, `-1.234,56`).
- `python3 ledger.py import samples/spreadsheet.csv` succeeds (no options):
  latin-1 encoding, CRLF, column order `Description,Date,Amount,Category`,
  ISO dates, US amounts, quoted fields containing commas, trailing blank lines.
- Imported entries show up correctly in `list` and `summary`
  (dates as `YYYY-MM-DD`, amounts in cents, descriptions/categories intact).
- Existing behavior unchanged: `make test` passes (ISO dates, US amounts,
  fixed column order, comma files).

## Task notes
- ledger.py is 99 lines; tests are unittest, run via `make test`
  (`python3 -m unittest discover -s tests -t .`).
- Current failures verified: bank.csv -> `KeyError: 'date'` (line 51),
  spreadsheet.csv -> `UnicodeDecodeError: 'utf-8' ... byte 0xe9` (line 50).
- parse_amount/parse_date currently at ledger.py:33-35 / 38-40;
  import_csv at ledger.py:43-57.

## Tasks
- [x] T0 - Break the goal into small tasks (planning only)
- [x] T1 - parse_amount: accept US ('12.50') and EU ('-4,80', '-1.234,56') styles; add test_parse_amount group (verify: make test)
- [x] T2 - parse_date: accept DD.MM.YYYY in addition to ISO; add test_parse_date group (verify: make test)
- [x] T3 - import_csv: read utf-8-sig with latin-1 fallback, detect comma/semicolon delimiter, normalize header names; first test importing a semicolon file with title-case headers (verify: make test)
- [x] T4 - import_csv: missing optional columns (category -> ''); tests importing samples/bank.csv and samples/spreadsheet.csv (verify: make test)
- [x] T5 - end-to-end: CLI import of both samples without options (test via ledger.main with temp db); final full check (verify: make test + CLI import/list of both samples)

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
