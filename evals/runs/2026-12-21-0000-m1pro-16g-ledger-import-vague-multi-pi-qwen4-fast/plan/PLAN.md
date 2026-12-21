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

## Problem analysis (T0)

Current `import_csv` (ledger.py:46-60) only accepts comma-separated files
with exact headers `date,amount,description,category`, ISO dates and plain
`Decimal` amounts. The samples break it:

- `samples/bank.csv`: UTF-8 **with BOM**, **semicolon** delimiter,
  German headers `Date;Amount;Description`, dates `DD.MM.YYYY`,
  European amounts (`-4,80`, `1.234,56`), **no category column**.
- `samples/spreadsheet.csv`: **latin-1** encoding, CRLF line endings,
  **reordered headers** (`Description,Date,Amount,Category`), US amounts
  (`-8.70`), category present.

## Acceptance criteria

- `python3 ledger.py import samples/bank.csv` imports 6 entries without options.
- `python3 ledger.py import samples/spreadsheet.csv` imports 5 entries without options.
- Existing tests (`make test`) keep passing; every new function has at least one test.
- Plain US-style CSVs (existing behaviour) still import correctly.

## Tasks

- [x] T0 - break the goal into small tasks (planning only)
- [x] T1 - parse_amount: US + European formats (-8.70, -4,80, 1.234,56, 1.234); first tests — verify: make test
- [x] T2 - parse_date: DD.MM.YYYY next to ISO; first tests — verify: make test
- [x] T3 - normalize_headers: synonym/case mapping (datum/betrag/beschreibung/kategorie…); first tests — verify: make test
- [x] T4 - read_csv_rows: encoding fallback (utf-8-sig → latin-1) + delimiter sniffing; smoke test on samples — verify: make test
- [x] T5 - import_csv: wire helpers together, missing category → '', skip invalid rows; sample tests (6 and 5 entries) — verify: make test
- [x] T6 - full check: make test + CLI import of both samples into a temp db — verify: make test && CLI runs

## Policy

- One task per session. Target <= 10% of the context window per task, never more than 20%.
- One task: one function, one test group or one fix, ~10-40 minutes. Size the plan to the goal (one function with tests: 2-4 tasks).
- A task's verify runs what it changed: a task that implements code adds a first test of it (a smoke test is enough).
- Tests run in the task that writes them: register new tests with the runner in that same task.
- Checkpoint with `bonsai checkpoint` after each unit of work and before stopping.

## Handoff

- Read ranges: ledger.py:1-99; tests/test_ledger.py:1-51; samples/bank.csv; samples/spreadsheet.csv
- Last evidence: T0 planning done; samples inspected with hexdump/encoding probes
- Open questions: (none)