# parson-json-pointer · bonsai Q2_0 · fast

**44 of 44 hidden tests passed after 2.1 h.** It was interrupted.

- run: `2026-12-04-0824-m1pro-16g-parson-json-pointer-multi-fast`, from suite `debug-16g`
- model: Ternary Bonsai 2.5 27B · Q2_0, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `parson-json-pointer` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.3.0, kilo 7.8.40, Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 371 |
| hidden pointer tests | pass | pointer tests: 44 passed, 0 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `█▂▄▄▄▆▇▆▃` | 5m09s | 13m48s | 24m23s |
| peak ctx | `▆▁▂▃▃▅█▇▄` | 23.7K | 31.2K | 38.7K |
| speed | `▆█▇▆▅▄▁▃▆` | 7.4 t/s | 7.7 t/s | 7.9 t/s |
| wired | `▂▁▂▅▅█▆▃▅` | 12.8 GB | 13.0 GB | 13.3 GB |
| swap | `█▁▅▆▁▄▃▄▄` | +0.0 GB | +0.3 GB | +0.8 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired | swap |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 08:24 | T0 | done | 24m23s | 16 | 34.3K  69% | 7.8 | 12.8 GB | +0.8 |
| 02 | 08:48 | T1 | done | 5m09s | 8 | 23.7K  48% | 7.9 | 12.8 GB |  |
| 03 | 08:53 | T2 | done | 10m05s | 9 | 26.8K  54% | 7.8 | 12.8 GB | +0.5 |
| 04 | 09:04 | T3 | done | 11m58s | 17 | 28.8K  58% | 7.7 | 13.1 GB | +0.6 |
| 05 | 09:16 | T4 | done | 11m03s | 10 | 28.7K  58% | 7.7 | 13.1 GB |  |
| 06 | 09:27 | T5 | done | 16m17s | 15 | 33.4K  67% | 7.6 | 13.3 GB | +0.3 |
| 07 | 09:43 | T6 | done | 20m46s | 18 | 38.7K  78% | 7.4 | 13.1 GB | +0.2 |
| 08 | 10:04 | T7 | done | 16m28s | 17 | 36.2K  73% | 7.5 | 13.0 GB | +0.3 |
| 09 | 10:20 | T8 | interrupted | 8m02s | 9 | 29.8K  60% | 7.8 | 13.1 GB | +0.3 |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 9, 1 failed; 8/14 tasks done |
| start-up | 1m11s per session until the first answer |
| speed | 7.7 tokens/s on average |
| tokens | 38.2K written, 123.0K read and 2.3M from the cache |
| context | at most 38.7K of 48K; full in 0 sessions |
| tool calls | 119, 0 failed |
| memory | wired at most 13.3 GB, available at least 0.5 GB, swap +0.8 GB (at most 1.9 GB), model server 4.1 GB, worst pressure warn |

## Files

- changed by the agent: parson.c, parson.h, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
