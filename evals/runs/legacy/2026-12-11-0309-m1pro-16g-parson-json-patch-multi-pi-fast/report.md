# parson-json-patch · bonsai Q2_0 · fast

**118 of 124 hidden tests passed after 9.5 h.** It was interrupted.

- run: `2026-12-11-0309-m1pro-16g-parson-json-patch-multi-pi-fast`, from suite `16g-all`
- model: Ternary Bonsai 2.5 27B · Q2_0, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `parson-json-patch` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.5.1, pi 1.8.0, Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 413 |
| hidden patch tests | **fail** (exit 1) | patch tests: 118 passed, 6 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `▃▁▄▄▆▇▅▆▅█▇▆▂` | 3m43s | 43m49s | 1h17m |
| peak ctx | `▃▁▆▅▆▇▆█▆██▆▂` | 11.4K | 33.2K | 45.0K |
| speed | `▆█▃▄▂▁▂▂▂▁▁▂▆` | 7.7 t/s | 8.0 t/s | 8.6 t/s |
| wired | `▁▁▂▄▂▂▂▁▅▆▅▆█` | 12.4 GB | 12.6 GB | 12.9 GB |
| swap | `▁▁▁▁▂▁▁▃▁▅▃█▂` | +0.0 GB | +0.0 GB | +0.2 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired | swap |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 03:09 | T0 | done | 25m04s | 11 | 22.8K  46% | 8.4 | 12.4 GB |  |
| 02 | 03:34 | T1 | done | 3m43s | 8 | 11.4K  23% | 8.6 | 12.4 GB |  |
| 03 | 03:37 | T2 | done | 38m15s | 32 (5✗) | 34.0K  69% | 7.9 | 12.5 GB |  |
| 04 | 04:16 | T3 | done | 28m50s | 23 (1✗) | 29.0K  59% | 8.1 | 12.6 GB |  |
| 05 | 04:44 | T4 | done | 54m23s | 35 (3✗) | 36.5K  74% | 7.9 | 12.5 GB |  |
| 06 | 05:39 | T5 | done | 1h07m | 30 (2✗) | 42.2K  85% | 7.7 | 12.4 GB |  |
| 07 | 06:46 | T6 | done | 44m34s | 23 (3✗) | 35.4K  72% | 7.9 | 12.5 GB |  |
| 08 | 07:31 | T7 | context full | 56m31s | 28 (3✗) | 43.2K  87% | 7.8 | 12.4 GB |  |
| 09 | 08:27 | T7 | done | 48m14s | 29 (5✗) | 35.9K  72% | 7.8 | 12.7 GB |  |
| 10 | 09:15 | T8 | context full | 1h17m | 30 (4✗) | 45.0K  91% | 7.8 | 12.8 GB | +0.1 |
| 11 | 10:33 | T8 | context full | 1h04m | 19 (8✗) | 43.4K  88% | 7.8 | 12.7 GB |  |
| 12 | 11:37 | T8 | done | 50m21s | 36 (3✗) | 34.5K  70% | 7.9 | 12.8 GB | +0.2 |
| 13 | 12:27 | T9 | interrupted | 11m03s | 9 (1✗) | 18.0K  36% | 8.4 | 12.9 GB |  |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 13; 9/13 tasks done |
| time | 7.1 h writing, 2.3 h reading prompts, 0 min running tools |
| start-up | 29s per session until the first answer |
| speed | 7.7 tokens/s while writing; by context: 8.5 at 0–16K, 8.1 at 16–24K, 7.7 at 24–32K, 7.4 at 32–40K, 7.1 at 40–48K |
| tokens | 197.9K written, 455.2K read and 6.0M from the cache |
| context | at most 45.0K of 48K; full in 3 sessions |
| thinking | 94% of the text outside tool calls; the reasoning budget cut off 15 of 273 steps, the output limit 0 |
| tool calls | 313, 38 failed |
| memory | wired at most 12.9 GB, available at least 0.5 GB, swap +0.2 GB (at most 1.2 GB), model server 4.3 GB, worst pressure warn |

## Files

- changed by the agent: parson.c, parson.h, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
