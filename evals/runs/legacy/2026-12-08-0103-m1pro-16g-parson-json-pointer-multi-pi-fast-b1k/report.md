# parson-json-pointer · bonsai Q2_0 · fast-b1k

**43 of 44 hidden tests passed after 4.0 h.** The agent said it was finished.

- run: `2026-12-08-0103-m1pro-16g-parson-json-pointer-multi-pi-fast-b1k`, from suite `next-16g`
- model: Ternary Bonsai 2.5 27B · Q2_0, profile `fast-b1k` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `parson-json-pointer` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.5.0, pi 1.8.0, Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 402 |
| hidden pointer tests | **fail** (exit 1) | pointer tests: 43 passed, 1 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `▃█▅█▆▃▃` | 14m28s | 34m24s | 58m08s |
| peak ctx | `▁█▄█▅▁▂` | 18.1K | 30.0K | 44.3K |
| speed | `█▁▅▁▄▇▆` | 7.7 t/s | 8.1 t/s | 8.5 t/s |
| wired | `█▆▄▇▅▁▅` | 12.3 GB | 12.4 GB | 12.5 GB |
| swap | `█▆▁▆▁▁▂` | +0.0 GB | +0.2 GB | +0.5 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired | swap |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 01:03 | T0 | done | 14m28s | 13 (1✗) | 18.1K  36% | 8.5 | 12.5 GB | +0.5 |
| 02 | 01:17 | T1 | context full | 57m42s | 47 (2✗) | 44.3K  90% | 7.7 | 12.4 GB | +0.3 |
| 03 | 02:15 | T1 | done | 32m54s | 30 (1✗) | 28.2K  57% | 8.2 | 12.4 GB |  |
| 04 | 02:48 | T2 | context full | 58m08s | 41 (1✗) | 44.2K  89% | 7.7 | 12.5 GB | +0.4 |
| 05 | 03:46 | T2 | done | 43m02s | 37 (3✗) | 33.6K  68% | 8.0 | 12.4 GB |  |
| 06 | 04:29 | T3 | done | 15m23s | 18 | 19.2K  39% | 8.4 | 12.3 GB |  |
| 07 | 04:45 | T4 | done | 19m08s | 28 (3✗) | 22.6K  45% | 8.3 | 12.4 GB | +0.1 |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 7; 5/5 tasks done |
| time | 3.4 h writing, 33 min reading prompts, 0 min running tools |
| start-up | 50s per session until the first answer |
| speed | 7.9 tokens/s while writing; by context: 8.5 at 0–16K, 8.1 at 16–24K, 7.7 at 24–32K, 7.4 at 32–40K, 7.1 at 40–48K |
| tokens | 98.5K written, 105.9K read and 4.0M from the cache |
| context | at most 44.3K of 48K; full in 2 sessions |
| thinking | 94% of the text outside tool calls; the reasoning budget cut off 22 of 188 steps, the output limit 0 |
| tool calls | 214, 11 failed |
| memory | wired at most 12.5 GB, available at least 0.6 GB, swap +0.5 GB (at most 1.7 GB), model server 4.3 GB, worst pressure warn |

## Files

- changed by the agent: parson.c, parson.h, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
