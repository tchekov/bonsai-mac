# 16g-jobs, pass `2026-12-24-0943-m1pro-16g-qwen-35b`

- status: complete; started 2026-12-24T09:43:05, finished 2026-12-29T02:41:25
- model: Qwen4 35B-A3B (`qwen-35b`): the lines without -m ran on it
- machine: Apple M1 Pro · 16 GB
- versions: bonsai 0.8.0, pi 1.11.0, problems v2.0
- written by bonsai after every run; interpretation goes in `analysis.md` next to this file

## Results

| # | problem | mode | model · profile | score | after 3 h | missing | time | sessions | ended | report |
| --- | --- | --- | --- | ---: | ---: | --- | ---: | ---: | --- | --- |
| 1 | waterbook | multi | qwen-35b UD-IQ2_XXS · fast | 7/8 | 2 | duties | 12.8 h | 34 | finished | [2026-12-24-0943](../../../runs/2026-12-24-0943-m1pro-16g-waterbook-multi-pi-qwen-35b-fast/report.md) |
| 2 | airtime | multi | qwen-35b UD-IQ2_XXS · fast | 3/8 | 2 | clashes, specials, import, history, drafts | 9.3 h | 30 | finished | [2026-12-25-2015](../../../runs/2026-12-25-2015-m1pro-16g-airtime-multi-pi-qwen-35b-fast/report.md) |
| 3 | uplink | multi | qwen-35b UD-IQ2_XXS · fast | 0/8 |  | 14.680 bytes per reading | 23 min | 1 | failed | [2026-12-27-0939](../../../runs/2026-12-27-0939-m1pro-16g-uplink-multi-pi-qwen-35b-fast/report.md) |
| 4 | calendar-rules | multi | qwen-35b UD-IQ2_XXS · fast | 2/8 | 0 | free, closed, moves, conflicts, undo, ical | 16.0 h | 37 | time limit | [2026-12-28-1035](../../../runs/2026-12-28-1035-m1pro-16g-calendar-rules-multi-pi-qwen-35b-fast/report.md) |

*Score*: milestones, levels or requirements reached, or hidden tests passed. *Missing*: for levels, what was measured. *After 3 h*: how far the run was by then. One run is one sample.

## Speed and memory

| # | problem | writing | reading prompts | tokens/s | tokens written | full contexts | cut off by the budget | wired GB, median | wired GB, peak | available GB, least |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | waterbook | 9.9 h | 2.8 h | 20.2 | 721.0K | 12 | 152 of 787 | 11.4 | 12.1 | 0.9 |
| 2 | airtime | 6.4 h | 2.7 h | 19.9 | 457.2K | 5 | 72 of 568 | 11.4 | 11.6 | 1.0 |
| 3 | uplink | 16 min | 7 min | 19.8 | 19.4K | 0 | 4 of 17 | 11.4 | 11.4 | 1.1 |
| 4 | calendar-rules | 10.6 h | 5.0 h | 20.8 | 700.2K | 19 | 51 of 1219 | 11.5 | 12.6 | 0.6 |

*Writing*, *reading prompts* and *tokens/s* are the model server's own times. *Full contexts*: sessions that ended because the context was nearly full. *Cut off by the budget*: steps whose reasoning was stopped by the reasoning budget.

The speeds leave out what says nothing about the model:

- line 4, calendar-rules: 3.7 h in which the Mac was swapping, which cost about 1.8 h

Tokens per second by context:

| # | problem | 0–16K | 16–24K | 24–32K | 32–40K | 40–48K |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 1 | waterbook | 20.5 | 20.7 | 20.1 | 19.8 | 19.3 |
| 2 | airtime | 20.4 | 20.3 | 19.6 | 19.7 | 19.7 |
| 3 | uplink |  | 20.8 | 19.5 | 18.8 |  |
| 4 | calendar-rules | 21.2 | 21.1 | 21.1 | 20.3 | 20.3 |
