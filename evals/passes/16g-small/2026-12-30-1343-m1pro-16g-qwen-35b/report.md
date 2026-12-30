# 16g-small, pass `2026-12-30-1343-m1pro-16g-qwen-35b`

- status: stopped; started 2026-12-30T13:43:02, finished 2026-12-30T14:25:50
- model: Qwen4 35B-A3B (`qwen-35b`): the lines without -m ran on it
- machine: Apple M1 Pro · 16 GB
- versions: bonsai 0.9.0, pi 1.11.0, problems v2.1
- written by bonsai after every run; interpretation goes in `analysis.md` next to this file

## Results

| # | problem | mode | model · profile | score | missing | time | sessions | ended | report |
| --- | --- | --- | --- | ---: | --- | ---: | ---: | --- | --- |
| 2 | waterbook | multi | qwen-35b UD-IQ2_XXS · fast | 0/8 · 0% | plots, leases, duties, usage, monthly, losses, shares, credit | 14 min | 1 | finished | [2026-12-30-1350](../../../runs/2026-12-30-1350-m1pro-16g-waterbook-multi-pi-qwen-35b-fast/report.md) |

*Score*: milestones, levels or requirements reached, or hidden tests passed. The percentage: how many hidden tests passed, or how much of the way to the last level is done. *Missing*: for levels, what was measured. One run is one sample.

## Speed and memory

| # | problem | writing | reading prompts | tokens/s | tokens written | full contexts | cut off by the budget | wired GB, median | wired GB, peak | available GB, least |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | waterbook | 10 min | 4 min | 18.1 | 9.9K | 0 | 4 of 10 | 11.6 | 11.6 | 0.9 |

*Writing*, *reading prompts* and *tokens/s* are the model server's own times. *Full contexts*: sessions that ended because the context was nearly full. *Cut off by the budget*: steps whose reasoning was stopped by the reasoning budget.

The speeds leave out what says nothing about the model:

- line 2, waterbook: a step in which the Mac slept for 20 min

Tokens per second by context:

| # | problem | 16–24K | 24–32K |
| --- | --- | ---: | ---: |
| 2 | waterbook | 17.8 | 19.0 |

## Benchmarks

| # | model · profile | KV | batch | prompt | reading t/s | writing t/s | wired GB | server GB | pressure |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 1 | qwen-35b UD-IQ2_XXS · fast | f16 | 512 | 4K | 87.9 | 17.9 | 11.6 | 1.6 | normal |
| 1 | qwen-35b UD-IQ2_XXS · fast | f16 | 512 | 31K | 84.4 | 16.18 | 11.8 | 1.6 | normal |

## Not run

- line 3 (sightings, single · no compaction, qwen-35b · fast): attempted (2026-12-30-1425-m1pro-16g-sightings-single-pi-qwen-35b-fast)
