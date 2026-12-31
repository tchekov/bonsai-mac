# 16g-medium, pass `2026-12-31-0507-m1pro-16g-qwen-35b`

- status: stopped; started 2026-12-31T05:07:10, finished 2026-12-31T08:08:47
- model: Qwen4 35B-A3B (`qwen-35b`): the lines without -m ran on it
- machine: Apple M1 Pro · 16 GB
- versions: bonsai 0.9.0, pi 1.11.0, problems v2.1
- written by bonsai after every run; interpretation goes in `analysis.md` next to this file

## Results

| # | problem | mode | model · profile | score | missing | time | sessions | ended | report |
| --- | --- | --- | --- | ---: | --- | ---: | ---: | --- | --- |
| 1 | airtime | multi | qwen-35b UD-IQ2_XXS · fast | 0/6 · 23% | pages, clashes, specials, import, history, drafts | 3.0 h | 8 | time limit | [2026-12-31-0507](../../../runs/2026-12-31-0507-m1pro-16g-airtime-multi-pi-qwen-35b-fast/report.md) |

*Score*: milestones, levels or requirements reached, or hidden tests passed. The percentage: how many hidden tests passed, or how much of the way to the last level is done. *Missing*: for levels, what was measured. One run is one sample.

## Speed and memory

| # | problem | writing | reading prompts | tokens/s | tokens written | full contexts | cut off by the budget | wired GB, median | wired GB, peak | available GB, least |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | airtime | 2.0 h | 60 min | 19.2 | 137.3K | 2 | 28 of 152 | 11.6 | 11.8 | 0.9 |

*Writing*, *reading prompts* and *tokens/s* are the model server's own times. *Full contexts*: sessions that ended because the context was nearly full. *Cut off by the budget*: steps whose reasoning was stopped by the reasoning budget.

Tokens per second by context:

| # | problem | 0–16K | 16–24K | 24–32K | 32–40K | 40–48K |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 1 | airtime | 19.3 | 19.2 | 19.0 | 19.4 | 18.7 |

## Not run

- line 2 (uplink, multi, qwen-35b · fast): not run
- line 3 (ledger-import, single · no compaction, qwen-35b · fast): not run
