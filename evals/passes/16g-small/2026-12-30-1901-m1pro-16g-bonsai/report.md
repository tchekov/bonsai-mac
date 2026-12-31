# 16g-small, pass `2026-12-30-1901-m1pro-16g-bonsai`

- status: complete; started 2026-12-30T19:01:42, finished 2026-12-31T05:07:07
- model: Ternary Bonsai 2.5 27B (`bonsai`): the lines without -m ran on it
- machine: Apple M1 Pro · 16 GB
- versions: bonsai 0.9.0, pi 1.11.0, problems v2.1
- written by bonsai after every run; interpretation goes in `analysis.md` next to this file

## Results

| # | problem | mode | model · profile | score | missing | time | sessions | ended | report |
| --- | --- | --- | --- | ---: | --- | ---: | ---: | --- | --- |
| 2 | waterbook | multi | bonsai PTQ1_0 · fast | 0/8 · 2% | plots, leases, duties, usage, monthly, losses, shares, credit | 2.3 h | 3 | time limit | [2026-12-31-0102](../../../runs/2026-12-31-0102-m1pro-16g-waterbook-multi-pi-bonsai-fast/report.md) |
| 3 | sightings | single · no compaction | bonsai PTQ1_0 · fast | 6/7 | corrections survive | 44 min | 1 | finished | [2026-12-31-0423](../../../runs/2026-12-31-0423-m1pro-16g-sightings-single-pi-bonsai-fast/report.md) |

*Score*: milestones, levels or requirements reached, or hidden tests passed. The percentage: how many hidden tests passed, or how much of the way to the last level is done. *Missing*: for levels, what was measured. One run is one sample.

## Speed and memory

| # | problem | writing | reading prompts | tokens/s | tokens written | full contexts | cut off by the budget | wired GB, median | wired GB, peak | available GB, least |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | waterbook | 1.7 h | 35 min | 11.5 | 68.7K | 1 | 15 of 60 | 10.5 | 10.7 | 1.5 |
| 3 | sightings | 39 min | 5 min | 12.0 | 27.9K | 0 | 4 of 33 | 10.4 | 10.6 | 1.9 |

*Writing*, *reading prompts* and *tokens/s* are the model server's own times. *Full contexts*: sessions that ended because the context was nearly full. *Cut off by the budget*: steps whose reasoning was stopped by the reasoning budget.

Tokens per second by context:

| # | problem | 0–16K | 16–24K | 24–32K | 32–40K | 40–48K |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 2 | waterbook | 13.2 | 12.3 | 11.5 | 10.8 | 10.2 |
| 3 | sightings | 13.5 | 12.3 | 11.5 | 10.8 | 10.3 |

## Benchmarks

| # | model · profile | KV | batch | prompt | reading t/s | writing t/s | wired GB | server GB | pressure |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 1 | bonsai PTQ1_0 · fast | f16 | 256 | 4K | 53.8 | 14.32 | 10.7 | 3.6 | normal |
| 1 | bonsai PTQ1_0 · fast | f16 | 256 | 31K | 47.3 | 11.07 | 10.8 | 3.6 | normal |
