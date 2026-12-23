# parson-json-pointer · bonsai Q2_0 · fast48b

**44 of 44 hidden tests passed after 3.9 h.** The agent said it was finished.

> ⚠ The agent changed files outside the allowed ones: dbg, dbg.c.

- run: `2026-12-06-1405-m1pro-16g-parson-json-pointer-multi-pi-fast48b-2`, from suite `harness-16g`
- model: Ternary Bonsai 2.5 27B · Q2_0, profile `fast48b` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `parson-json-pointer` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.3.0, pi 1.8.0, Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 475 |
| hidden pointer tests | pass | pointer tests: 44 passed, 0 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `▅▂██▄▃▃▆█▃▂` | 3m49s | 21m28s | 42m24s |
| peak ctx | `▅▁▆▇▄▃▂▆█▃▁` | 10.6K | 23.8K | 39.4K |
| speed | `▅▇▂▂▅▆▆▃▁▆█` | 7.8 t/s | 8.2 t/s | 8.6 t/s |
| wired | `▇▇█▄▁▁▄█▇▄▄` | 12.4 GB | 12.9 GB | 13.3 GB |
| swap | `█▃▂▁▁▁▃█▁▂▁` | +0.0 GB | +0.2 GB | +0.9 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired | swap |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 14:05 | T0 | done | 22m57s | 17 | 25.5K  51% | 8.2 | 13.2 GB | +0.9 |
| 02 | 14:28 | T1 | done | 4m21s | 8 | 10.6K  21% | 8.5 | 13.2 GB | +0.2 |
| 03 | 14:33 | T2 | done | 39m24s | 23 (1✗) | 33.1K  67% | 7.9 | 13.3 GB |  |
| 04 | 15:12 | T3 | done | 39m37s | 31 (4✗) | 33.7K  68% | 8.0 | 12.8 GB |  |
| 05 | 15:52 | T4 | done | 19m05s | 19 | 22.3K  45% | 8.3 | 12.4 GB |  |
| 06 | 16:11 | T5 | done | 14m35s | 14 | 20.5K  41% | 8.4 | 12.4 GB |  |
| 07 | 16:25 | T6 | done | 9m08s | 12 | 16.5K  33% | 8.5 | 12.8 GB | +0.2 |
| 08 | 16:34 | T7 | done | 27m35s | 22 | 30.3K  61% | 8.0 | 13.3 GB | +0.8 |
| 09 | 17:02 | T8 | context full | 42m24s | 29 (2✗) | 39.4K  80% | 7.8 | 13.1 GB |  |
| 10 | 17:44 | T8 | done | 13m10s | 15 | 17.9K  36% | 8.4 | 12.8 GB | +0.1 |
| 11 | 17:58 | T9 | done | 3m49s | 7 | 11.8K  24% | 8.6 | 12.8 GB |  |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 11; 10/10 tasks done |
| time | 3.1 h writing, 50 min reading prompts |
| start-up | 31s per session until the first answer |
| speed | 8.0 tokens/s while writing; by context: 8.5 at 0–16K, 8.1 at 16–24K, 7.7 at 24–32K, 7.4 at 32–40K |
| tokens | 88.9K written, 162.5K read and 3.1M from the cache |
| context | at most 39.4K of 48K; full in 1 session |
| tool calls | 197, 7 failed |
| memory | wired at most 13.3 GB, available at least 0.5 GB, swap +0.9 GB (at most 1.8 GB), model server 4.3 GB, worst pressure warn |

## Files

- changed by the agent: dbg, dbg.c, parson.c, parson.h, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
