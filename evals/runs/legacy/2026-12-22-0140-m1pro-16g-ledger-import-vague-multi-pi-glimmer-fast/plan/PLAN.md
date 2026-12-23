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
- `python3 ledger.py import samples/bank.csv` (fresh book, no options) imports 6 entries:
  dates normalised to ISO, European amounts in cents (`-4,80` -> -480,
  `-1.234,56` -> -123456, `2.450,00` -> 245000), umlauts intact, category `''`.
- `python3 ledger.py import samples/spreadsheet.csv` (fresh book, no options) imports 5 entries:
  latin-1 decoded, CRLF handled, reordered columns and quoted commas preserved,
  trailing blank lines ignored, categories kept.
- Existing behaviour preserved: `make test` passes; the canonical
  `date,amount,description,category` CSV still imports; `list`/`summary` unchanged.
- No new CLI options, no new dependencies (Python 3.9+ stdlib only).
- Robustness: header case/order irrelevant; delimiter `,`, `;` or tab detected;
  UTF-8 BOM and latin-1 files decode; ISO and `DD.MM.YYYY`/`DD/MM/YYYY` dates;
  dot or comma decimals with thousands separators; missing `category` column
  defaults to `''`, extra columns ignored; blank lines skipped; a malformed
  file adds nothing (all-or-nothing).

## Diagnosis (from T0, no source edits)
- `samples/bank.csv` (UTF-8 BOM, `;` delimiter, `Date;Amount;Description`,
  `DD.MM.YYYY`, European amounts, no category column): current import dies
  `KeyError: 'date'` at ledger.py:51.
- `samples/spreadsheet.csv` (latin-1, CRLF, `Description,Date,Amount,Category`,
  quoted commas, trailing blank lines): dies `UnicodeDecodeError` on the
  `utf-8` open at ledger.py:47. Baseline `make test`: 3 tests pass.

## Tasks
- [x] T0 - Break the goal into small tasks (planning only)
- [x] T1 - parse_amount: comma decimal and thousands separators (EU and US)
  (verify: make test)
- [x] T2 - parse_date: accept DD.MM.YYYY and DD/MM/YYYY in addition to ISO
  (verify: make test)
- [x] T3 - import_csv: decode bytes as utf-8-sig, utf-8, else latin-1
  (verify: make test)
- [x] T4 - import_csv: detect delimiter, case-insensitive headers, optional category
  (verify: make test)
- [x] T5 - import_csv: skip blank rows, strip fields, all-or-nothing transaction
  (verify: make test)
- [x] T6 - End-to-end tests: both samples import via import_csv and via the CLI
  (verify: make test)
- [x] T7 - Document auto-detected import formats in README; full CLI check
  (verify: make test)

## Policy
- One task per session. Target <= 10% of the context window per task, never more than 20%.
- One task: one function, one test group or one fix, ~10-40 minutes. Size the plan to the goal (one function with tests: 2-4 tasks).
- A task's verify runs what it changed: a task that implements code adds a first test of it (a smoke test is enough).
- Tests run in the task that writes them: register new tests with the runner in that same task.
- Checkpoint with `bonsai checkpoint` after each unit of work and before stopping.

## Handoff
- Read ranges: ledger.py:34-60 (parse_amount, parse_date, import_csv), tests/test_ledger.py:1-51
- Last evidence: make test passes (3 tests); both sample imports fail as above
- Open questions: (none)
