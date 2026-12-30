# parson-array-find · bonsai Q2_0 · fast

**15 of 15 hidden tests passed after 52 min.** The agent said it was finished.

- run: `2026-12-10-2241-m1pro-16g-parson-array-find-multi-pi-fast`, from suite `16g-all`
- model: Ternary Bonsai 2.5 27B · Q2_0, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `parson-array-find` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.5.1, pi 1.8.0, Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 383 |
| hidden find tests | pass | find tests: 15 passed, 0 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `█▄▃▅` | 7m55s | 12m59s | 22m14s |
| peak ctx | `█▄▁▃` | 12.8K | 16.5K | 22.0K |
| speed | `▁▅█▆` | 8.4 t/s | 8.5 t/s | 8.6 t/s |
| wired | `█▁▃▄` | 12.5 GB | 12.6 GB | 12.7 GB |
| swap | `█▄▄▁` | +0.0 GB | +0.2 GB | +0.5 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired | swap |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 22:41 | T0 | done | 22m14s | 15 | 22.0K  44% | 8.4 | 12.7 GB | +0.5 |
| 02 | 23:03 | T1 | done | 10m16s | 19 | 16.2K  32% | 8.5 | 12.5 GB | +0.2 |
| 03 | 23:14 | T2 | done | 7m55s | 12 | 12.8K  26% | 8.6 | 12.6 GB | +0.2 |
| 04 | 23:22 | T3 | done | 11m31s | 15 (1✗) | 14.9K  30% | 8.6 | 12.6 GB |  |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 4; 4/4 tasks done |
| time | 42 min writing, 10 min reading prompts, 0 min running tools |
| start-up | 38s per session until the first answer |
| speed | 8.4 tokens/s while writing; by context: 8.5 at 0–16K, 8.1 at 16–24K |
| tokens | 21.0K written, 35.1K read and 533.3K from the cache |
| context | at most 22.0K of 48K; full in 0 sessions |
| thinking | 88% of the text outside tool calls; the reasoning budget cut off 2 of 49 steps, the output limit 0 |
| tool calls | 61, 1 failed |
| memory | wired at most 12.7 GB, available at least 0.6 GB, swap +0.5 GB (at most 0.9 GB), model server 4.1 GB, worst pressure warn |

## Files

- changed by the agent: parson.c, parson.h, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
