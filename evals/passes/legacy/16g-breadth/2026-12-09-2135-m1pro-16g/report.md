# 16g-breadth, pass `2026-12-09-2135-m1pro-16g`

- status: stopped; started 2026-12-09T21:35:58, finished 2026-12-10T10:39:19
- model: Ternary Bonsai 2.5 27B (`bonsai`): the lines without -m ran on it
- machine: Apple M1 Pro · 16 GB
- versions: bonsai 0.5.1, pi 1.8.0, problems v1.0
- written by bonsai after every run; interpretation goes in `analysis.md` next to this file

## Results

| # | problem | mode | model · profile | score | time | sessions | ended | report |
| --- | --- | --- | --- | ---: | ---: | ---: | --- | --- |
| 1 | sqlite-reports | multi | bonsai Q2_0 · fast | 32/32 | 2.8 h | 15 | finished | [2026-12-09-2136](../../../../runs/legacy/2026-12-09-2136-m1pro-16g-sqlite-reports-multi-pi-fast/report.md) |
| 2 | signup-a11y | multi | bonsai Q2_0 · fast | 35/35 | 3.3 h | 12 | finished | [2026-12-10-0023](../../../../runs/legacy/2026-12-10-0023-m1pro-16g-signup-a11y-multi-pi-fast/report.md) |
| 3 | semver-tests | multi | bonsai Q2_0 · fast | 48/50 | 3.1 h | 9 | finished | [2026-12-10-0341](../../../../runs/legacy/2026-12-10-0341-m1pro-16g-semver-tests-multi-pi-fast/report.md) |
| 4 | sales-report | multi | bonsai Q2_0 · fast | 25/25 | 1.7 h | 7 | finished | [2026-12-10-0646](../../../../runs/legacy/2026-12-10-0646-m1pro-16g-sales-report-multi-pi-fast/report.md) |
| 6 | sqlite-reports | single · no compaction | bonsai Q2_0 · fast | 0/32 | 21 min | 1 | context full | [2026-12-10-0826](../../../../runs/legacy/2026-12-10-0826-m1pro-16g-sqlite-reports-single-pi-fast/report.md) |
| 7 | signup-a11y | single · no compaction | bonsai Q2_0 · fast | 35/35 | 1.2 h | 1 | finished | [2026-12-10-0847](../../../../runs/legacy/2026-12-10-0847-m1pro-16g-signup-a11y-single-pi-fast/report.md) |

*Score*: milestones, levels or critical requirements reached, or hidden tests passed. One run is one sample.

## Speed and memory

| # | problem | writing | reading prompts | tokens/s | tokens written | full contexts | cut off by the budget | wired GB, median | wired GB, peak | available GB, least |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | sqlite-reports | 2.0 h | 49 min | 8.3 | 58.5K | 0 | 2 of 153 | 12.2 | 12.6 | 0.6 |
| 2 | signup-a11y | 2.6 h | 42 min | 8.1 | 76.1K | 0 | 10 of 113 | 12.1 | 12.2 | 0.7 |
| 3 | semver-tests | 2.6 h | 30 min | 8.2 | 75.8K | 0 | 11 of 101 | 12.2 | 12.2 | 0.7 |
| 4 | sales-report | 1.4 h | 18 min | 8.3 | 40.6K | 0 | 3 of 71 | 12.1 | 12.2 | 0.7 |
| 6 | sqlite-reports | 6 min | 15 min | 7.2 | 2.8K | 0 | 1 of 4 | 12.4 | 12.5 | 0.7 |
| 7 | signup-a11y | 1.1 h | 6 min | 7.9 | 31.7K | 0 | 3 of 32 | 12.4 | 12.6 | 0.6 |

*Writing*, *reading prompts* and *tokens/s* are the model server's own times. *Full contexts*: sessions that ended because the context was nearly full. *Cut off by the budget*: steps whose reasoning was stopped by the reasoning budget.

Tokens per second by context:

| # | problem | 0–16K | 16–24K | 24–32K | 32–40K | 40–48K |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 1 | sqlite-reports | 8.4 | 8.2 | 7.8 |  |  |
| 2 | signup-a11y | 8.4 | 8.1 | 7.8 | 7.5 |  |
| 3 | semver-tests | 8.5 | 8.2 | 7.7 |  |  |
| 4 | sales-report | 8.4 | 8.1 |  |  |  |
| 6 | sqlite-reports | 9.0 |  |  |  | 6.9 |
| 7 | signup-a11y | 8.5 | 8.1 | 7.7 | 7.4 | 7.2 |

## Not run

- line 5 (ledger-import, multi, bonsai · fast): not run
- line 8 (semver-tests, single · no compaction, bonsai · fast): attempted (2026-12-10-0959-m1pro-16g-semver-tests-single-pi-fast)
- line 9 (sales-report, single · no compaction, bonsai · fast): not run
- line 10 (ledger-import, single · no compaction, bonsai · fast): not run
