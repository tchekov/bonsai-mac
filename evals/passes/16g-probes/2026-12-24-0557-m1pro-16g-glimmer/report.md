# 16g-probes, pass `2026-12-24-0557-m1pro-16g-glimmer`

- status: complete; started 2026-12-24T05:57:27, finished 2026-12-24T09:43:04
- model: Muse Glimmer 1.5 30B (`glimmer`): the lines without -m ran on it
- machine: Apple M1 Pro · 16 GB
- versions: bonsai 0.8.0, pi 1.11.0, problems v2.0
- written by bonsai after every run; interpretation goes in `analysis.md` next to this file

## Results

| # | problem | mode | model · profile | score | missing | time | sessions | ended | report |
| --- | --- | --- | --- | ---: | --- | ---: | ---: | --- | --- |
| 3 | parson-array-find | single · no compaction | glimmer UD-IQ2_XXS · lite | 15/15 |  | 27 min | 1 | finished | [2026-12-24-0619](../../../runs/2026-12-24-0619-m1pro-16g-parson-array-find-single-pi-glimmer-lite/report.md) |
| 4 | kennel | single · no compaction | glimmer UD-IQ2_XXS · fast | 1/3 | every dog on the sheet, runs taken and free | 35 min | 1 | context full | [2026-12-24-0646](../../../runs/2026-12-24-0646-m1pro-16g-kennel-single-pi-glimmer-fast/report.md) |
| 5 | sightings | single · no compaction | glimmer UD-IQ2_XXS · fast | 3/3 |  | 60 min | 1 | finished | [2026-12-24-0722](../../../runs/2026-12-24-0722-m1pro-16g-sightings-single-pi-glimmer-fast/report.md) |
| 6 | ledger-import | single · no compaction | glimmer UD-IQ2_XXS · fast | 17/20 |  | 55 min | 1 | finished | [2026-12-24-0822](../../../runs/2026-12-24-0822-m1pro-16g-ledger-import-single-pi-glimmer-fast/report.md) |
| 7 | sales-report | single · no compaction | glimmer UD-IQ2_XXS · fast | 14/25 |  | 26 min | 1 | finished | [2026-12-24-0917](../../../runs/2026-12-24-0917-m1pro-16g-sales-report-single-pi-glimmer-fast/report.md) |

*Score*: milestones, levels or critical requirements reached, or hidden tests passed. *Missing*: for levels, what was measured. One run is one sample.

## Speed and memory

| # | problem | writing | reading prompts | tokens/s | tokens written | full contexts | cut off by the budget | wired GB, median | wired GB, peak | available GB, least |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 3 | parson-array-find | 19 min | 8 min | 6.0 | 6.8K | 0 | 0 of 17 | 11.4 | 11.4 | 1.2 |
| 4 | kennel | 23 min | 12 min | 6.2 | 8.8K | 0 | 0 of 16 | 11.9 | 11.9 | 0.9 |
| 5 | sightings | 55 min | 4 min | 6.4 | 21.4K | 0 | 0 of 32 | 11.9 | 11.9 | 0.9 |
| 6 | ledger-import | 50 min | 5 min | 6.4 | 19.3K | 0 | 0 of 17 | 11.9 | 11.9 | 0.9 |
| 7 | sales-report | 22 min | 3 min | 6.5 | 8.8K | 0 | 0 of 15 | 11.9 | 12.2 | 0.9 |

*Writing*, *reading prompts* and *tokens/s* are the model server's own times. *Full contexts*: sessions that ended because the context was nearly full. *Cut off by the budget*: steps whose reasoning was stopped by the reasoning budget.

Tokens per second by context:

| # | problem | 0–16K | 16–24K | 24–32K | 32–40K | 40–48K |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 3 | parson-array-find | 6.4 | 6.1 | 5.9 |  |  |
| 4 | kennel | 6.7 | 6.4 | 6.3 | 6.2 | 6.0 |
| 5 | sightings | 6.6 | 6.4 | 6.3 | 6.2 |  |
| 6 | ledger-import | 6.6 | 6.4 | 6.3 |  |  |
| 7 | sales-report | 6.6 | 6.4 |  |  |  |

## Benchmarks

| # | model · profile | KV | batch | prompt | reading t/s | writing t/s | wired GB | server GB | pressure |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 1 | glimmer UD-IQ2_XXS · lite | q4_0 | 256 | 4K | 58.5 | 6.51 | 11.5 | 0.4 | normal |
| 1 | glimmer UD-IQ2_XXS · lite | q4_0 | 256 | 30K | 53.8 | 5.83 | 11.5 | 0.5 | normal |
| 2 | glimmer UD-IQ2_XXS · fast | f16 | 256 | 4K | 58.6 | 6.68 | 11.9 | 1.1 | normal |
| 2 | glimmer UD-IQ2_XXS · fast | f16 | 256 | 30K | 54.1 | 6.26 | 12.1 | 1.1 | normal |
