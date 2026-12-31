# 16g-small, pass `2026-12-30-1850-m1pro-16g-glimmer`

- status: complete; started 2026-12-30T18:50:14, finished 2026-12-31T04:23:08
- model: Muse Glimmer 1.5 30B (`glimmer`): the lines without -m ran on it
- machine: Apple M1 Pro · 16 GB
- versions: bonsai 0.9.0, pi 1.11.0, problems v2.1
- written by bonsai after every run; interpretation goes in `analysis.md` next to this file

## Results

| # | problem | mode | model · profile | score | missing | time | sessions | ended | report |
| --- | --- | --- | --- | ---: | --- | ---: | ---: | --- | --- |
| 2 | waterbook | multi | glimmer UD-IQ2_XXS · fast | 4/8 · 50% | monthly, losses, shares, credit | 2.3 h | 6 | time limit | [2026-12-30-2247](../../../runs/2026-12-30-2247-m1pro-16g-waterbook-multi-pi-glimmer-fast/report.md) |
| 3 | sightings | single · no compaction | glimmer UD-IQ2_XXS · fast | 6/7 | cause fixed or named | 41 min | 1 | finished | [2026-12-31-0342](../../../runs/2026-12-31-0342-m1pro-16g-sightings-single-pi-glimmer-fast/report.md) |

*Score*: milestones, levels or requirements reached, or hidden tests passed. The percentage: how many hidden tests passed, or how much of the way to the last level is done. *Missing*: for levels, what was measured. One run is one sample.

## Speed and memory

| # | problem | writing | reading prompts | tokens/s | tokens written | full contexts | cut off by the budget | wired GB, median | wired GB, peak | available GB, least |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | waterbook | 1.7 h | 31 min | 6.3 | 39.1K | 0 | 4 of 69 | 12.3 | 12.4 | 0.8 |
| 3 | sightings | 37 min | 4 min | 6.4 | 14.0K | 0 | 0 of 27 | 12.1 | 12.2 | 0.8 |

*Writing*, *reading prompts* and *tokens/s* are the model server's own times. *Full contexts*: sessions that ended because the context was nearly full. *Cut off by the budget*: steps whose reasoning was stopped by the reasoning budget.

Tokens per second by context:

| # | problem | 0–16K | 16–24K | 24–32K |
| --- | --- | ---: | ---: | ---: |
| 2 | waterbook | 6.4 | 6.3 | 6.2 |
| 3 | sightings | 6.5 | 6.3 | 6.2 |

## Benchmarks

| # | model · profile | KV | batch | prompt | reading t/s | writing t/s | wired GB | server GB | pressure |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 1 | glimmer UD-IQ2_XXS · fast | f16 | 256 | 4K | 56.8 | 6.48 | 12.2 | 1.1 | normal |
| 1 | glimmer UD-IQ2_XXS · fast | f16 | 256 | 30K | 52.7 | 6.09 | 12.3 | 1.1 | normal |
