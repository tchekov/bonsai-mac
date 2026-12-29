# 16g-jobs, pass `2026-12-25-1432-m1pro-16g-glimmer`

- status: complete; started 2026-12-25T14:32:38, finished 2026-12-29T20:43:04
- model: Muse Glimmer 1.5 30B (`glimmer`): the lines without -m ran on it
- machine: Apple M1 Pro · 16 GB
- versions: bonsai 0.8.0, pi 1.11.0, problems v2.0
- written by bonsai after every run; interpretation goes in `analysis.md` next to this file

## Results

| # | problem | mode | model · profile | score | after 3 h | missing | time | sessions | ended | report |
| --- | --- | --- | --- | ---: | ---: | --- | ---: | ---: | --- | --- |
| 1 | waterbook | multi | glimmer UD-IQ2_XXS · fast | 7/8 | 6 | duties | 5.7 h | 13 | finished | [2026-12-25-1432](../../../runs/2026-12-25-1432-m1pro-16g-waterbook-multi-pi-glimmer-fast/report.md) |
| 2 | airtime | multi | glimmer UD-IQ2_XXS · fast | 8/8 | 2 |  | 12.0 h | 26 | finished | [2026-12-26-2139](../../../runs/2026-12-26-2139-m1pro-16g-airtime-multi-pi-glimmer-fast/report.md) |
| 3 | uplink | multi | glimmer UD-IQ2_XXS · fast | 5/8 | 2 | 2.270 bytes per reading | 8.3 h | 21 | finished | [2026-12-28-0210](../../../runs/2026-12-28-0210-m1pro-16g-uplink-multi-pi-glimmer-fast/report.md) |
| 4 | calendar-rules | multi | glimmer UD-IQ2_XXS · fast | 3/8 | 1 | closed, moves, conflicts, undo, ical | 16.0 h | 49 | time limit | [2026-12-29-0438](../../../runs/2026-12-29-0438-m1pro-16g-calendar-rules-multi-pi-glimmer-fast/report.md) |

*Score*: milestones, levels or critical requirements reached, or hidden tests passed. *Missing*: for levels, what was measured. *After 3 h*: how far the run was by then. One run is one sample.

## Speed and memory

| # | problem | writing | reading prompts | tokens/s | tokens written | full contexts | cut off by the budget | wired GB, median | wired GB, peak | available GB, least |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | waterbook | 4.6 h | 1.1 h | 6.4 | 105.7K | 0 | 0 of 145 | 11.9 | 12.2 | 0.9 |
| 2 | airtime | 8.7 h | 2.8 h | 6.4 | 200.3K | 2 | 0 of 329 | 11.9 | 12.2 | 0.9 |
| 3 | uplink | 6.5 h | 1.8 h | 6.4 | 150.9K | 0 | 0 of 252 | 12.1 | 12.4 | 0.9 |
| 4 | calendar-rules | 8.8 h | 7.1 h | 6.3 | 200.7K | 30 | 0 of 693 | 12.0 | 12.3 | 0.8 |

*Writing*, *reading prompts* and *tokens/s* are the model server's own times. *Full contexts*: sessions that ended because the context was nearly full. *Cut off by the budget*: steps whose reasoning was stopped by the reasoning budget.

Tokens per second by context:

| # | problem | 0–16K | 16–24K | 24–32K | 32–40K | 40–48K |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 1 | waterbook | 6.6 | 6.4 | 6.3 | 6.3 |  |
| 2 | airtime | 6.6 | 6.4 | 6.3 | 6.2 | 6.1 |
| 3 | uplink | 6.5 | 6.4 | 6.3 | 6.2 |  |
| 4 | calendar-rules | 6.6 | 6.4 | 6.3 | 6.2 | 6.1 |
