# parson-json-pointer · bonsai Q2_0 · long

**44 of 44 hidden tests passed after 5.9 h.** The agent said it was finished.

- run: `2026-12-06-0718-m1pro-16g-parson-json-pointer-multi-pi-long`, from suite `harness-16g`
- model: Ternary Bonsai 2.5 27B · Q2_0, profile `long` (96K window, q4_0 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `parson-json-pointer` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.3.0, pi 1.8.0, Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 457 |
| hidden pointer tests | pass | pointer tests: 44 passed, 0 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `▄▂▃▅█▃▃▂▂▃▂` | 8m24s | 31m58s | 1h32m |
| peak ctx | `▅▁▃▆█▃▃▂▂▄▁` | 12.7K | 24.0K | 45.2K |
| wired | `▆▂▇▄▂█▁▄▆▄▅` | 11.2 GB | 11.3 GB | 11.4 GB |

| # | started | task | result | time | tools | peak ctx | wired |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 07:19 | T0 | done | 41m43s | 17 (2✗) | 30.4K  30% | 11.3 GB |
| 02 | 08:00 | T1 | done | 12m11s | 16 (2✗) | 14.5K  14% | 11.3 GB |
| 03 | 08:12 | T2 | done | 28m10s | 21 (2✗) | 22.1K  22% | 11.3 GB |
| 04 | 08:41 | T3 | done | 54m52s | 36 (11✗) | 33.7K  34% | 11.3 GB |
| 05 | 09:35 | T4 | done | 1h32m | 45 (9✗) | 45.2K  46% | 11.2 GB |
| 06 | 11:08 | T5 | done | 22m29s | 22 (2✗) | 22.2K  22% | 11.4 GB |
| 07 | 11:30 | T6 | done | 29m49s | 24 (3✗) | 23.8K  24% | 11.2 GB |
| 08 | 12:00 | T7 | done | 15m12s | 13 (1✗) | 16.7K  16% | 11.3 GB |
| 09 | 12:15 | T8 | done | 18m51s | 15 (2✗) | 18.5K  18% | 11.3 GB |
| 10 | 12:34 | T9 | done | 27m53s | 18 (1✗) | 24.5K  24% | 11.3 GB |
| 11 | 13:02 | T10 | done | 8m24s | 13 (1✗) | 12.7K  12% | 11.3 GB |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 11; 11/11 tasks done |
| time | 5.2 h writing, 39 min reading prompts |
| start-up | 39s per session until the first answer |
| speed | 6.1 tokens/s while writing; by context: 7.1 at 0–16K, 6.3 at 16–24K, 5.5 at 24–32K, 5.0 at 32–40K, 4.5 at 40–48K |
| tokens | 114.8K written, 129.6K read and 3.6M from the cache |
| context | at most 45.2K of 96K; full in 0 sessions |
| tool calls | 240, 36 failed |
| memory | wired at most 11.4 GB, available at least 1.1 GB, swap +0.0 GB (at most 0.4 GB), model server 3.1 GB, worst pressure warn |

## Files

- changed by the agent: parson.c, parson.h, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
