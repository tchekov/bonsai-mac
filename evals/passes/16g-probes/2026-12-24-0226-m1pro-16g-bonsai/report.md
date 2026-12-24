# 16g-probes, pass `2026-12-24-0226-m1pro-16g-bonsai`

- status: complete; started 2026-12-24T02:26:39, finished 2026-12-24T05:57:26
- model: Ternary Bonsai 2.5 27B (`bonsai`): the lines without -m ran on it
- machine: Apple M1 Pro · 16 GB
- versions: bonsai 0.8.0, pi 1.11.0, problems v2.0
- written by bonsai after every run; interpretation goes in `analysis.md` next to this file

## Results

| # | problem | mode | model · profile | score | missing | time | sessions | ended | report |
| --- | --- | --- | --- | ---: | --- | ---: | ---: | --- | --- |
| 3 | parson-array-find | single · no compaction | bonsai PTQ1_0 · lite | 15/15 | make test: make: *** [test] Abort trap: 6 | 59 min | 1 | context full | [2026-12-24-0251](../../../runs/2026-12-24-0251-m1pro-16g-parson-array-find-single-pi-bonsai-lite/report.md) |
| 4 | kennel | single · no compaction | bonsai PTQ1_0 · fast | 1/3 | every dog on the sheet, runs taken and free | 30 min | 1 | context full | [2026-12-24-0350](../../../runs/2026-12-24-0350-m1pro-16g-kennel-single-pi-bonsai-fast/report.md) |
| 5 | sightings | single · no compaction | bonsai PTQ1_0 · fast | 3/3 |  | 32 min | 1 | finished | [2026-12-24-0420](../../../runs/2026-12-24-0420-m1pro-16g-sightings-single-pi-bonsai-fast/report.md) |
| 6 | ledger-import | single · no compaction | bonsai PTQ1_0 · fast | 14/20 |  | 29 min | 1 | finished | [2026-12-24-0451](../../../runs/2026-12-24-0451-m1pro-16g-ledger-import-single-pi-bonsai-fast/report.md) |
| 7 | sales-report | single · no compaction | bonsai PTQ1_0 · fast | 25/25 |  | 36 min | 1 | finished | [2026-12-24-0521](../../../runs/2026-12-24-0521-m1pro-16g-sales-report-single-pi-bonsai-fast/report.md) |

*Score*: milestones, levels or critical requirements reached, or hidden tests passed. *Missing*: for levels, what was measured. One run is one sample.

## Speed and memory

| # | problem | writing | reading prompts | tokens/s | tokens written | full contexts | cut off by the budget | wired GB, median | wired GB, peak | available GB, least |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 3 | parson-array-find | 49 min | 10 min | 6.9 | 20.3K | 0 | 1 of 32 | 8.2 | 8.3 | 3.2 |
| 4 | kennel | 18 min | 11 min | 10.8 | 11.7K | 0 | 3 of 18 | 10.3 | 10.5 | 1.8 |
| 5 | sightings | 26 min | 6 min | 12.3 | 18.9K | 0 | 2 of 25 | 10.2 | 10.3 | 1.8 |
| 6 | ledger-import | 26 min | 4 min | 12.7 | 19.5K | 0 | 3 of 20 | 10.2 | 10.3 | 1.9 |
| 7 | sales-report | 31 min | 5 min | 12.0 | 22.5K | 0 | 3 of 20 | 10.2 | 10.3 | 1.9 |

*Writing*, *reading prompts* and *tokens/s* are the model server's own times. *Full contexts*: sessions that ended because the context was nearly full. *Cut off by the budget*: steps whose reasoning was stopped by the reasoning budget.

Tokens per second by context:

| # | problem | 0–16K | 16–24K | 24–32K | 32–40K | 40–48K |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 3 | parson-array-find |  | 8.5 | 7.3 | 6.4 | 5.8 |
| 4 | kennel |  |  | 11.6 | 10.8 | 10.3 |
| 5 | sightings | 13.4 | 12.4 | 11.5 |  |  |
| 6 | ledger-import | 13.6 | 12.4 | 11.5 |  |  |
| 7 | sales-report | 13.9 | 12.6 | 11.4 | 10.8 |  |

## Benchmarks

| # | model · profile | KV | batch | prompt | reading t/s | writing t/s | wired GB | server GB | pressure |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 1 | bonsai PTQ1_0 · lite | q4_0 | 256 | 4K | 54.8 | 12.99 | 8.1 | 1.5 | normal |
| 1 | bonsai PTQ1_0 · lite | q4_0 | 256 | 30K | 47.3 | 6.99 | 8.0 | 1.5 | normal |
| 2 | bonsai PTQ1_0 · fast | f16 | 256 | 4K | 54.8 | 14.54 | 10.2 | 3.6 | normal |
| 2 | bonsai PTQ1_0 · fast | f16 | 256 | 30K | 48.1 | 11.3 | 10.1 | 3.6 | normal |
