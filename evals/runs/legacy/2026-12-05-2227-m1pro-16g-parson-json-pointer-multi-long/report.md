# parson-json-pointer · bonsai Q2_0 · long

**42 of 44 hidden tests passed after 8.9 h.** The agent said it was finished.

- run: `2026-12-05-2227-m1pro-16g-parson-json-pointer-multi-long`, from suite `harness-16g`
- model: Ternary Bonsai 2.5 27B · Q2_0, profile `long` (96K window, q4_0 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `parson-json-pointer` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.3.0, kilo 7.8.40, Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 427 |
| hidden pointer tests | **fail** (exit 1) | pointer tests: 42 passed, 2 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `▂▁▁▂▅▃▂▂▂▂█▁` | 6m30s | 44m11s | 3h08m |
| peak ctx | `▂▁▁▂▅▄▃▂▂▃█▁` | 23.7K | 40.2K | 85.4K |
| speed | `▇█▇▇▄▄▆▇▆▅▁▇` | 4.0 t/s | 5.3 t/s | 6.0 t/s |
| wired | `▆▂▂▂█▂▂▁▁▂▂▁` | 11.2 GB | 11.4 GB | 12.1 GB |
| swap | `▃▁▁▁█▁▁▁▁▁▁▁` | +0.0 GB | +0.1 GB | +0.5 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired | swap |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | Sat 22:27 | T0 | done | 38m41s | 12 | 34.9K  35% | 5.6 | 11.9 GB | +0.1 |
| 02 | Sat 23:06 | T1 | done | 6m30s | 8 | 23.7K  24% | 6.0 | 11.3 GB |  |
| 03 | Sat 23:13 | T2 | done | 13m18s | 11 | 27.6K  28% | 5.8 | 11.4 GB |  |
| 04 | Sat 23:26 | T3 | done | 23m38s | 18 | 31.9K  32% | 5.6 | 11.3 GB |  |
| 05 | Sat 23:50 | T4 | done | 1h38m | 37 (3✗) | 55.9K  56% | 4.7 | 12.1 GB | +0.5 |
| 06 | Sun 01:28 | T5 | done | 54m40s | 30 (3✗) | 49.8K  50% | 4.9 | 11.3 GB |  |
| 07 | Sun 02:23 | T6 | done | 24m15s | 20 | 37.7K  38% | 5.3 | 11.3 GB |  |
| 08 | Sun 02:47 | T7 | done | 19m19s | 12 | 32.2K  32% | 5.6 | 11.3 GB |  |
| 09 | Sun 03:06 | T8 | done | 18m58s | 15 | 33.1K  33% | 5.5 | 11.3 GB |  |
| 10 | Sun 03:25 | T9 | done | 31m16s | 18 | 42.2K  42% | 5.1 | 11.3 GB |  |
| 11 | Sun 03:57 | T10 | done | 3h08m | 52 (2✗) | 85.4K  86% | 4.0 | 11.4 GB |  |
| 12 | Sun 07:05 | T11 | done | 12m55s | 10 | 27.6K  28% | 5.7 | 11.2 GB |  |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 12; 12/12 tasks done |
| time | 7.4 h writing, 1.4 h reading prompts, 1 min running tools |
| start-up | 1m28s per session until the first answer |
| speed | 4.5 tokens/s while writing; by context: 6.6 at 0–16K, 6.2 at 16–24K, 5.5 at 24–32K, 5.0 at 32–40K, 4.5 at 40–48K, 4.1 at 48–64K, 3.3 at 64–96K |
| tokens | 121.0K written, 246.4K read and 7.1M from the cache |
| context | at most 85.4K of 96K; full in 0 sessions |
| thinking | 93% of the text outside tool calls; the reasoning budget cut off 14 of 196 steps, the output limit 0 |
| tool calls | 243, 8 failed |
| memory | wired at most 12.1 GB, available at least 0.7 GB, swap +0.5 GB (at most 0.8 GB), model server 3.0 GB, worst pressure warn |

## Files

- changed by the agent: parson.c, parson.h, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
