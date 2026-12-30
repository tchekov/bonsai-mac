# parson-array-find · bonsai Q2_0 · long

**15 of 15 hidden tests passed after 2.3 h.** The agent said it was finished.

- run: `2026-12-07-1132-m1pro-16g-parson-array-find-multi-long`, from suite `harness-16g`
- model: Ternary Bonsai 2.5 27B · Q2_0, profile `long` (96K window, q4_0 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `parson-array-find` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.3.0, kilo 7.8.40, Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 414 |
| hidden find tests | pass | find tests: 15 passed, 0 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `█▂▃▃▃▃▂▃▄▂` | 5m12s | 13m29s | 39m53s |
| peak ctx | `█▁▂▃▂▃▂▃▄▂` | 22.2K | 27.5K | 40.4K |
| speed | `▁█▆▄▆▆▆▆▃▆` | 5.5 t/s | 5.8 t/s | 6.0 t/s |
| wired | `▆▃▂▁▇█▅▅█▂` | 11.2 GB | 11.5 GB | 11.7 GB |
| swap | `█▁▁▁▂▁▁▁▆▁` | +0.0 GB | +0.0 GB | +0.2 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired | swap |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 11:32 | T0 | done | 39m53s | 25 (1✗) | 40.4K  41% | 5.5 | 11.6 GB | +0.2 |
| 02 | 12:12 | T1 | done | 5m12s | 8 | 22.2K  22% | 6.0 | 11.3 GB |  |
| 03 | 12:17 | T2 | done | 8m43s | 11 | 24.6K  25% | 5.9 | 11.3 GB |  |
| 04 | 12:26 | T3 | done | 12m13s | 15 | 28.1K  28% | 5.8 | 11.2 GB |  |
| 05 | 12:38 | T4 | done | 12m51s | 9 | 25.7K  26% | 5.9 | 11.6 GB |  |
| 06 | 12:51 | T5 | done | 12m43s | 10 | 26.8K  27% | 5.8 | 11.7 GB |  |
| 07 | 13:04 | T6 | done | 7m54s | 10 | 25.6K  26% | 5.9 | 11.5 GB |  |
| 08 | 13:12 | T7 | done | 10m44s | 10 | 26.2K  26% | 5.9 | 11.5 GB |  |
| 09 | 13:23 | T8 | done | 17m29s | 12 | 30.8K  31% | 5.7 | 11.7 GB | +0.1 |
| 10 | 13:40 | T9 | done | 7m06s | 9 | 24.4K  24% | 5.9 | 11.3 GB |  |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 10; 10/10 tasks done |
| time | 1.8 h writing, 29 min reading prompts, 0 min running tools |
| start-up | 50s per session until the first answer |
| speed | 5.6 tokens/s while writing; by context: 6.6 at 0–16K, 6.1 at 16–24K, 5.6 at 24–32K, 4.9 at 32–40K, 4.7 at 40–48K |
| tokens | 35.4K written, 86.7K read and 2.1M from the cache |
| context | at most 40.4K of 96K; full in 0 sessions |
| thinking | 88% of the text outside tool calls; the reasoning budget cut off 2 of 90 steps, the output limit 0 |
| tool calls | 119, 1 failed |
| memory | wired at most 11.7 GB, available at least 1.1 GB, swap +0.2 GB (at most 0.9 GB), model server 3.0 GB, worst pressure warn |

## Files

- changed by the agent: parson.c, parson.h, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
