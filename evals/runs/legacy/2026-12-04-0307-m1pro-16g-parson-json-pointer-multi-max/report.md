# parson-json-pointer · bonsai Q2_0 · max

**44 of 44 hidden tests passed after 5.3 h.** The agent said it was finished.

- run: `2026-12-04-0307-m1pro-16g-parson-json-pointer-multi-max`, from suite `debug-16g`
- model: Ternary Bonsai 2.5 27B · Q2_0, profile `max` (128K window, q4_0 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `parson-json-pointer` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.3.0, kilo 7.8.40, Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 419 |
| hidden pointer tests | pass | pointer tests: 44 passed, 0 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `▄▂▃▃█▅▃▅▃▂` | 5m52s | 31m30s | 1h15m |
| peak ctx | `▅▁▃▃█▇▄█▄▂` | 23.2K | 37.0K | 50.8K |
| speed | `▆█▅▆▁▂▅▁▅▇` | 4.8 t/s | 5.4 t/s | 5.9 t/s |
| wired | `▁▁▁▁▂▂▁▄█▃` | 11.9 GB | 12.1 GB | 12.7 GB |
| swap | `▇▁▃▁█▁▁▃▆▁` | +0.0 GB | +0.1 GB | +0.2 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired | swap |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 03:08 | T0 | done | 36m04s | 18 | 38.7K  29% | 5.6 | 12.0 GB | +0.2 |
| 02 | 03:44 | T1 | done | 5m52s | 7 | 23.2K  17% | 5.9 | 12.0 GB |  |
| 03 | 03:50 | T2 | done | 24m28s | 16 | 32.8K  24% | 5.5 | 12.0 GB |  |
| 04 | 04:14 | T3 | done | 20m47s | 19 (1✗) | 31.9K  24% | 5.5 | 11.9 GB |  |
| 05 | 04:35 | T4 | done | 1h15m | 29 (7✗) | 50.8K  38% | 4.8 | 12.1 GB | +0.2 |
| 06 | 05:51 | T5 | done | 48m07s | 29 | 46.3K  35% | 5.0 | 12.1 GB |  |
| 07 | 06:39 | T6 | done | 24m07s | 16 | 34.9K  26% | 5.4 | 12.0 GB |  |
| 08 | 07:03 | T7 | done | 44m24s | 25 | 50.3K  38% | 4.8 | 12.3 GB |  |
| 09 | 07:48 | T8 | done | 26m18s | 13 | 34.9K  26% | 5.4 | 12.7 GB | +0.2 |
| 10 | 08:14 | T9 | done | 8m56s | 11 | 26.9K  20% | 5.7 | 12.2 GB |  |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 10, 1 failed; 10/10 tasks done |
| start-up | 1m39s per session until the first answer |
| speed | 5.4 tokens/s on average |
| tokens | 78.4K written, 171.1K read and 4.4M from the cache |
| context | at most 50.8K of 128K; full in 0 sessions |
| tool calls | 183, 8 failed |
| memory | wired at most 12.7 GB, available at least 0.6 GB, swap +0.2 GB (at most 1.2 GB), model server 3.6 GB, worst pressure warn |

## Files

- changed by the agent: parson.c, parson.h, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
