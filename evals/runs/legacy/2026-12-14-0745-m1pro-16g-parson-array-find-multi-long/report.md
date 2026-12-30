# parson-array-find · bonsai Q2_0 · long

**15 of 15 hidden tests passed after 1.0 h.** The agent said it was finished.

- run: `2026-12-14-0745-m1pro-16g-parson-array-find-multi-long`
- model: Ternary Bonsai 2.5 27B · Q2_0, profile `long` (96K window, q4_0 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `parson-array-find` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.6.0, kilo 7.8.40, Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 384 |
| hidden find tests | pass | find tests: 15 passed, 0 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `█▆▅▂` | 3m41s | 15m05s | 25m30s |
| peak ctx | `█▆▅▁` | 11.1K | 20.1K | 26.8K |
| speed | `▁▁▃█` | 6.5 t/s | 6.8 t/s | 7.2 t/s |
| wired | `██▆▁` | 11.9 GB | 12.4 GB | 12.7 GB |
| swap | `█▃▅▁` | +0.0 GB | +0.5 GB | +1.0 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired | swap |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 08:46 | T0 | done | 25m30s | 18 | 26.8K  27% | 6.6 | 12.7 GB | +1.0 |
| 02 | 09:11 | T1 | done | 16m57s | 22 (1✗) | 23.0K  23% | 6.5 | 12.7 GB | +0.4 |
| 03 | 09:28 | T2 | done | 14m14s | 12 | 19.5K  19% | 6.8 | 12.4 GB | +0.6 |
| 04 | 09:42 | T3 | done | 3m41s | 7 | 11.1K  11% | 7.2 | 11.9 GB |  |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 4; 4/4 tasks done |
| time | 46 min writing, 56 min reading prompts, 0 min running tools |
| start-up | 1m03s per session until the first answer |
| speed | 6.4 tokens/s while writing; by context: 7.3 at 0–16K, 6.2 at 16–24K, 5.7 at 24–32K |
| tokens | 17.7K written, 45.4K read and 552.1K from the cache |
| context | at most 26.8K of 96K; full in 0 sessions |
| thinking | 89% of the text outside tool calls; the reasoning budget cut off 1 of 40 steps, the output limit 0 |
| tool calls | 59, 1 failed |
| memory | wired at most 12.7 GB, available at least 0.6 GB, swap +1.0 GB (at most 4.0 GB), model server 2.8 GB, worst pressure warn |

## Files

- changed by the agent: parson.c, parson.h, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
