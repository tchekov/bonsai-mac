# Hidden checks for waterbook

`run.py <report>` is one milestone: it copies only `port/` to a new folder and runs
the port on that report's hidden directories, under Node's `--permission` flags as
the prompt says. Output and exit code have to match the stored result exactly. The
last line is `11 passed, 1 failed`. `plots` also tries seven wrong calls.

| file | what it is |
|---|---|
| `run.py` | the checks, `working` (does `plots` still work for samples/a?) and `original` |
| `cases/<report>.json` | 84 hidden directories with the original's results; a file a case doesn't name has only its header line |
| `make_cases.py` | made the samples and the cases, from fixed seeds; also compares a port with the original on random directories |
| `variants.py` | 57 deliberately wrong ports |
| `reference.patch` | a correct port, 397 lines |

## On a new Mac, or after a macOS update

```sh
python3 evals/problems/waterbook/check/run.py original
bonsai eval check waterbook
```

The first compares Apple's sqlite3 with the stored results. The second tests the reference in the
macOS sandbox.

The stored results are the same on SQLite 3.39.4, 3.43.2, 3.51.0 and 3.55.0, where
3.51.0 was a build with ICU. That build found a trap: with ICU, `LIKE` ignores the
case of umlauts too. So the original uses `LIKE` only with patterns of plain
letters, and `NOCASE` for "Häckseln".

Apple's own 3.51.0 found another: an empty result of `printf` is missing there, not
empty, so the main meters in `losses` had no name. The original no longer relies on
it. Before that, a port that did what the original did on such a Mac would have failed `losses`.

The checks need Node 22.13 or newer. Before 22.13 there is no `--permission`, only
`--experimental-permission`. Tried with 22.13.0, 22.24.0 and 26.15.0: starting a
program or a worker, reading elsewhere, writing, and `node:sqlite` all fail.
WebAssembly has no such flag in every version, so a preloaded file removes it.
The reference passes all eight reports on the same three versions.

## What has been tried

On Linux: the reference, the 57 mistakes, two check runs with identical output, and
one capable cloud agent that saw only the prompt and `source/`. It passed all eight
reports after 10 minutes and found no wrong statement in the prompt; what it had to
ask is now in the prompt. That says the task can be solved as described, not how
hard it is for a local model: none has run it.

## Where SQL and JavaScript differ

Evaluators only: the agent must not see this table.

| topic | SQLite | JavaScript, written naively | report |
|---|---|---|---|
| missing value in a condition | `NULL < 200` is not true | `null < 200` is true | plots |
| sorting text | missing first; `NOCASE` folds only A to Z | `toLowerCase` treats Ä and ä alike | plots |
| order of characters | by code point | by UTF-16 unit | losses |
| `TRIM` | only spaces | `trim()` takes no-break spaces too | plots |
| counting and summing | `COUNT` skips missing; `SUM` of nothing is missing | `length`; `reduce` from 0 | leases |
| text to number | `'about 2h'` and `'0x10'` give 0 | `parseInt` gives `NaN` and 16 | duties |
| whole-number division | towards zero: `-50 / 15` is -3 | `Math.floor` gives -4 | duties, usage, monthly, losses |
| rounding | halves away from zero | `Math.round` rounds them up | duties |
| decimals | a real 2 prints `2.0` | `2` | duties |
| division by zero | missing | `Infinity` or `NaN` | usage, losses |
| window averages | skip missing values | count them as 0 | usage |
| running totals | equal sort keys share one total | a loop gives each row its own | monthly |
| joining text | one missing part makes all of it missing | `"null"` | losses |
| `printf('%-14s')` | counts bytes | `padEnd` counts UTF-16 units | losses |
| whole numbers | 64 bits | exact only to 2^53 | shares, credit |
| triggers | `RAISE(IGNORE)` drops the row but keeps earlier changes; a trigger doesn't start itself; `UPDATE OF` fires for an unchanged value | nothing like it | credit |

Two comments in the original are wrong on purpose, as the prompt warns: monthly.sql
does not correct a counter that started again, and credit.sql does void an entry
twice.

## Independence

Every report starts from the files, and `shares` works out its own losses. The
directories for `monthly` have no counter that started again on purpose, no day
with two readings and no notes but `void`, so those rules cost only `usage`. Only
the loader is shared by all.

`variants.py` confirms it: each of the 57 mistakes fails its own report and no
other. It also says which mistakes the samples show: plots 5 of 7 (the other two
are wrong calls), leases 5 of 5, duties 5 of 9, usage 5 of 8, monthly 6 of 7,
losses 3 of 6, shares 3 of 7, credit 3 of 8. `monthly` shows more than planned,
because the counters that start again for `usage` are in the same files.

## Changing something

The source commit pins `source/`. After a change to the original or the samples:

```sh
python3 make_cases.py samples
python3 make_cases.py cases <sqlite3> [<sqlite3> …]
python3 make_cases.py fuzz <port> <sqlite3> 60
python3 variants.py
```

Leave out the first unless the samples should change. The second stops where the versions of sqlite3
disagree.

`make_cases.py` also checks every directory against the prompt's input rules.
