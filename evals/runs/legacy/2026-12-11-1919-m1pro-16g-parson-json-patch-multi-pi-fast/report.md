# parson-json-patch · bonsai Q2_0 · fast

**123 of 124 hidden tests passed after 7.2 h.** The agent said it was finished.

- run: `2026-12-11-1919-m1pro-16g-parson-json-patch-multi-pi-fast`, from suite `16g-all`
- model: Ternary Bonsai 2.5 27B · Q2_0, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `parson-json-patch` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.5.1, pi 1.8.0, Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 576 |
| hidden patch tests | **fail** (exit 1) | patch tests: 123 passed, 1 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `▃▃▃▇▂█▆▆▆▁` | 4m10s | 43m06s | 1h26m |
| peak ctx | `▄▄▄█▃█▇█▇▁` | 11.5K | 31.1K | 43.1K |
| speed | `▆▅▅▁▆▂▂▁▂█` | 7.7 t/s | 8.1 t/s | 8.6 t/s |
| wired | `▂▃▂▃▁█▆▄▄▃` | 12.4 GB | 12.6 GB | 12.9 GB |
| swap | `█▆▁▃▁▁▁▂▃▁` | +0.0 GB | +0.2 GB | +0.8 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired | swap |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | Fri 19:19 | T0 | done | 23m42s | 17 (1✗) | 25.0K  50% | 8.3 | 12.5 GB | +0.8 |
| 02 | Fri 19:42 | T1 | done | 21m05s | 21 | 23.9K  48% | 8.2 | 12.5 GB | +0.6 |
| 03 | Fri 20:04 | T2 | done | 20m44s | 19 | 25.8K  52% | 8.2 | 12.5 GB |  |
| 04 | Fri 20:24 | T3 | context full | 1h08m | 41 (4✗) | 43.1K  87% | 7.7 | 12.5 GB | +0.3 |
| 05 | Fri 21:32 | T3 | done | 12m56s | 15 | 20.0K  40% | 8.3 | 12.4 GB |  |
| 06 | Fri 21:45 | T4 | context full | 1h26m | 32 (3✗) | 43.0K  87% | 7.9 | 12.9 GB |  |
| 07 | Fri 23:12 | T4 | done | 1h01m | 29 (4✗) | 39.2K  79% | 7.8 | 12.7 GB |  |
| 08 | Sat 00:13 | T5 | done | 1h05m | 41 (2✗) | 42.3K  86% | 7.7 | 12.6 GB | +0.2 |
| 09 | Sat 01:18 | T6 | done | 1h07m | 37 (3✗) | 37.3K  75% | 7.8 | 12.6 GB | +0.2 |
| 10 | Sat 02:26 | T7 | done | 4m10s | 6 | 11.5K  23% | 8.6 | 12.6 GB |  |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 10; 8/8 tasks done |
| time | 5.6 h writing, 1.6 h reading prompts, 0 min running tools |
| start-up | 35s per session until the first answer |
| speed | 7.7 tokens/s while writing; by context: 8.6 at 0–16K, 8.1 at 16–24K, 7.7 at 24–32K, 7.4 at 32–40K, 7.1 at 40–48K |
| tokens | 154.9K written, 313.9K read and 4.9M from the cache |
| context | at most 43.1K of 48K; full in 2 sessions |
| thinking | 94% of the text outside tool calls; the reasoning budget cut off 20 of 219 steps, the output limit 0 |
| tool calls | 258, 17 failed |
| memory | wired at most 12.9 GB, available at least 0.5 GB, swap +0.8 GB (at most 1.5 GB), model server 4.3 GB, worst pressure warn |

## Files

- changed by the agent: parson.c, parson.h, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
