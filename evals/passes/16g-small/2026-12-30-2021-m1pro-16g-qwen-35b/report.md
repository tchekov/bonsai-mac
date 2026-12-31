# 16g-small, pass `2026-12-30-2021-m1pro-16g-qwen-35b`

- status: complete; started 2026-12-30T20:21:48, finished 2026-12-31T03:42:04
- model: Qwen4 35B-A3B (`qwen-35b`): the lines without -m ran on it
- machine: Apple M1 Pro · 16 GB
- versions: bonsai 0.9.0, pi 1.11.0, problems v2.1
- written by bonsai after every run; interpretation goes in `analysis.md` next to this file

## Results

| # | problem | mode | model · profile | score | missing | time | sessions | ended | report |
| --- | --- | --- | --- | ---: | --- | ---: | ---: | --- | --- |
| 2 | waterbook | multi | qwen-35b UD-IQ2_XXS · fast | 2/8 · 37% | duties, usage, monthly, losses, shares, credit | 2.3 h | 9 | time limit | [2026-12-30-2030](../../../runs/2026-12-30-2030-m1pro-16g-waterbook-multi-pi-qwen-35b-fast/report.md) |
| 3 | sightings | single · no compaction | qwen-35b UD-IQ2_XXS · fast | 7/7 |  | 23 min | 1 | finished | [2026-12-31-0318](../../../runs/2026-12-31-0318-m1pro-16g-sightings-single-pi-qwen-35b-fast/report.md) |

*Score*: milestones, levels or requirements reached, or hidden tests passed. The percentage: how many hidden tests passed, or how much of the way to the last level is done. *Missing*: for levels, what was measured. One run is one sample.

## Speed and memory

| # | problem | writing | reading prompts | tokens/s | tokens written | full contexts | cut off by the budget | wired GB, median | wired GB, peak | available GB, least |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | waterbook | 1.7 h | 32 min | 20.6 | 123.6K | 0 | 21 of 146 | 11.6 | 11.8 | 1.0 |
| 3 | sightings | 21 min | 2 min | 19.2 | 23.7K | 0 | 5 of 21 | 11.6 | 11.8 | 1.0 |

*Writing*, *reading prompts* and *tokens/s* are the model server's own times. *Full contexts*: sessions that ended because the context was nearly full. *Cut off by the budget*: steps whose reasoning was stopped by the reasoning budget.

Tokens per second by context:

| # | problem | 0–16K | 16–24K | 24–32K | 32–40K |
| --- | --- | ---: | ---: | ---: | ---: |
| 2 | waterbook | 21.5 | 20.7 | 20.7 | 19.6 |
| 3 | sightings | 19.3 | 19.4 | 18.8 |  |

## Benchmarks

| # | model · profile | KV | batch | prompt | reading t/s | writing t/s | wired GB | server GB | pressure |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 1 | qwen-35b UD-IQ2_XXS · fast | q4_0 | 512 | 4K | 181.6 | 21.5 | 11.7 | 1.6 | normal |
| 1 | qwen-35b UD-IQ2_XXS · fast | q4_0 | 512 | 31K | 175.6 | 19.67 | 11.8 | 1.6 | normal |
