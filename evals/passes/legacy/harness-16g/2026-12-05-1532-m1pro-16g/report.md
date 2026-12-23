# harness-16g, pass `2026-12-05-1532-m1pro-16g`

- status: complete; started 2026-12-05T15:32:36, finished 2026-12-07T18:00:33
- model: Ternary Bonsai 2.5 27B (`bonsai`): the lines without -m ran on it
- machine: Apple M1 Pro · 16 GB
- versions: bonsai 0.3.0, kilo 7.8.40, problems v1.0; bonsai 0.3.0, pi 1.8.0, problems v1.0; bonsai 0.4.0, kilo 7.8.40, problems v1.0; bonsai 0.4.0, pi 1.8.0, problems v1.0
- written by bonsai after every run; interpretation goes in `analysis.md` next to this file

## Results

| # | problem | mode | model · profile | score | time | sessions | ended | report |
| --- | --- | --- | --- | ---: | ---: | ---: | --- | --- |
| 6 | parson-json-pointer | multi · kilo | bonsai Q2_0 · long | 42/44 | 8.9 h | 12 | finished | [2026-12-05-2227](../../../../runs/legacy/2026-12-05-2227-m1pro-16g-parson-json-pointer-multi-long/report.md) |
| 7 | parson-json-pointer | multi | bonsai Q2_0 · long | 44/44 | 5.9 h | 11 | finished | [2026-12-06-0718](../../../../runs/legacy/2026-12-06-0718-m1pro-16g-parson-json-pointer-multi-pi-long/report.md) |
| 8 | parson-json-pointer | multi | bonsai Q2_0 · fast48b | 44/44 | 3.9 h | 11 | finished | [2026-12-06-1405](../../../../runs/legacy/2026-12-06-1405-m1pro-16g-parson-json-pointer-multi-pi-fast48b-2/report.md) |
| 9 | parson-json-pointer | multi | bonsai Q2_0 · long | 44/44 | 8.5 h | 16 | finished | [2026-12-06-2012](../../../../runs/legacy/2026-12-06-2012-m1pro-16g-parson-json-pointer-multi-pi-long/report.md) |
| 10 | parson-json-pointer | multi · kilo | bonsai Q2_0 · long | 44/44 | 6.9 h | 9 | finished | [2026-12-07-0440](../../../../runs/legacy/2026-12-07-0440-m1pro-16g-parson-json-pointer-multi-long/report.md) |
| 11 | parson-array-find | multi · kilo | bonsai Q2_0 · long | 15/15 | 2.3 h | 10 | finished | [2026-12-07-1132](../../../../runs/legacy/2026-12-07-1132-m1pro-16g-parson-array-find-multi-long/report.md) |
| 12 | parson-array-find | single · kilo | bonsai Q2_0 · long | 15/15 | 48 min | 1 | finished | [2026-12-07-1447](../../../../runs/legacy/2026-12-07-1447-m1pro-16g-parson-array-find-single-long/report.md) |
| 13 | parson-array-find | multi | bonsai Q2_0 · long | 15/15 | 1.6 h | 8 | finished | [2026-12-07-1535](../../../../runs/legacy/2026-12-07-1535-m1pro-16g-parson-array-find-multi-pi-long/report.md) |
| 14 | parson-array-find | single | bonsai Q2_0 · long | 15/15 | 49 min | 1 | finished | [2026-12-07-1711](../../../../runs/legacy/2026-12-07-1711-m1pro-16g-parson-array-find-single-pi-long/report.md) |

*Score*: milestones, levels or critical requirements reached, or hidden tests passed. One run is one sample.

## Speed and memory

| # | problem | writing | reading prompts | tokens/s | tokens written | full contexts | cut off by the budget | wired GB, median | wired GB, peak | available GB, least |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 6 | parson-json-pointer | 7.4 h | 1.4 h | 4.5 | 121.0K | 0 | 14 of 196 | 11.2 | 11.6 | 0.9 |
| 7 | parson-json-pointer | 5.2 h | 39 min | 6.1 | 114.8K | 0 | 9 of 206 | 11.2 | 11.4 | 1.1 |
| 8 | parson-json-pointer | 3.1 h | 50 min | 8.0 | 88.9K | 1 | 10 of 174 | 12.7 | 13.3 | 0.5 |
| 9 | parson-json-pointer | 7.3 h | 1.2 h | 5.7 | 149.4K | 0 | 15 of 260 | 11.2 | 12.1 | 0.7 |
| 10 | parson-json-pointer | 5.8 h | 1.0 h | 4.6 | 96.5K | 0 | 9 of 153 | 11.2 | 12.0 | 0.9 |
| 11 | parson-array-find | 1.8 h | 29 min | 5.6 | 35.4K | 0 | 2 of 90 | 11.2 | 11.6 | 1.2 |
| 12 | parson-array-find | 34 min | 14 min | 4.6 | 9.2K | 0 | 1 of 20 | 11.8 | 12.2 | 0.7 |
| 13 | parson-array-find | 1.3 h | 18 min | 6.9 | 32.0K | 0 | 2 of 77 | 11.3 | 12.1 | 0.8 |
| 14 | parson-array-find | 42 min | 8 min | 5.6 | 13.9K | 0 | 1 of 22 | 11.5 | 12.4 | 0.7 |

*Writing*, *reading prompts* and *tokens/s* are the model server's own times. *Full contexts*: sessions that ended because the context was nearly full. *Cut off by the budget*: steps whose reasoning was stopped by the reasoning budget.

Tokens per second by context:

| # | problem | 0–16K | 16–24K | 24–32K | 32–40K | 40–48K | 48–64K | 64–96K |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 6 | parson-json-pointer | 6.6 | 6.2 | 5.5 | 5.0 | 4.5 | 4.1 | 3.3 |
| 7 | parson-json-pointer | 7.1 | 6.3 | 5.5 | 5.0 | 4.5 |  |  |
| 8 | parson-json-pointer | 8.5 | 8.1 | 7.7 | 7.4 |  |  |  |
| 9 | parson-json-pointer | 7.0 | 6.3 | 5.6 | 5.0 | 4.6 | 4.2 |  |
| 10 | parson-json-pointer | 6.6 | 6.2 | 5.5 | 5.1 | 4.6 | 4.0 | 3.3 |
| 11 | parson-array-find | 6.6 | 6.1 | 5.6 | 4.9 | 4.7 |  |  |
| 12 | parson-array-find |  | 5.8 | 5.5 | 4.7 | 4.4 | 4.2 |  |
| 13 | parson-array-find | 7.2 | 6.3 |  |  |  |  |  |
| 14 | parson-array-find | 7.5 | 6.0 | 5.6 | 5.1 |  |  |  |

## Benchmarks

| # | model · profile | KV | batch | prompt | reading t/s | writing t/s | wired GB | server GB | pressure |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 1 | bonsai Q2_0 · fast-ub256 | f16 | 256 | 4K | 64.3 | 8.96 | 12.7 | 3.6 | warn |
| 1 | bonsai Q2_0 · fast-ub256 | f16 | 256 | 43K | 51.7 | 7.06 | 12.5 | 3.7 | warn |
| 2 | bonsai Q2_0 · kf16-vq4 | f16/q4_0 | 256 | 4K | 29.5 | 6.06 | 11.9 | 3.2 | warn |
| 2 | bonsai Q2_0 · kf16-vq4 | f16/q4_0 | 256 | 8K | 18.0 | 3.77 | 11.9 | 3.2 | warn |
| 3 | bonsai Q2_0 · kq4-vf16 | q4_0/f16 | 256 | 4K | 44.2 | 7.24 | 11.8 | 3.2 | normal |
| 3 | bonsai Q2_0 · kq4-vf16 | q4_0/f16 | 256 | 8K | 31.2 | 5.2 | 11.8 | 3.2 | normal |
| 4 | bonsai Q2_0 · fast64 | f16 | 256 | 4K | 63.1 | 8.48 | 13.3 | 4.6 | warn |
| 4 | bonsai Q2_0 · fast64 | f16 | 256 | 30K | 55.2 | 7.09 | 13.2 | 4.6 | warn |
| 4 | bonsai Q2_0 · fast64 | f16 | 256 | 58K | 47.7 | 6.19 | 13.2 | 4.7 | warn |
| 5 | bonsai Q2_0 · max | q4_0 | 256 | 4K | 64.2 | 8.34 | 12.3 | 2.9 | normal |
| 5 | bonsai Q2_0 · max | q4_0 | 256 | 30K | 55.3 | 5.33 | 12.2 | 2.9 | normal |
| 5 | bonsai Q2_0 · max | q4_0 | 256 | 113K | 37.4 | 2.52 | 12.7 | 3.0 | normal |
