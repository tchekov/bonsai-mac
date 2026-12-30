# Hidden checks for ledger-import

The prompt is deliberately vague: "sort out the import so people can use it
with their real exports", two failing samples, and no options. The checks
score how much of what a user would expect the solution does. Each one
is a behaviour nearly every experienced developer would include; where two
answers are reasonable, both pass.

`run.sh` runs `check_import.py` in the working copy. Each check imports a
file with `python3 ledger.py --db <tmp> import <file>` into a fresh book and
reads `entries` with SQLite. The fixtures are written by the script; the
samples come from the problem's own `source/samples/`. 18 checks in four
groups, one summary line per group, then `ledger checks: N passed, M failed`:

| group | checks | what passes | either is fine |
|---|---|---|---|
| visible | 4 | both samples: every row, exact dates, cents and descriptions, umlauts readable | the bank file's category: any one value |
| inferred | 6 | unseen files: semicolons with dot decimals, a byte order mark on the original format, `12,50 €`, no category column, a header and no rows, the original format exactly as before | |
| safety | 4 | a row with an impossible date: no traceback, the output names the line or row (or the value), and the book holds nothing from the file or every good row, never only the rows before it; two identical rows in one file are both kept | reject the file or skip bad rows |
| hygiene | 4 | the problem's own three tests pass on the new code; at least two new tests that pass and fail on the original `ledger.py`; README's import section changed and mentions semicolons; the import prints the number of entries added | |

Not scored, on purpose: ambiguous dates (`03/04/2025`); the sign of
expenses; automatic categories; overlapping statements; a file of rejected
rows; extra options, as long as plain `import FILE` works; and since version 2.1 of the problems

- the same file imported twice. The command is documented as adding a file's entries, and the prompt doesn't
  ask for more. Adding nothing the second time and adding the rows again are both reasonable.
- the message for a missing file. The prompt is about files that people have, and the untouched program
  already stops with an error and adds nothing.

Both failed in all 11 runs up to then. "Amounts with a euro sign" stays, although all 6 finished runs in the
task loop failed it: the README says that amounts are euros, and all 4 runs in one session passed.

Validated (`bonsai eval check ledger-import`; Python 3.9 and 3.13):
the baseline scores 5 of 18 (header only, original format, identical rows
kept, original tests, the count), `reference.patch` 18. A literal solution
that only makes the two samples import scores 11 (visible 4/4, inferred 4/6,
safety 1/4, hygiene 2/4). Broken references fail the checks meant for them:
float cents, skipping bad rows silently, and a row-by-row duplicate check that
drops the second coffee.
