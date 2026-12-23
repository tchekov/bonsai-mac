# hard-16g, pass `2026-12-08-2121-m1pro-16g`

- status: running; started 2026-12-08T21:21:56
- model: Ternary Bonsai 2.5 27B (`bonsai`): the lines without -m ran on it
- machine: Apple M1 Pro · 16 GB
- versions: bonsai 0.5.0, pi 1.8.0, problems v1.0
- written by bonsai after every run; interpretation goes in `analysis.md` next to this file

## Results

| # | problem | mode | model · profile | score | time | sessions | ended | report |
| --- | --- | --- | --- | ---: | ---: | ---: | --- | --- |
| 1 | parson-json-patch | multi | bonsai Q2_0 · fast | 124/124 | 5.4 h | 9 | stopped | [2026-12-08-2122](../../../../runs/legacy/2026-12-08-2122-m1pro-16g-parson-json-patch-multi-pi-fast/report.md) |
| 2 | parson-json-patch | multi | bonsai Q2_0 · long | 123/124 | 11.2 h | 9 | finished | [2026-12-09-0247](../../../../runs/legacy/2026-12-09-0247-m1pro-16g-parson-json-patch-multi-pi-long/report.md) |

*Score*: milestones, levels or critical requirements reached, or hidden tests passed. One run is one sample.

## Speed and memory

| # | problem | writing | reading prompts | tokens/s | tokens written | full contexts | cut off by the budget | wired GB, median | wired GB, peak | available GB, least |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | parson-json-patch | 4.7 h | 43 min | 7.8 | 131.8K | 4 | 20 of 151 | 12.6 | 12.9 | 0.6 |
| 2 | parson-json-patch | 10.2 h | 1.1 h | 5.1 | 187.3K | 0 | 21 of 272 | 12.5 | 12.8 | 0.6 |

*Writing*, *reading prompts* and *tokens/s* are the model server's own times. *Full contexts*: sessions that ended because the context was nearly full. *Cut off by the budget*: steps whose reasoning was stopped by the reasoning budget.

Tokens per second by context:

| # | problem | 0–16K | 16–24K | 24–32K | 32–40K | 40–48K | 48–64K | 64–96K |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | parson-json-patch | 8.5 | 8.1 | 7.8 | 7.4 | 7.2 |  |  |
| 2 | parson-json-patch | 7.1 | 6.2 | 5.5 | 5.0 | 4.6 | 4.0 | 3.6 |

## Not run

- line 3 (orderdesk-refactor, multi, bonsai · fast): not run
- line 4 (parson-json-patch, multi, bonsai · fast64): failed (2026-12-09-1402-m1pro-16g-parson-json-patch-multi-pi-fast64)
