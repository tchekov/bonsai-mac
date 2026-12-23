# parson-array-find · bonsai Q2_0 · long

**15 of 15 hidden tests passed after 2.4 h.** The agent said it was finished.

- run: `2026-12-02-1411-parson-array-find-multi-long`, from suite `local`
- model: Ternary Bonsai 2.5 27B · Q2_0, profile `long` (96K window, q4_0 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `parson-array-find` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.2.0, kilo 7.8.32, Apple M1 Pro · 16 GB

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 390 |
| hidden find tests | pass | find tests: 15 passed, 0 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `▆▂▄▄▃▃▃█▂` | 5m23s | 15m58s | 40m57s |
| peak ctx | `▆▁▃▄▂▂▂█▁` | 22.5K | 28.2K | 40.5K |
| speed | `▄█▅▅▇▆▆▁▇` | 5.4 t/s | 5.8 t/s | 6.1 t/s |
| wired | `▂▄▄▆▄▇█▇▁` | 11.8 GB | 12.0 GB | 12.2 GB |
| swap | `▂▁▄▅▁▁▃█▁` | +0.0 GB | +0.9 GB | +3.3 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired | swap |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 14:11 | T0 | done | 28m04s | 20 | 34.2K  34% | 5.7 | 11.9 GB | +0.6 |
| 02 | 14:40 | T1 | done | 6m41s | 8 | 22.5K  22% | 6.1 | 11.9 GB |  |
| 03 | 14:46 | T2 | done | 15m44s | 15 (1✗) | 28.5K  29% | 5.8 | 11.9 GB | +1.2 |
| 04 | 15:02 | T3 | done | 18m13s | 14 (1✗) | 30.2K  30% | 5.7 | 12.0 GB | +2.1 |
| 05 | 15:20 | T4 | done | 8m48s | 9 | 24.3K  24% | 6.0 | 11.9 GB |  |
| 06 | 15:29 | T5 | done | 8m48s | 9 | 24.8K  25% | 5.9 | 12.1 GB |  |
| 07 | 15:38 | T6 | done | 11m01s | 9 | 25.9K  26% | 5.9 | 12.2 GB | +0.9 |
| 08 | 15:49 | T7 | done | 40m57s | 24 | 40.5K  41% | 5.4 | 12.1 GB | +3.3 |
| 09 | 16:30 | T8 | done | 5m23s | 6 | 23.1K  23% | 6.0 | 11.8 GB |  |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 9, 1 failed; 9/9 tasks done |
| start-up | 44s per session until the first answer |
| speed | 5.8 tokens/s on average |
| tokens | 38.8K written, 76.2K read |
| context | at most 40.5K of 96K; full in 0 sessions |
| tool calls | 114, 2 failed |
| memory | wired at most 12.2 GB, available at least 0.7 GB, swap +3.3 GB, worst pressure warn |

## Files

- changed by the agent: parson.c, parson.h, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
