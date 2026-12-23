# parson-json-pointer · bonsai Q2_0 · long

**43 of 44 hidden tests passed after 4.3 h.** The agent said it was finished.

- run: `2026-12-03-2252-m1pro-16g-parson-json-pointer-multi-long`, from suite `debug-16g`
- model: Ternary Bonsai 2.5 27B · Q2_0, profile `long` (96K window, q4_0 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `parson-json-pointer` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.3.0, kilo 7.8.40, Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 410 |
| hidden pointer tests | **fail** (exit 1) | pointer tests: 43 passed, 1 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `█▂▃▅▆▆▄▃▃▃▄▇▂` | 5m37s | 19m34s | 39m25s |
| peak ctx | `▆▁▃▄▇▇▆▄▄▄▆█▂` | 24.3K | 32.5K | 39.7K |
| speed | `▅█▆▅▂▂▃▅▅▄▄▁▇` | 5.2 t/s | 5.5 t/s | 5.9 t/s |
| wired | `▆▄█▄▇▂▂▁▂▁▁▂▂` | 11.2 GB | 11.4 GB | 12.0 GB |
| swap | `▄▁█▁▁▁▁▁▁▁▁▁▁` | +0.0 GB | +0.1 GB | +0.5 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired | swap |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | Thu 22:52 | T0 | done | 39m25s | 13 | 36.0K  36% | 5.6 | 11.8 GB | +0.2 |
| 02 | Thu 23:32 | T1 | done | 6m50s | 9 | 24.3K  24% | 5.9 | 11.6 GB |  |
| 03 | Thu 23:38 | T2 | done | 12m22s | 10 | 27.9K  28% | 5.7 | 12.0 GB | +0.5 |
| 04 | Thu 23:51 | T3 | done | 23m04s | 13 | 29.9K  30% | 5.6 | 11.5 GB |  |
| 05 | Fri 00:14 | T4 | done | 26m59s | 21 (1✗) | 36.8K  37% | 5.3 | 11.8 GB |  |
| 06 | Fri 00:41 | T5 | done | 28m15s | 17 | 38.3K  38% | 5.3 | 11.3 GB |  |
| 07 | Fri 01:09 | T6 | done | 17m51s | 17 | 35.3K  35% | 5.4 | 11.2 GB |  |
| 08 | Fri 01:27 | T7 | done | 12m51s | 10 | 31.5K  32% | 5.5 | 11.2 GB |  |
| 09 | Fri 01:40 | T8 | done | 12m22s | 12 | 30.5K  30% | 5.6 | 11.3 GB |  |
| 10 | Fri 01:52 | T9 | done | 12m54s | 13 | 31.7K  32% | 5.5 | 11.2 GB |  |
| 11 | Fri 02:05 | T10 | done | 19m19s | 14 | 35.1K  35% | 5.5 | 11.2 GB |  |
| 12 | Fri 02:25 | T11 | done | 36m34s | 18 | 39.7K  40% | 5.2 | 11.3 GB |  |
| 13 | Fri 03:01 | T12 | done | 5m37s | 6 | 25.7K  26% | 5.8 | 11.2 GB |  |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 13; 13/13 tasks done |
| start-up | 1m06s per session until the first answer |
| speed | 5.5 tokens/s on average |
| tokens | 60.1K written, 204.3K read and 3.5M from the cache |
| context | at most 39.7K of 96K; full in 0 sessions |
| tool calls | 173, 1 failed |
| memory | wired at most 12.0 GB, available at least 0.7 GB, swap +0.5 GB (at most 1.3 GB), model server 2.9 GB, worst pressure warn |

## Files

- changed by the agent: parson.c, parson.h, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
