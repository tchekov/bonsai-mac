# parson-json-pointer · bonsai Q2_0 · fast

**42 of 44 hidden tests passed after 4.2 h.** The agent said it was finished.

- run: `2026-12-04-2006-m1pro-16g-parson-json-pointer-multi-fast`, from suite `debug-16g`
- model: Ternary Bonsai 2.5 27B · Q2_0, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `parson-json-pointer` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.3.0, kilo 7.8.40, Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 435 |
| hidden pointer tests | **fail** (exit 1) | pointer tests: 42 passed, 2 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `▆▂▅█▂▆▃▇▄▄▅▇▂` | 5m39s | 19m28s | 36m54s |
| peak ctx | `▆▁▄█▂█▄█▄▄▆▅▂` | 24.0K | 34.4K | 44.2K |
| speed | `▆█▄▁▆▂▅▁▅▄▂▃▆` | 7.4 t/s | 7.6 t/s | 7.9 t/s |
| wired | `▁▂▂▂▁▂▂▆▆██▆▆` | 12.1 GB | 12.4 GB | 12.8 GB |
| swap | `█▁▂▂▁▁▁█▃▄█▁▃` | +0.0 GB | +0.1 GB | +0.3 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired | swap |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | Fri 20:06 | T0 | done | 26m58s | 21 | 37.0K  75% | 7.8 | 12.2 GB | +0.3 |
| 02 | Fri 20:33 | T1 | done | 5m39s | 8 | 24.0K  48% | 7.9 | 12.2 GB |  |
| 03 | Fri 20:39 | T2 | done | 21m21s | 19 | 34.0K  69% | 7.6 | 12.2 GB |  |
| 04 | Fri 21:00 | T3 | context full | 36m54s | 26 (5✗) | 44.1K  89% | 7.4 | 12.2 GB |  |
| 05 | Fri 21:37 | T3 | done | 6m47s | 10 | 26.5K  53% | 7.8 | 12.1 GB |  |
| 06 | Fri 21:44 | T4 | context full | 28m32s | 19 (1✗) | 43.0K  87% | 7.5 | 12.2 GB |  |
| 07 | Fri 22:13 | T4 | done | 12m09s | 11 | 31.3K  63% | 7.7 | 12.2 GB |  |
| 08 | Fri 22:25 | T5 | context full | 31m14s | 25 (2✗) | 44.2K  89% | 7.4 | 12.7 GB | +0.3 |
| 09 | Fri 22:56 | T5 | done | 13m18s | 14 | 31.2K  63% | 7.7 | 12.7 GB |  |
| 10 | Fri 23:10 | T6 | done | 14m17s | 17 | 33.1K  67% | 7.6 | 12.8 GB | +0.1 |
| 11 | Fri 23:24 | T7 | done | 20m41s | 15 | 37.6K  76% | 7.5 | 12.8 GB | +0.3 |
| 12 | Fri 23:45 | T8 | done | 29m02s | 19 | 35.0K  71% | 7.6 | 12.6 GB |  |
| 13 | Sat 00:14 | T9 | done | 6m10s | 8 | 26.0K  52% | 7.8 | 12.6 GB |  |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 13, 4 failed; 10/10 tasks done |
| start-up | 1m00s per session until the first answer |
| speed | 7.6 tokens/s on average |
| tokens | 81.3K written, 221.0K read and 4.6M from the cache |
| context | at most 44.2K of 48K; full in 3 sessions |
| tool calls | 212, 8 failed |
| memory | wired at most 12.8 GB, available at least 0.6 GB, swap +0.3 GB (at most 1.4 GB), model server 4.3 GB, worst pressure warn |

## Files

- changed by the agent: parson.c, parson.h, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
