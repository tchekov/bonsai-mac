# parson-json-pointer · bonsai Q2_0 · long

**44 of 44 hidden tests passed after 13.9 h.** The agent said it was finished.

- run: `2026-12-02-2019-parson-json-pointer-multi-long`, from suite `local`
- model: Ternary Bonsai 2.5 27B · Q2_0, profile `long` (96K window, q4_0 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `parson-json-pointer` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.2.0, kilo 7.8.32, Apple M1 Pro · 16 GB

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 412 |
| hidden pointer tests | pass | pointer tests: 44 passed, 0 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `▂▁▃▇██▂▂▂▂▃▁` | 6m44s | 1h09m | 3h22m |
| peak ctx | `▂▁▃▆██▂▂▂▃▄▁` | 23.4K | 46.6K | 88.2K |
| speed | `▆█▅▂▂▁▆▆▇▅▅▇` | 4.0 t/s | 5.1 t/s | 6.0 t/s |
| wired | `█▃▄▆▂▂▂▂▂▃▂▁` | 12.0 GB | 12.2 GB | 12.8 GB |
| swap | `█▅▆▁▂▅▁▁▇▄▁▁` | +0.0 GB | +1.6 GB | +4.4 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired | swap |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | Wed 20:20 | T0 | done | 37m38s | 14 | 35.9K  36% | 5.3 | 12.8 GB | +4.4 |
| 02 | Wed 20:57 | T1 | done | 6m53s | 8 | 23.4K  23% | 6.0 | 12.2 GB | +2.7 |
| 03 | Wed 21:04 | T2 | done | 51m11s | 20 | 42.0K  42% | 5.2 | 12.3 GB | +3.4 |
| 04 | Wed 21:55 | T3 | done | 3h03m | 35 (2✗) | 70.0K  71% | 4.4 | 12.6 GB |  |
| 05 | Thu 00:59 | T4 | context full | 3h22m | 61 (11✗) | 88.2K  89% | 4.3 | 12.1 GB | +0.5 |
| 06 | Thu 04:21 | T4 | done | 3h11m | 58 (10✗) | 85.5K  87% | 4.0 | 12.1 GB | +2.7 |
| 07 | Thu 07:33 | T5 | done | 19m08s | 14 | 33.5K  34% | 5.5 | 12.1 GB |  |
| 08 | Thu 07:53 | T6 | done | 19m37s | 12 | 35.0K  35% | 5.5 | 12.1 GB |  |
| 09 | Thu 08:12 | T7 | done | 18m35s | 12 | 31.7K  32% | 5.6 | 12.1 GB | +4.0 |
| 10 | Thu 08:31 | T8 | done | 38m10s | 21 | 41.2K  41% | 5.2 | 12.2 GB | +2.0 |
| 11 | Thu 09:09 | T9 | done | 57m02s | 26 (2✗) | 47.3K  48% | 5.0 | 12.1 GB |  |
| 12 | Thu 10:06 | T10 | done | 6m44s | 8 | 26.0K  26% | 5.8 | 12.0 GB |  |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 12, 3 failed; 11/11 tasks done |
| start-up | 1m06s per session until the first answer |
| speed | 5.1 tokens/s on average |
| tokens | 184.0K written, 305.6K read and 10.2M from the cache |
| context | at most 88.2K of 96K; full in 1 session |
| tool calls | 289, 25 failed |
| memory | wired at most 12.8 GB, available at least 0.6 GB, swap +4.4 GB, worst pressure warn |

## Files

- changed by the agent: parson.c, parson.h, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
