# next-16g, pass `2026-12-07-2145-m1pro-16g`

- status: complete; started 2026-12-07T21:45:29, finished 2026-12-08T12:43:53
- model: Ternary Bonsai 2.5 27B (`bonsai`): the lines without -m ran on it
- machine: Apple M1 Pro · 16 GB
- versions: bonsai 0.5.0, pi 1.8.0, problems v1.0
- written by bonsai after every run; interpretation goes in `analysis.md` next to this file

## Results

| # | problem | mode | model · profile | score | time | sessions | ended | report |
| --- | --- | --- | --- | ---: | ---: | ---: | --- | --- |
| 1 | parson-json-pointer | multi | bonsai Q2_0 · lite | 43/44 | 3.3 h | 7 | finished | [2026-12-07-2145](../../../../runs/legacy/2026-12-07-2145-m1pro-16g-parson-json-pointer-multi-pi-lite/report.md) |
| 2 | parson-json-pointer | multi | bonsai Q2_0 · fast-b1k | 43/44 | 4.0 h | 7 | finished | [2026-12-08-0103](../../../../runs/legacy/2026-12-08-0103-m1pro-16g-parson-json-pointer-multi-pi-fast-b1k/report.md) |
| 3 | parson-json-pointer | multi · effort low | bonsai Q2_0 · fast | 43/44 | 4.7 h | 9 | stopped | [2026-12-08-0504](../../../../runs/legacy/2026-12-08-0504-m1pro-16g-parson-json-pointer-multi-pi-fast/report.md) |
| 4 | parson-json-pointer | multi | bonsai Q2_0 · fast64 | 40/44 | 2.9 h | 7 | finished | [2026-12-08-0950](../../../../runs/legacy/2026-12-08-0950-m1pro-16g-parson-json-pointer-multi-pi-fast64/report.md) |

*Score*: milestones, levels or critical requirements reached, or hidden tests passed. One run is one sample.

## Speed and memory

| # | problem | writing | reading prompts | tokens/s | tokens written | full contexts | cut off by the budget | wired GB, median | wired GB, peak | available GB, least |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | parson-json-pointer | 2.8 h | 26 min | 6.2 | 63.4K | 0 | 19 of 121 | 10.3 | 11.0 | 0.9 |
| 2 | parson-json-pointer | 3.4 h | 33 min | 7.9 | 98.5K | 2 | 22 of 188 | 12.3 | 12.5 | 0.6 |
| 3 | parson-json-pointer | 3.9 h | 44 min | 7.9 | 111.6K | 3 | 12 of 160 | 12.3 | 13.0 | 0.6 |
| 4 | parson-json-pointer | 2.4 h | 26 min | 6.6 | 57.9K | 0 | 6 of 99 | 13.0 | 13.5 | 0.5 |

*Writing*, *reading prompts* and *tokens/s* are the model server's own times. *Full contexts*: sessions that ended because the context was nearly full. *Cut off by the budget*: steps whose reasoning was stopped by the reasoning budget.

Tokens per second by context:

| # | problem | 0–16K | 16–24K | 24–32K | 32–40K | 40–48K |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 1 | parson-json-pointer | 7.1 | 6.2 | 5.5 | 5.1 |  |
| 2 | parson-json-pointer | 8.5 | 8.1 | 7.7 | 7.4 | 7.1 |
| 3 | parson-json-pointer | 8.5 | 8.1 | 7.7 | 7.4 | 7.1 |
| 4 | parson-json-pointer | 6.7 | 6.6 | 6.4 |  |  |
