# 16g-jobs, pass `2026-12-24-2231-m1pro-16g-bonsai`

- status: complete; started 2026-12-24T22:31:32, finished 2026-12-29T04:38:00
- model: Ternary Bonsai 2.5 27B (`bonsai`): the lines without -m ran on it
- machine: Apple M1 Pro · 16 GB
- versions: bonsai 0.8.0, pi 1.11.0, problems v2.0
- written by bonsai after every run; interpretation goes in `analysis.md` next to this file

## Results

| # | problem | mode | model · profile | score | after 3 h | missing | time | sessions | ended | report |
| --- | --- | --- | --- | ---: | ---: | --- | ---: | ---: | --- | --- |
| 1 | waterbook | multi | bonsai PTQ1_0 · fast | 3/8 | 1 | usage, monthly, losses, shares, credit | 16.0 h | 22 | time limit | [2026-12-24-2231](../../../runs/2026-12-24-2231-m1pro-16g-waterbook-multi-pi-bonsai-fast/report.md) |
| 2 | airtime | multi | bonsai PTQ1_0 · fast | 1/8 | 1 | slots, pages, clashes, specials, import, history, drafts | 16.0 h | 23 | time limit | [2026-12-26-0537](../../../runs/2026-12-26-0537-m1pro-16g-airtime-multi-pi-bonsai-fast/report.md) |
| 3 | uplink | multi | bonsai PTQ1_0 · fast | 0/8 |  | 13.508 bytes per reading | 16.0 h | 17 | time limit | [2026-12-27-1003](../../../runs/2026-12-27-1003-m1pro-16g-uplink-multi-pi-bonsai-fast/report.md) |
| 4 | calendar-rules | multi | bonsai PTQ1_0 · fast | 0/8 |  | tags, mask, free, closed, moves, conflicts, undo, ical | 1.9 h | 3 | stopped | [2026-12-29-0241](../../../runs/2026-12-29-0241-m1pro-16g-calendar-rules-multi-pi-bonsai-fast/report.md) |

*Score*: milestones, levels or critical requirements reached, or hidden tests passed. *Missing*: for levels, what was measured. *After 3 h*: how far the run was by then. One run is one sample.

## Speed and memory

| # | problem | writing | reading prompts | tokens/s | tokens written | full contexts | cut off by the budget | wired GB, median | wired GB, peak | available GB, least |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | waterbook | 11.0 h | 4.8 h | 11.6 | 459.2K | 9 | 108 of 426 | 10.3 | 10.5 | 1.6 |
| 2 | airtime | 9.8 h | 6.2 h | 11.3 | 395.4K | 12 | 108 of 337 | 10.3 | 10.9 | 1.4 |
| 3 | uplink | 11.4 h | 4.3 h | 11.3 | 461.7K | 13 | 102 of 363 | 10.3 | 10.6 | 1.0 |
| 4 | calendar-rules | 46 min | 1.2 h | 11.1 | 30.7K | 2 | 2 of 54 | 10.4 | 10.6 | 1.4 |

*Writing*, *reading prompts* and *tokens/s* are the model server's own times. *Full contexts*: sessions that ended because the context was nearly full. *Cut off by the budget*: steps whose reasoning was stopped by the reasoning budget.

Tokens per second by context:

| # | problem | 0–16K | 16–24K | 24–32K | 32–40K | 40–48K |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 1 | waterbook | 13.5 | 12.4 | 11.6 | 10.9 | 10.2 |
| 2 | airtime | 13.4 | 12.4 | 11.6 | 10.9 | 10.3 |
| 3 | uplink | 13.4 | 12.4 | 11.6 | 10.9 | 10.3 |
| 4 | calendar-rules | 13.5 | 12.4 | 11.6 | 10.7 | 10.5 |
