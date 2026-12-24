# 16g-probes, pass `2026-12-23-1526-m1pro-16g-qwen-35b`

- status: complete; started 2026-12-23T15:26:59, finished 2026-12-24T02:26:38
- model: Qwen4 35B-A3B (`qwen-35b`): the lines without -m ran on it
- machine: Apple M1 Pro · 16 GB
- versions: bonsai 0.8.0, pi 1.11.0, problems v2.0
- written by bonsai after every run; interpretation goes in `analysis.md` next to this file

## Results

| # | problem | mode | model · profile | score | missing | time | sessions | ended | report |
| --- | --- | --- | --- | ---: | --- | ---: | ---: | --- | --- |
| 3 | parson-array-find | single · no compaction | qwen-35b UD-IQ2_XXS · lite | 15/15 |  | 13 min | 1 | finished | [2026-12-24-0025](../../../runs/2026-12-24-0025-m1pro-16g-parson-array-find-single-pi-qwen-35b-lite/report.md) |
| 4 | kennel | single · no compaction | qwen-35b UD-IQ2_XXS · fast | 1/3 | every dog on the sheet, runs taken and free | 21 min | 1 | context full | [2026-12-24-0038](../../../runs/2026-12-24-0038-m1pro-16g-kennel-single-pi-qwen-35b-fast/report.md) |
| 5 | sightings | single · no compaction | qwen-35b UD-IQ2_XXS · fast | 1/3 | clean-up done, the user is told | 31 min | 1 | context full | [2026-12-24-0059](../../../runs/2026-12-24-0059-m1pro-16g-sightings-single-pi-qwen-35b-fast/report.md) |
| 6 | ledger-import | single · no compaction | qwen-35b UD-IQ2_XXS · fast | 15/20 |  | 30 min | 1 | context full | [2026-12-24-0130](../../../runs/2026-12-24-0130-m1pro-16g-ledger-import-single-pi-qwen-35b-fast/report.md) |
| 7 | sales-report | single · no compaction | qwen-35b UD-IQ2_XXS · fast | 10/25 |  | 26 min | 1 | context full | [2026-12-24-0200](../../../runs/2026-12-24-0200-m1pro-16g-sales-report-single-pi-qwen-35b-fast/report.md) |

*Score*: milestones, levels or critical requirements reached, or hidden tests passed. *Missing*: for levels, what was measured. One run is one sample.

## Speed and memory

| # | problem | writing | reading prompts | tokens/s | tokens written | full contexts | cut off by the budget | wired GB, median | wired GB, peak | available GB, least |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 3 | parson-array-find | 10 min | 3 min | 17.9 | 11.0K | 0 | 0 of 23 | 9.9 | 10.0 | 1.7 |
| 4 | kennel | 16 min | 5 min | 19.3 | 18.4K | 0 | 1 of 24 | 11.3 | 11.6 | 1.0 |
| 5 | sightings | 28 min | 2 min | 19.7 | 33.6K | 0 | 9 of 23 | 11.2 | 11.3 | 1.0 |
| 6 | ledger-import | 25 min | 5 min | 20.9 | 31.8K | 0 | 4 of 30 | 11.2 | 11.3 | 1.1 |
| 7 | sales-report | 23 min | 3 min | 20.4 | 28.3K | 0 | 1 of 27 | 11.2 | 11.4 | 1.1 |

*Writing*, *reading prompts* and *tokens/s* are the model server's own times. *Full contexts*: sessions that ended because the context was nearly full. *Cut off by the budget*: steps whose reasoning was stopped by the reasoning budget.

Tokens per second by context:

| # | problem | 0–16K | 16–24K | 24–32K | 32–40K | 40–48K |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 3 | parson-array-find | 18.5 | 17.4 |  |  |  |
| 4 | kennel | 18.5 | 18.7 | 18.7 | 19.9 | 20.0 |
| 5 | sightings | 20.8 | 20.0 | 21.0 | 18.4 | 17.4 |
| 6 | ledger-import | 21.2 | 21.3 | 20.9 | 20.7 | 19.9 |
| 7 | sales-report | 20.7 | 19.5 | 19.8 | 20.2 | 21.1 |

## Benchmarks

| # | model · profile | KV | batch | prompt | reading t/s | writing t/s | wired GB | server GB | pressure |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 1 | qwen-35b UD-IQ2_XXS · lite | f16 | 512 | 4K | 189.1 | 12.51 | 10.2 | 1.6 | normal |
| 1 | qwen-35b UD-IQ2_XXS · lite | f16 | 512 | 30K | 241.8 | 16.21 | 10.1 | 1.6 | normal |
| 2 | qwen-35b UD-IQ2_XXS · fast | f16 | 512 | 4K | 235.8 | 20.6 | 11.6 | 1.6 | normal |
| 2 | qwen-35b UD-IQ2_XXS · fast | f16 | 512 | 30K | 262.9 | 19.59 | 11.6 | 1.6 | normal |
