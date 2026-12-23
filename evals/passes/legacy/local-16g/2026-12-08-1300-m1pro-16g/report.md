# local-16g, pass `2026-12-08-1300-m1pro-16g`

- status: complete; started 2026-12-08T13:00:23, finished 2026-12-08T20:58:35
- model: Ternary Bonsai 2.5 27B (`bonsai`): the lines without -m ran on it
- machine: Apple M1 Pro · 16 GB
- versions: bonsai 0.5.0, pi 1.8.0, problems v1.0
- written by bonsai after every run; interpretation goes in `analysis.md` next to this file

## Results

| # | problem | mode | model · profile | score | time | sessions | ended | report |
| --- | --- | --- | --- | ---: | ---: | ---: | --- | --- |
| 4 | parson-array-find | multi | bonsai Q2_0 · fast | 15/15 | 40 min | 4 | finished | [2026-12-08-1421](../../../../runs/legacy/2026-12-08-1421-m1pro-16g-parson-array-find-multi-pi-fast/report.md) |
| 5 | parson-json-pointer | multi | bonsai Q2_0 · fast | 44/44 | 2.2 h | 7 | finished | [2026-12-08-1847](../../../../runs/legacy/2026-12-08-1847-m1pro-16g-parson-json-pointer-multi-pi-fast/report.md) |

*Score*: milestones, levels or critical requirements reached, or hidden tests passed. One run is one sample.

## Speed and memory

| # | problem | writing | reading prompts | tokens/s | tokens written | full contexts | cut off by the budget | wired GB, median | wired GB, peak | available GB, least |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 4 | parson-array-find | 30 min | 9 min | 8.5 | 15.5K | 0 | 1 of 38 | 12.2 | 12.3 | 0.8 |
| 5 | parson-json-pointer | 1.8 h | 21 min | 8.2 | 53.6K | 0 | 4 of 109 | 12.4 | 13.0 | 0.5 |

*Writing*, *reading prompts* and *tokens/s* are the model server's own times. *Full contexts*: sessions that ended because the context was nearly full. *Cut off by the budget*: steps whose reasoning was stopped by the reasoning budget.

Tokens per second by context:

| # | problem | 0–16K | 16–24K | 24–32K | 32–40K |
| --- | --- | ---: | ---: | ---: | ---: |
| 4 | parson-array-find | 8.5 |  |  |  |
| 5 | parson-json-pointer | 8.5 | 8.1 | 7.7 | 7.5 |

## Benchmarks

| # | model · profile | KV | batch | prompt | reading t/s | writing t/s | wired GB | server GB | pressure |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 1 | bonsai Q2_0 · lite | q4_0 | 512 | 4K | 64.1 | 8.34 | 10.2 | 1.4 | normal |
| 1 | bonsai Q2_0 · lite | q4_0 | 512 | 30K | 56.0 | 5.3 | 10.2 | 1.5 | normal |
| 2 | bonsai Q2_0 · fast | f16 | 512 | 4K | 64.8 | 8.92 | 12.3 | 3.6 | normal |
| 2 | bonsai Q2_0 · fast | f16 | 512 | 30K | 56.0 | 7.6 | 12.7 | 3.7 | normal |

## Not run

- line 3 (parson-array-find, single · no compaction, bonsai · lite): not run
