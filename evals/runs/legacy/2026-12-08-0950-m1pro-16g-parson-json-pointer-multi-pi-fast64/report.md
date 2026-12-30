# parson-json-pointer · bonsai Q2_0 · fast64

**40 of 44 hidden tests passed after 2.9 h.** The agent said it was finished.

- run: `2026-12-08-0950-m1pro-16g-parson-json-pointer-multi-pi-fast64`, from suite `next-16g`
- model: Ternary Bonsai 2.5 27B · Q2_0, profile `fast64` (64K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `parson-json-pointer` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.5.0, pi 1.8.0, Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 464 |
| hidden pointer tests | **fail** (exit 1) | pointer tests: 40 passed, 4 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `█▅▇▇▄▃▆` | 11m11s | 24m39s | 35m41s |
| peak ctx | `█▃▆▆▄▁▆` | 17.6K | 22.8K | 27.2K |
| speed | `▂▂▁▃▇█▅` | 6.0 t/s | 7.1 t/s | 8.5 t/s |
| wired | `█▄▄▇▄▁▄` | 13.1 GB | 13.3 GB | 13.5 GB |
| swap | `█▁▄▂▁▁▄` | +0.0 GB | +0.3 GB | +0.9 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired | swap |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 09:51 | T0 | done | 35m41s | 19 | 27.2K  41% | 6.5 | 13.5 GB | +0.9 |
| 02 | 10:26 | T1 | done | 22m54s | 12 | 19.8K  30% | 6.3 | 13.2 GB |  |
| 03 | 10:49 | T2 | done | 31m09s | 26 (3✗) | 24.3K  37% | 6.0 | 13.3 GB | +0.4 |
| 04 | 11:20 | T3 | done | 30m37s | 22 (1✗) | 25.0K  38% | 6.8 | 13.4 GB |  |
| 05 | 11:51 | T4 | done | 14m25s | 16 | 21.3K  32% | 8.1 | 13.3 GB |  |
| 06 | 12:06 | T5 | done | 11m11s | 13 | 17.6K  26% | 8.5 | 13.1 GB |  |
| 07 | 12:17 | T6 | done | 26m38s | 17 | 24.3K  37% | 7.3 | 13.2 GB | +0.4 |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 7; 7/7 tasks done |
| time | 2.4 h writing, 26 min reading prompts, 0 min running tools |
| start-up | 29s per session until the first answer |
| speed | 6.6 tokens/s while writing; by context: 6.7 at 0–16K, 6.6 at 16–24K, 6.4 at 24–32K |
| tokens | 57.9K written, 86.5K read and 1.5M from the cache |
| context | at most 27.2K of 64K; full in 0 sessions |
| thinking | 90% of the text outside tool calls; the reasoning budget cut off 6 of 99 steps, the output limit 0 |
| tool calls | 125, 4 failed |
| memory | wired at most 13.5 GB, available at least 0.4 GB, swap +0.9 GB (at most 1.2 GB), model server 5.1 GB, worst pressure warn |

## Files

- changed by the agent: parson.c, parson.h, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
