# parson-json-pointer · glimmer UD-IQ2_XXS · fast

**44 of 44 hidden tests passed after 1.5 h.** The agent said it was finished.

- run: `2026-12-22-0009-m1pro-16g-parson-json-pointer-multi-pi-glimmer-fast`, from suite `16g-defaults`
- model: Muse Glimmer 1.5 30B · UD-IQ2_XXS, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `parson-json-pointer` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.7.1, pi 1.8.0, llama-server 13368 (7b923e60a), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 494 |
| hidden pointer tests | pass | pointer tests: 44 passed, 0 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `█▇▅▆▇▃` | 5m22s | 15m02s | 21m01s |
| peak ctx | `█▇▅▇█▁` | 10.5K | 20.3K | 24.1K |
| speed | `▁▃█▃▃▇` | 6.7 t/s | 7.0 t/s | 7.3 t/s |
| wired | `▆█▁▂▂▁` | 12.2 GB | 12.4 GB | 12.7 GB |
| swap | `█▁▁▁▁▁` | +0.0 GB | +0.0 GB | +0.1 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 00:09 | T0 | done | 21m01s | 20 | 23.2K  47% | 6.7 | 12.6 GB |
| 02 | 00:30 | T1 | done | 18m47s | 19 | 22.8K  46% | 6.9 | 12.7 GB |
| 03 | 00:49 | T2 | done | 10m55s | 11 | 18.9K  38% | 7.3 | 12.3 GB |
| 04 | 01:00 | T3 | done | 15m26s | 20 | 22.5K  45% | 6.9 | 12.3 GB |
| 05 | 01:16 | T4 | done | 18m43s | 11 | 24.1K  48% | 6.9 | 12.3 GB |
| 06 | 01:34 | T5 | done | 5m22s | 8 | 10.5K  21% | 7.2 | 12.2 GB |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 6; 6/6 tasks done |
| time | 60 min writing, 30 min reading prompts, 0 min running tools |
| start-up | 1m48s per session until the first answer |
| speed | 6.4 tokens/s while writing; by context: 6.6 at 0–16K, 6.4 at 16–24K |
| tokens | 23.0K written, 98.9K read and 924.3K from the cache |
| context | at most 24.1K of 48K; full in 0 sessions |
| thinking | 90% of the text outside tool calls; the reasoning budget cut off 0 of 66 steps, the output limit 0 |
| tool calls | 89, 0 failed |
| memory | wired at most 12.7 GB, available at least 0.7 GB, swap +0.1 GB (at most 0.2 GB), model server 1.4 GB, worst pressure warn |
| power, whole Mac | peak 41 W, average 39 W, 59 Wh |

## Files

- changed by the agent: parson.c, parson.h, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
