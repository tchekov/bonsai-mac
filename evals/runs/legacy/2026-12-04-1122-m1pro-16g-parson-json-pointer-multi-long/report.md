# parson-json-pointer · bonsai Q2_0 · long

**44 of 44 hidden tests passed after 4.3 h.** The agent said it was finished.

- run: `2026-12-04-1122-m1pro-16g-parson-json-pointer-multi-long`, from suite `debug-16g`
- model: Ternary Bonsai 2.5 27B · Q2_0, profile `long` (96K window, q4_0 KV cache, effort medium)
- mode: task loop (`multi`)
- problem: `parson-json-pointer` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.3.0, kilo 7.8.40, Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 402 |
| hidden pointer tests | pass | pointer tests: 44 passed, 0 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `▃▁▃▃▃█▂▄▁` | 5m20s | 28m30s | 1h30m |
| peak ctx | `▃▁▂▃▃█▂▆▁` | 22.7K | 33.4K | 54.9K |
| speed | `▇█▆▅▅▁▇▃█` | 4.7 t/s | 5.6 t/s | 6.0 t/s |
| wired | `▅▂▂█▆▅▁▃▁` | 11.1 GB | 11.4 GB | 12.0 GB |
| swap | `█▁▁▅▁▄▁▁▁` | +0.0 GB | +0.1 GB | +0.3 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired | swap |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 11:22 | T0 | done | 26m40s | 16 | 30.1K  30% | 5.9 | 11.6 GB | +0.3 |
| 02 | 11:49 | T1 | done | 5m20s | 8 | 22.7K  23% | 6.0 | 11.2 GB |  |
| 03 | 11:55 | T2 | done | 20m42s | 9 | 29.2K  29% | 5.7 | 11.2 GB |  |
| 04 | 12:15 | T3 | done | 23m50s | 17 | 32.9K  33% | 5.5 | 12.0 GB | +0.2 |
| 05 | 12:39 | T4 | done | 22m44s | 18 | 33.1K  33% | 5.5 | 11.7 GB |  |
| 06 | 13:02 | T5 | done | 1h30m | 32 (1✗) | 54.9K  55% | 4.7 | 11.6 GB | +0.1 |
| 07 | 14:32 | T6 | done | 17m28s | 12 | 28.3K  28% | 5.8 | 11.1 GB |  |
| 08 | 14:50 | T7 | done | 43m32s | 32 (1✗) | 45.1K  45% | 5.0 | 11.3 GB |  |
| 09 | 15:33 | T8 | done | 5m52s | 9 | 24.4K  24% | 5.9 | 11.1 GB |  |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 9; 9/9 tasks done |
| start-up | 1m44s per session until the first answer |
| speed | 5.6 tokens/s on average |
| tokens | 64.3K written, 138.3K read and 3.7M from the cache |
| context | at most 54.9K of 96K; full in 0 sessions |
| tool calls | 153, 2 failed |
| memory | wired at most 12.0 GB, available at least 0.8 GB, swap +0.3 GB (at most 0.5 GB), model server 3.0 GB, worst pressure warn |

## Files

- changed by the agent: parson.c, parson.h, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
