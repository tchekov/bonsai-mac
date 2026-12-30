# parson-json-pointer · bonsai Q2_0 · fast

**43 of 44 hidden tests passed after 4.7 h.** It was stopped: T6 filled the context 3 sessions in a row: split it in .bonsai/state.json or use a profile with a larger window.

> ⚠ The agent changed files outside the allowed ones: debug_mb, debug_mb.c.

- run: `2026-12-08-0504-m1pro-16g-parson-json-pointer-multi-pi-fast`, from suite `next-16g`
- model: Ternary Bonsai 2.5 27B · Q2_0, profile `fast` (48K window, f16 KV cache, effort low)
- mode: task loop (`multi`)
- problem: `parson-json-pointer` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.5.0, pi 1.8.0, Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 467 |
| hidden pointer tests | **fail** (exit 1) | pointer tests: 43 passed, 1 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `▃▃▄▄▃▃▇▇█` | 12m34s | 31m13s | 58m30s |
| peak ctx | `▂▁▃▄▂▃███` | 15.9K | 28.9K | 44.1K |
| speed | `██▅▅▇▆▂▁▂` | 7.7 t/s | 8.2 t/s | 8.5 t/s |
| wired | `▁▁▂▂▁▁▂▅█` | 12.4 GB | 12.5 GB | 13.1 GB |
| swap | `▄▁▂▁▂▂▅▂█` | +0.0 GB | +0.2 GB | +0.6 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired | swap |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 05:04 | T0 | done | 18m38s | 14 (1✗) | 19.2K  39% | 8.5 | 12.4 GB | +0.2 |
| 02 | 05:23 | T1 | done | 12m34s | 16 | 15.9K  32% | 8.5 | 12.4 GB |  |
| 03 | 05:35 | T2 | done | 27m22s | 20 (4✗) | 25.4K  51% | 8.2 | 12.4 GB | +0.1 |
| 04 | 06:03 | T3 | done | 28m06s | 22 (1✗) | 26.0K  52% | 8.2 | 12.4 GB |  |
| 05 | 06:31 | T4 | done | 13m45s | 17 | 20.0K  40% | 8.4 | 12.4 GB |  |
| 06 | 06:44 | T5 | done | 18m56s | 18 (1✗) | 22.7K  46% | 8.3 | 12.4 GB |  |
| 07 | 07:03 | T6 | context full | 51m36s | 33 (2✗) | 43.9K  89% | 7.8 | 12.4 GB | +0.3 |
| 08 | 07:55 | T6 | context full | 51m34s | 29 (4✗) | 44.1K  89% | 7.7 | 12.8 GB |  |
| 09 | 08:47 | T6 | context full | 58m30s | 27 (1✗) | 43.1K  87% | 7.8 | 13.1 GB | +0.6 |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 9; 6/7 tasks done |
| time | 3.9 h writing, 44 min reading prompts, 0 min running tools |
| start-up | 40s per session until the first answer |
| speed | 7.9 tokens/s while writing; by context: 8.5 at 0–16K, 8.1 at 16–24K, 7.7 at 24–32K, 7.4 at 32–40K, 7.1 at 40–48K |
| tokens | 111.6K written, 144.0K read and 3.1M from the cache |
| context | at most 44.1K of 48K; full in 3 sessions |
| thinking | 93% of the text outside tool calls; the reasoning budget cut off 12 of 160 steps, the output limit 0 |
| tool calls | 196, 14 failed |
| memory | wired at most 13.1 GB, available at least 0.6 GB, swap +0.6 GB (at most 2.0 GB), model server 4.3 GB, worst pressure warn |

## Files

- changed by the agent: debug_mb, debug_mb.c, parson.c, parson.h, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
