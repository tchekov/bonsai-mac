# 16g-all, pass `2026-12-10-2241-m1pro-16g`

- status: stopped; started 2026-12-10T22:41:22, finished 2026-12-12T11:56:40
- model: Ternary Bonsai 2.5 27B (`bonsai`): the lines without -m ran on it
- machine: Apple M1 Pro · 16 GB
- versions: bonsai 0.5.1, pi 1.8.0, problems v1.0
- written by bonsai after every run; interpretation goes in `analysis.md` next to this file

## Results

| # | problem | mode | model · profile | score | time | sessions | ended | report |
| --- | --- | --- | --- | ---: | ---: | ---: | --- | --- |
| 1 | parson-array-find | multi | bonsai Q2_0 · fast | 15/15 | 52 min | 4 | finished | [2026-12-10-2241](../../../../runs/legacy/2026-12-10-2241-m1pro-16g-parson-array-find-multi-pi-fast/report.md) |
| 2 | parson-json-pointer | multi | bonsai Q2_0 · fast | 44/44 | 3.6 h | 9 | finished | [2026-12-10-2333](../../../../runs/legacy/2026-12-10-2333-m1pro-16g-parson-json-pointer-multi-pi-fast/report.md) |
| 3 | parson-json-patch | multi | bonsai Q2_0 · fast | 123/124 | 7.2 h | 10 | finished | [2026-12-11-1919](../../../../runs/legacy/2026-12-11-1919-m1pro-16g-parson-json-patch-multi-pi-fast/report.md) |
| 4 | orderdesk-refactor | multi | bonsai Q2_0 · fast | 69/71 | 3.8 h | 11 | finished | [2026-12-12-0230](../../../../runs/legacy/2026-12-12-0230-m1pro-16g-orderdesk-refactor-multi-pi-fast/report.md) |
| 5 | sqlite-reports | multi | bonsai Q2_0 · fast | 30/32 | 2.1 h | 15 | finished | [2026-12-12-0617](../../../../runs/legacy/2026-12-12-0617-m1pro-16g-sqlite-reports-multi-pi-fast/report.md) |
| 6 | signup-a11y | multi | bonsai Q2_0 · fast | 33/35 | 3.5 h | 14 | finished | [2026-12-12-0823](../../../../runs/legacy/2026-12-12-0823-m1pro-16g-signup-a11y-multi-pi-fast/report.md) |

*Score*: milestones, levels or critical requirements reached, or hidden tests passed. One run is one sample.

## Speed and memory

| # | problem | writing | reading prompts | tokens/s | tokens written | full contexts | cut off by the budget | wired GB, median | wired GB, peak | available GB, least |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | parson-array-find | 42 min | 10 min | 8.4 | 21.0K | 0 | 2 of 49 | 12.3 | 12.7 | 0.6 |
| 2 | parson-json-pointer | 2.7 h | 52 min | 8.0 | 78.4K | 0 | 5 of 150 | 12.4 | 12.8 | 0.6 |
| 3 | parson-json-patch | 5.6 h | 1.6 h | 7.7 | 154.9K | 2 | 20 of 219 | 12.5 | 12.9 | 0.5 |
| 4 | orderdesk-refactor | 2.9 h | 51 min | 8.0 | 84.6K | 0 | 10 of 119 | 12.5 | 12.7 | 0.6 |
| 5 | sqlite-reports | 1.4 h | 42 min | 8.4 | 42.3K | 0 | 2 of 114 | 12.5 | 12.7 | 0.6 |
| 6 | signup-a11y | 2.5 h | 1.1 h | 8.1 | 72.9K | 0 | 8 of 133 | 12.5 | 13.2 | 0.5 |

*Writing*, *reading prompts* and *tokens/s* are the model server's own times. *Full contexts*: sessions that ended because the context was nearly full. *Cut off by the budget*: steps whose reasoning was stopped by the reasoning budget.

Tokens per second by context:

| # | problem | 0–16K | 16–24K | 24–32K | 32–40K | 40–48K |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 1 | parson-array-find | 8.5 | 8.1 |  |  |  |
| 2 | parson-json-pointer | 8.5 | 8.1 | 7.7 | 7.5 |  |
| 3 | parson-json-patch | 8.6 | 8.1 | 7.7 | 7.4 | 7.1 |
| 4 | orderdesk-refactor | 8.5 | 8.1 | 7.7 | 7.5 |  |
| 5 | sqlite-reports | 8.4 | 8.3 |  |  |  |
| 6 | signup-a11y | 8.4 | 8.1 | 7.8 | 7.4 |  |

## Not run

- line 7 (semver-tests, multi, bonsai · fast): attempted (2026-12-12-1156-m1pro-16g-semver-tests-multi-pi-fast)
- line 8 (sales-report, multi, bonsai · fast): not run
- line 9 (ledger-import, multi, bonsai · fast): not run
