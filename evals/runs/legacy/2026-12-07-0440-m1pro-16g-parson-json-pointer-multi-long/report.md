# parson-json-pointer · bonsai Q2_0 · long

**44 of 44 hidden tests passed after 6.9 h.** The agent said it was finished.

- run: `2026-12-07-0440-m1pro-16g-parson-json-pointer-multi-long`, from suite `harness-16g`
- model: Ternary Bonsai 2.5 27B · Q2_0, profile `long` (96K window, q4_0 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `parson-json-pointer` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.3.0, kilo 7.8.40, Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 394 |
| hidden pointer tests | pass | pointer tests: 44 passed, 0 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `▂▁▂▂▄█▂▂▁` | 5m12s | 45m36s | 3h08m |
| peak ctx | `▂▁▂▂▄█▃▂▁` | 22.8K | 38.8K | 84.4K |
| speed | `▇█▇▆▄▁▆▆▇` | 4.0 t/s | 5.4 t/s | 6.0 t/s |
| wired | `▁▁▁▂▂█▄█▃` | 11.2 GB | 11.5 GB | 12.2 GB |
| swap | `▁▁▁▁▁█▁▅▁` | +0.0 GB | +0.1 GB | +0.4 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired | swap |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 04:41 | T0 | done | 29m41s | 11 | 31.9K  32% | 5.8 | 11.2 GB |  |
| 02 | 05:10 | T1 | done | 6m10s | 8 | 22.8K  23% | 6.0 | 11.2 GB |  |
| 03 | 05:17 | T2 | done | 15m20s | 12 | 29.5K  29% | 5.7 | 11.2 GB |  |
| 04 | 05:32 | T3 | done | 31m00s | 14 | 33.9K  34% | 5.5 | 11.3 GB |  |
| 05 | 06:03 | T4 | done | 1h24m | 32 (4✗) | 52.3K  53% | 5.0 | 11.3 GB |  |
| 06 | 07:27 | T5 | done | 3h08m | 64 (5✗) | 84.4K  85% | 4.0 | 12.1 GB | +0.4 |
| 07 | 10:36 | T6 | done | 28m45s | 15 | 36.4K  37% | 5.4 | 11.6 GB |  |
| 08 | 11:05 | T7 | done | 21m18s | 19 | 33.6K  34% | 5.4 | 12.2 GB | +0.2 |
| 09 | 11:26 | T8 | done | 5m12s | 7 | 23.9K  24% | 5.9 | 11.5 GB |  |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 9; 9/9 tasks done |
| time | 5.8 h writing, 1.0 h reading prompts, 1 min running tools |
| start-up | 2m14s per session until the first answer |
| speed | 4.6 tokens/s while writing; by context: 6.6 at 0–16K, 6.2 at 16–24K, 5.5 at 24–32K, 5.1 at 32–40K, 4.6 at 40–48K, 4.0 at 48–64K, 3.3 at 64–96K |
| tokens | 96.5K written, 174.1K read and 6.1M from the cache |
| context | at most 84.4K of 96K; full in 0 sessions |
| thinking | 94% of the text outside tool calls; the reasoning budget cut off 9 of 153 steps, the output limit 0 |
| tool calls | 182, 9 failed |
| memory | wired at most 12.2 GB, available at least 0.8 GB, swap +0.4 GB (at most 0.9 GB), model server 3.1 GB, worst pressure warn |

## Files

- changed by the agent: parson.c, parson.h, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
