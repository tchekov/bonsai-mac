# debug-16g, pass `2026-12-03-1300-m1pro-16g`

- status: complete; started 2026-12-03T13:00:19, finished 2026-12-05T13:35:28
- model: Ternary Bonsai 2.5 27B (`bonsai`): the lines without -m ran on it
- machine: Apple M1 Pro · 16 GB
- versions: bonsai 0.3.0, kilo 7.8.40, problems v1.0
- written by bonsai after every run; interpretation goes in `analysis.md` next to this file

## Results

| # | problem | mode | model · profile | score | missing | time | sessions | ended | report |
| --- | --- | --- | --- | ---: | --- | ---: | ---: | --- | --- |
| 7 | parson-json-pointer | multi · kilo | bonsai Q2_0 · long | 43/44 |  | 4.3 h | 13 | finished | [2026-12-03-2252](../../../../runs/legacy/2026-12-03-2252-m1pro-16g-parson-json-pointer-multi-long/report.md) |
| 8 | parson-json-pointer | multi · effort medium · kilo | bonsai Q2_0 · long | 44/44 |  | 4.3 h | 9 | finished | [2026-12-04-1122](../../../../runs/legacy/2026-12-04-1122-m1pro-16g-parson-json-pointer-multi-long/report.md) |
| 9 | parson-json-pointer | multi · kilo | bonsai Q2_0 · long | 44/44 |  | 4.4 h | 10 | finished | [2026-12-04-1540](../../../../runs/legacy/2026-12-04-1540-m1pro-16g-parson-json-pointer-multi-long/report.md) |
| 10 | parson-json-pointer | multi · kilo | bonsai Q2_0 · max | 44/44 |  | 5.3 h | 10 | finished | [2026-12-04-0307](../../../../runs/legacy/2026-12-04-0307-m1pro-16g-parson-json-pointer-multi-max/report.md) |
| 11 | parson-json-pointer | multi · kilo | bonsai Q2_0 · fast | 42/44 |  | 4.2 h | 13 | finished | [2026-12-04-2006](../../../../runs/legacy/2026-12-04-2006-m1pro-16g-parson-json-pointer-multi-fast/report.md) |
| 12 | parson-json-pointer | multi · kilo | bonsai Q2_0 · lite | – | make test: make: *** [test] Abort trap: 6; hidden pointer tests: ~/s/bonsai/evals/problems/parson-json-pointer/check/run.sh:… | 6.3 h | 13 | failed | [2026-12-05-0021](../../../../runs/legacy/2026-12-05-0021-m1pro-16g-parson-json-pointer-multi-lite/report.md) |
| 13 | parson-json-pointer | single · kilo | bonsai Q2_0 · max | 44/44 |  | 6.9 h | 1 | finished | [2026-12-05-0639](../../../../runs/legacy/2026-12-05-0639-m1pro-16g-parson-json-pointer-single-max/report.md) |

*Score*: milestones, levels or critical requirements reached, or hidden tests passed. *Missing*: for levels, what was measured. One run is one sample.

## Speed and memory

| # | problem | writing | reading prompts | tokens/s | tokens written | full contexts | compactions | cut off by the budget | wired GB, median | wired GB, peak | available GB, least |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 7 | parson-json-pointer | 3.1 h | 1.1 h | 5.4 | 60.1K | 0 |  | 3 of 133 | 11.2 | 12.0 | 0.7 |
| 8 | parson-json-pointer | 3.5 h | 46 min | 5.1 | 64.3K | 0 |  | 7 of 124 | 11.1 | 11.7 | 0.9 |
| 9 | parson-json-pointer | 3.7 h | 44 min | 5.3 | 70.6K | 0 |  | 6 of 125 | 11.1 | 12.2 | 0.8 |
| 10 | parson-json-pointer | 4.3 h | 58 min | 5.1 | 78.4K | 0 |  | 5 of 144 | 11.9 | 12.7 | 0.6 |
| 11 | parson-json-pointer | 3.0 h | 1.2 h | 7.6 | 81.3K | 3 |  | 22 of 167 | 12.1 | 12.8 | 0.6 |
| 12 | parson-json-pointer | 5.1 h | 1.2 h | 5.2 | 94.8K | 6 |  | 23 of 176 | 10.4 | 10.6 | 1.6 |
| 13 | parson-json-pointer | 5.8 h | 1.1 h | 3.2 | 67.3K | 0 | 1 | 5 of 86 | 12.5 | 13.4 | 0.4 |

*Writing*, *reading prompts* and *tokens/s* are the model server's own times. *Full contexts*: sessions that ended because the context was nearly full. *Cut off by the budget*: steps whose reasoning was stopped by the reasoning budget.

Tokens per second by context:

| # | problem | 0–16K | 16–24K | 24–32K | 32–40K | 40–48K | 48–64K | 64–96K | 96–128K |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 7 | parson-json-pointer |  | 6.2 | 5.5 | 5.0 |  |  |  |  |
| 8 | parson-json-pointer | 6.6 | 6.1 | 5.5 | 5.0 | 4.5 | 4.1 |  |  |
| 9 | parson-json-pointer | 6.6 | 6.1 | 5.5 | 5.0 | 4.6 |  |  |  |
| 10 | parson-json-pointer | 6.6 | 6.1 | 5.4 | 5.0 | 4.6 | 4.3 |  |  |
| 11 | parson-json-pointer | 8.3 | 8.1 | 7.7 | 7.4 | 7.1 |  |  |  |
| 12 | parson-json-pointer |  | 6.1 | 5.5 | 5.0 | 4.6 |  |  |  |
| 13 | parson-json-pointer |  | 6.3 | 5.5 | 4.9 | 4.5 | 4.0 | 3.2 | 2.6 |

## Benchmarks

| # | model · profile | KV | batch | prompt | reading t/s | writing t/s | wired GB | server GB | pressure |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 1 | bonsai Q2_0 · lite | q4_0 | 512 | 4K | 64.3 | 8.36 | 10.6 | 1.5 | warn |
| 1 | bonsai Q2_0 · lite | q4_0 | 512 | 15K | 61.0 | 6.58 | 10.4 | 1.5 | normal |
| 1 | bonsai Q2_0 · lite | q4_0 | 512 | 30K | 55.8 | 5.36 | 10.5 | 1.5 | normal |
| 1 | bonsai Q2_0 · lite | q4_0 | 512 | 43K | 52.3 | 4.53 | 10.3 | 1.6 | normal |
| 2 | bonsai Q2_0 · fast | f16 | 512 | 4K | 64.7 | 8.97 | 12.5 | 3.6 | warn |
| 2 | bonsai Q2_0 · fast | f16 | 512 | 15K | 61.1 | 8.29 | 12.6 | 3.6 | warn |
| 2 | bonsai Q2_0 · fast | f16 | 512 | 30K | 56.1 | 7.61 | 12.9 | 3.7 | warn |
| 2 | bonsai Q2_0 · fast | f16 | 512 | 43K | 52.4 | 7.07 | 12.3 | 3.7 | warn |
| 3 | bonsai Q2_0 · q8-64k | q8_0 | 512 | 4K | 64.5 | 7.22 | 11.6 | 2.7 | normal |
| 3 | bonsai Q2_0 · q8-64k | q8_0 | 512 | 15K | 61.2 | 4.74 | 11.5 | 2.8 | normal |
| 3 | bonsai Q2_0 · q8-64k | q8_0 | 512 | 30K | 56.1 | 3.21 | 11.5 | 2.8 | normal |
| 3 | bonsai Q2_0 · q8-64k | q8_0 | 512 | 43K | 52.3 | 2.5 | 11.4 | 2.8 | normal |
| 3 | bonsai Q2_0 · q8-64k | q8_0 | 512 | 58K | 48.5 | 2.01 | 11.5 | 2.9 | normal |
| 4 | bonsai Q2_0 · long | q4_0 | 512 | 4K | 65.0 | 8.38 | 11.4 | 2.3 | normal |
| 4 | bonsai Q2_0 · long | q4_0 | 512 | 15K | 61.1 | 6.67 | 11.4 | 2.3 | normal |
| 4 | bonsai Q2_0 · long | q4_0 | 512 | 30K | 56.1 | 5.33 | 11.4 | 2.4 | normal |
| 4 | bonsai Q2_0 · long | q4_0 | 512 | 43K | 52.2 | 4.5 | 12.2 | 2.4 | normal |
| 4 | bonsai Q2_0 · long | q4_0 | 512 | 58K | 48.5 | 3.84 | 11.2 | 2.4 | normal |
| 4 | bonsai Q2_0 · long | q4_0 | 512 | 84K | 42.9 | 3.06 | 11.3 | 2.5 | normal |
| 5 | bonsai Q2_0 · max | q4_0 | 512 | 4K | 64.9 | 8.34 | 12.0 | 2.9 | normal |
| 5 | bonsai Q2_0 · max | q4_0 | 512 | 15K | 61.2 | 6.67 | 11.9 | 2.9 | normal |
| 5 | bonsai Q2_0 · max | q4_0 | 512 | 30K | 56.1 | 5.35 | 12.8 | 2.9 | warn |
| 5 | bonsai Q2_0 · max | q4_0 | 512 | 43K | 51.7 | 4.47 | 12.6 | 3.0 | warn |
| 5 | bonsai Q2_0 · max | q4_0 | 512 | 58K | 47.7 | 3.86 | 12.4 | 3.0 | warn |
| 5 | bonsai Q2_0 · max | q4_0 | 512 | 84K | 42.8 | 3.02 | 12.9 | 3.0 | warn |
| 5 | bonsai Q2_0 · max | q4_0 | 512 | 113K | 38.0 | 2.51 | 12.8 | 3.1 | warn |
| 6 | bonsai Q2_0 · max-ub256 | q4_0 | 256 | 4K | 64.6 | 8.36 | 11.9 | 2.9 | normal |
| 6 | bonsai Q2_0 · max-ub256 | q4_0 | 256 | 30K | 55.7 | 5.35 | 11.9 | 2.9 | normal |
| 6 | bonsai Q2_0 · max-ub256 | q4_0 | 256 | 113K | 37.6 | 2.51 | 11.9 | 3.0 | normal |
