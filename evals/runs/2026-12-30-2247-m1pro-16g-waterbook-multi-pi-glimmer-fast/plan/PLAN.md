# Plan

Goal: port `original/` (SQL run via sqlite3 CLI) to JavaScript for Node >=22.13 under `port/`, byte-identical stdout and exit codes for all 8 reports on hidden input dirs following the stated input rules.

## Acceptance criteria
- `node port/waterbook.mjs REPORT DIR` prints byte-identical stdout to `sh original/waterbook.sh REPORT DIR` for all 8 reports on samples a/b/c and on generated edge dirs (T9).
- Exit codes: 0 on printed report; 2 (no stdout) for unknown report or wrong arg count, checked before file existence; 1 (no stdout) when DIR missing or any of the 8 .tsv files missing, for any valid report.
- Output details preserved: header lines (printed even with zero rows), `|` separator, no header suppression, final newline, NULL as empty field, SQLite integer-division/mod, CAST text->int semantics, NOCASE/LIKE ASCII-only folding, julianday day differences, window/aggregate ordering and tie-breaks, printf padding, credit trigger ordering and chained hash.
- No SQLite (incl. node:sqlite), no child processes/workers/WASM, no packages; runs under `node --permission --allow-fs-read=PORT --allow-fs-read=DIR --no-experimental-sqlite` from any cwd, relative or absolute DIR, <5s per call.

## Tasks
- [x] T0 - Break the goal into small tasks (verify: `true`)
- [x] T1 - Scaffold port: CLI exit codes, TSV loader with SQLite CAST/NULLIF/TRIM, sql helpers, plots report, differential compare harness (verify: `node tests/compare.mjs plots`)
- [x] T2 - Implement leases report (person LEFT JOIN, COUNT DISTINCT, julianday day sums, GROUP_CONCAT current plots) (verify: `node tests/compare.mjs leases`)
- [x] T3 - Implement duties report (effort CAST/%h/hedge doubling, quarters integer division, ROUND hours formatting, LEFT JOIN person) (verify: `node tests/compare.mjs duties`)
- [x] T4 - Implement usage report (good_reading view, LAG windows, counter rollover by digits, per_day, preceding-3 AVG mark) (verify: `node tests/compare.mjs usage`)
- [ ] T5 - Implement monthly report (recursive month span, LEAD span, integer interpolation, last-reading special case, section MIN, running total) (verify: `node tests/compare.mjs monthly`)
- [ ] T6 - Implement losses report (statement view own/below, meter ROW_NUMBER tree with path ordering, printf padding, permille integer division) (verify: `node tests/compare.mjs losses`)
- [ ] T7 - Implement shares report (held/weighed/divided/placed windows, date-overlap days, remainder left_over distribution) (verify: `node tests/compare.mjs shares`)
- [ ] T8 - Implement credit report (simulate request/journal/account triggers: refused, chained code hash, move second entry, void marking + journal_void recursion) (verify: `node tests/compare.mjs credit`)
- [ ] T9 - Differential edge-case tests: error paths (argc/unknown/missing precedence), empty files, void notes, rollover, unicode/NOCASE, orphan refs; run all reports on generated dirs (verify: `node tests/edge.mjs`)
- [ ] T10 - Goal check: write .bonsai/CHECKS.md from goal sentence by sentence, verify every point incl. permission-mode run, cwd/relative paths, no SQLite/workers/WASM, timing (verify: `node tests/compare.mjs && node tests/edge.mjs`)

## Handoff
- Layout planned: `port/waterbook.mjs` CLI only; `port/lib/sql.mjs` SQLite-semantics helpers (castInt, nullif, trim, intDiv/intMod trunc-toward-zero, date day-number, binary vs NOCASE compare, LIKE ASCII-fold, round-1 formatting, printf pad); `port/lib/load.mjs` typed tables from raw TSV rows (line = rowid, 1-based data rows); `port/lib/views.mjs` good_reading + statement; `port/reports/*.mjs` one function per report returning full output string; `port/reports/index.mjs` dispatch map. Tests live outside port/ in `tests/compare.mjs` (spawn original vs port, byte-compare stdout+exit) and `tests/edge.mjs`.
- Load semantics (load.sql): every field text, empty -> '' in in_*; CAST(x AS INTEGER) parses leading numeric prefix incl. leading spaces/sign (' 15 min'->15, ''->0, 'abc'->0); NULLIF(x,'') then CAST gives NULL for empty; plot section TRIM (spaces only) then NULLIF; person name NULLIF only; lease/reading/duty keep rowid as line; closed litres via NULLIF then CAST.
- common.sql: good_reading = reading JOIN meter on meter_id, exclude note LIKE 'void%' (ASCII case-insensitive, NULL note counts). statement = DISTINCT closed years CROSS JOIN meter; own = closed litres for (year,meter) or NULL; below = SUM(closed.litres) over direct children (parent_id=meter) for that year, NULL if no rows / all NULL.
- Output format: load.sql sets .headers off, .mode list, separator '|', NULL -> ''. Each report first SELECTs a literal header string, so header prints even with no data rows. Final newline after last row.
- Ordering subtleties: binary collation = UTF-8 byte/code-point order; NOCASE folds ASCII A-Z only (non-ASCII compared raw); LIKE is ASCII case-insensitive by default; NULLs sort first ASC. Window ROW_NUMBER/LEAD/LAG and frame AVG need exact partitions/orderings from each SQL file (read the cited ranges; comments may disagree with code - code wins).
- Credit (credit.sql) is trigger-driven: requests INSERTed ORDER BY CAST(seq AS INTEGER); journal_check (refuse if balance+amount<0, counting refused, IGNORE insert), journal_post updates balance, chained code `(prev_code_or_7 * 36599634 + amount) % 999999937`, move inserts second entry on other_id then adjusts other account, request_move only when other_id <> person_id, request_void marks MIN(entry) for ref seq kind<>'void' and MIN(entry)+1 for kind='move', journal_void inserts a 'void' entry (which itself goes through check/post). Simulate triggers in insertion order; do not simplify.
- Samples observed: `samples/a` small (all reports eyeballable), b medium, c large; original outputs for a printed during T0 survey (plots/leases/duties/usage/monthly/losses/shares/credit) - use as sanity reference, but differential harness is the real check.
