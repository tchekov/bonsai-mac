# parson-array-find · bonsai Q2_0 · long

**15 of 15 hidden tests passed after 1.6 h.** The agent said it was finished.

- run: `2026-12-07-1535-m1pro-16g-parson-array-find-multi-pi-long`, from suite `harness-16g`
- model: Ternary Bonsai 2.5 27B · Q2_0, profile `long` (96K window, q4_0 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `parson-array-find` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.4.0, pi 1.8.0, Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 441 |
| hidden find tests | pass | find tests: 15 passed, 0 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `█▂▃▄▄▆▄▂` | 4m02s | 11m56s | 26m44s |
| peak ctx | `█▁▃▅▃▆▄▂` | 9.2K | 14.4K | 21.0K |
| speed | `▁█▅▄▆▄▅▇` | 6.7 t/s | 7.3 t/s | 7.7 t/s |
| wired | `▇▃▂█▁▁▂▁` | 11.2 GB | 11.5 GB | 12.2 GB |
| swap | `█▁▁▇▁▁▁▁` | +0.0 GB | +0.0 GB | +0.2 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired | swap |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 15:35 | T0 | done | 26m44s | 16 | 21.0K  21% | 6.7 | 12.1 GB | +0.2 |
| 02 | 16:02 | T1 | done | 4m02s | 8 | 9.2K   9% | 7.7 | 11.5 GB |  |
| 03 | 16:06 | T2 | done | 8m08s | 12 | 13.0K  13% | 7.3 | 11.4 GB |  |
| 04 | 16:14 | T3 | done | 11m26s | 14 | 16.1K  16% | 7.1 | 12.2 GB | +0.2 |
| 05 | 16:25 | T4 | done | 9m50s | 11 | 13.1K  13% | 7.4 | 11.2 GB |  |
| 06 | 16:35 | T5 | done | 19m16s | 16 (1✗) | 18.1K  18% | 7.1 | 11.3 GB |  |
| 07 | 16:55 | T6 | done | 11m07s | 12 (1✗) | 13.7K  13% | 7.3 | 11.3 GB |  |
| 08 | 17:06 | T7 | done | 4m51s | 9 | 10.7K  10% | 7.5 | 11.3 GB |  |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 8; 8/8 tasks done |
| time | 1.3 h writing, 18 min reading prompts, 0 min running tools |
| start-up | 30s per session until the first answer |
| speed | 6.9 tokens/s while writing; by context: 7.2 at 0–16K, 6.3 at 16–24K |
| tokens | 32.0K written, 61.4K read and 777.4K from the cache |
| context | at most 21.0K of 96K; full in 0 sessions |
| thinking | 86% of the text outside tool calls; the reasoning budget cut off 2 of 77 steps, the output limit 0 |
| tool calls | 98, 2 failed |
| memory | wired at most 12.2 GB, available at least 0.7 GB, swap +0.2 GB (at most 2.6 GB), model server 3.0 GB, worst pressure warn |

## Files

- changed by the agent: parson.c, parson.h, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
