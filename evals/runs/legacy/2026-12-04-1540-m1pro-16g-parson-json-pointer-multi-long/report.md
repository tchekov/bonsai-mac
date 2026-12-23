# parson-json-pointer · bonsai Q2_0 · long

**44 of 44 hidden tests passed after 4.4 h.** The agent said it was finished.

- run: `2026-12-04-1540-m1pro-16g-parson-json-pointer-multi-long`, from suite `debug-16g`
- model: Ternary Bonsai 2.5 27B · Q2_0, profile `long` (96K window, q4_0 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `parson-json-pointer` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.3.0, kilo 7.8.40, Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 412 |
| hidden pointer tests | pass | pointer tests: 44 passed, 0 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `▅▂▅▅█▅▄▄▅▂` | 6m22s | 26m31s | 55m16s |
| peak ctx | `▄▁▅▄█▅▅▅▆▁` | 24.2K | 33.7K | 43.3K |
| speed | `▆█▄▅▁▄▃▄▂█` | 5.1 t/s | 5.5 t/s | 6.0 t/s |
| wired | `▁▂▂▂█▄█▂▂▁` | 11.1 GB | 11.4 GB | 12.2 GB |
| swap | `▁▁▁▁█▁▇▁▁▁` | +0.0 GB | +0.0 GB | +0.2 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired | swap |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 15:40 | T0 | done | 33m18s | 16 | 32.9K  33% | 5.7 | 11.1 GB |  |
| 02 | 16:13 | T1 | done | 9m26s | 9 | 24.2K  24% | 6.0 | 11.2 GB |  |
| 03 | 16:23 | T2 | done | 29m58s | 14 | 35.6K  36% | 5.4 | 11.2 GB |  |
| 04 | 16:53 | T3 | done | 28m55s | 17 (2✗) | 32.6K  33% | 5.5 | 11.2 GB |  |
| 05 | 17:22 | T4 | done | 55m16s | 27 (2✗) | 43.3K  44% | 5.1 | 12.2 GB | +0.2 |
| 06 | 18:17 | T5 | done | 30m53s | 14 | 34.4K  34% | 5.5 | 11.5 GB |  |
| 07 | 18:48 | T6 | done | 20m22s | 16 | 36.4K  36% | 5.3 | 12.1 GB | +0.1 |
| 08 | 19:08 | T7 | done | 21m11s | 21 | 34.0K  34% | 5.5 | 11.2 GB |  |
| 09 | 19:30 | T8 | done | 29m33s | 19 | 39.0K  39% | 5.2 | 11.2 GB |  |
| 10 | 19:59 | T9 | done | 6m22s | 7 | 24.7K  25% | 6.0 | 11.1 GB |  |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 10, 1 failed; 10/10 tasks done |
| start-up | 1m17s per session until the first answer |
| speed | 5.5 tokens/s on average |
| tokens | 70.6K written, 131.5K read and 3.5M from the cache |
| context | at most 43.3K of 96K; full in 0 sessions |
| tool calls | 160, 4 failed |
| memory | wired at most 12.2 GB, available at least 0.8 GB, swap +0.2 GB (at most 0.6 GB), model server 3.0 GB, worst pressure warn |

## Files

- changed by the agent: parson.c, parson.h, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
