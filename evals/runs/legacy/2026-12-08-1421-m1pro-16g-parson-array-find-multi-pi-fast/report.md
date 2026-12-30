# parson-array-find · bonsai Q2_0 · fast

**15 of 15 hidden tests passed after 40 min.** The agent said it was finished.

- run: `2026-12-08-1421-m1pro-16g-parson-array-find-multi-pi-fast`, from suite `local-16g`
- model: Ternary Bonsai 2.5 27B · Q2_0, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `parson-array-find` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.5.0, pi 1.8.0, Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 378 |
| hidden find tests | pass | find tests: 15 passed, 0 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `█▅▇▃` | 3m43s | 9m49s | 14m41s |
| peak ctx | `█▄█▁` | 9.1K | 13.2K | 16.1K |
| speed | `▃▅▁█` | 8.5 t/s | 8.6 t/s | 8.7 t/s |
| wired | `▅▂█▁` | 12.2 GB | 12.3 GB | 12.5 GB |
| swap | `▁█▁▁` | +0.0 GB | +0.0 GB | +0.0 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 14:22 | T0 | done | 14m41s | 16 | 15.8K  32% | 8.6 | 12.4 GB |
| 02 | 14:36 | T1 | done | 8m06s | 13 | 11.7K  23% | 8.7 | 12.3 GB |
| 03 | 14:44 | T2 | done | 12m48s | 16 | 16.1K  32% | 8.5 | 12.5 GB |
| 04 | 14:57 | T3 | done | 3m43s | 9 | 9.1K  18% | 8.7 | 12.2 GB |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 4; 4/4 tasks done |
| time | 30 min writing, 9 min reading prompts, 0 min running tools |
| start-up | 35s per session until the first answer |
| speed | 8.5 tokens/s while writing |
| tokens | 15.5K written, 31.2K read and 339.3K from the cache |
| context | at most 16.1K of 48K; full in 0 sessions |
| thinking | 84% of the text outside tool calls; the reasoning budget cut off 1 of 38 steps, the output limit 0 |
| tool calls | 54, 0 failed |
| memory | wired at most 12.5 GB, available at least 0.8 GB, swap +0.0 GB (at most 0.2 GB), model server 4.1 GB, worst pressure warn |

## Files

- changed by the agent: parson.c, parson.h, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
