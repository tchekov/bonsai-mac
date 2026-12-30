# parson-array-find · bonsai Q2_0 · lite

**15 of 15 hidden tests passed after 46 min.** The agent said it was finished.

- run: `2026-12-08-1513-m1pro-16g-parson-array-find-multi-pi-lite`
- model: Ternary Bonsai 2.5 27B · Q2_0, profile `lite` (48K window, q4_0 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `parson-array-find` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.5.0, pi 1.8.0, Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 379 |
| hidden find tests | pass | find tests: 15 passed, 0 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `▅▃█` | 7m49s | 15m11s | 23m00s |
| peak ctx | `▄▁█` | 11.1K | 15.3K | 20.3K |
| speed | `▇█▁` | 6.9 t/s | 7.2 t/s | 7.4 t/s |
| wired | `█▁█` | 10.8 GB | 11.2 GB | 11.4 GB |
| swap | `▆▁█` | +0.0 GB | +0.2 GB | +0.3 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired | swap |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 15:13 | T0 | done | 14m45s | 11 | 14.5K  29% | 7.4 | 11.4 GB | +0.2 |
| 02 | 15:28 | T1 | done | 7m49s | 13 | 11.1K  22% | 7.4 | 10.8 GB |  |
| 03 | 15:35 | T2 | done | 23m00s | 26 | 20.3K  41% | 6.9 | 11.3 GB | +0.3 |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 3; 3/3 tasks done |
| time | 38 min writing, 7 min reading prompts, 0 min running tools |
| start-up | 40s per session until the first answer |
| speed | 6.9 tokens/s while writing; by context: 7.1 at 0–16K, 6.3 at 16–24K |
| tokens | 15.7K written, 25.3K read and 362.9K from the cache |
| context | at most 20.3K of 48K; full in 0 sessions |
| thinking | 90% of the text outside tool calls; the reasoning budget cut off 1 of 35 steps, the output limit 0 |
| tool calls | 50, 0 failed |
| memory | wired at most 11.4 GB, available at least 1.0 GB, swap +0.3 GB (at most 0.7 GB), model server 1.9 GB, worst pressure warn |

## Files

- changed by the agent: parson.c, parson.h, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
