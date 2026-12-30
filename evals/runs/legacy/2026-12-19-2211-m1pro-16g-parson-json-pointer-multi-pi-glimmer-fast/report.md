# parson-json-pointer · glimmer UD-IQ2_XXS · fast

**44 of 44 hidden tests passed after 1.6 h.** The agent said it was finished.

- run: `2026-12-19-2211-m1pro-16g-parson-json-pointer-multi-pi-glimmer-fast`, from suite `16g-glimmer`
- model: Muse Glimmer 1.5 30B · UD-IQ2_XXS, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `parson-json-pointer` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.7.0, pi 1.8.0, llama-server 13368 (7b923e60a), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 454 |
| hidden pointer tests | pass | pointer tests: 44 passed, 0 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `█▇▅▆▇▃` | 7m20s | 15m42s | 22m01s |
| peak ctx | `█▅▃█▆▁` | 13.2K | 20.8K | 25.9K |
| speed | `▁▂▇▆█▄` | 6.5 t/s | 6.9 t/s | 7.2 t/s |
| wired | `█▁▂▁▁▂` | 12.6 GB | 12.9 GB | 13.8 GB |
| swap | `█▁▁▁▁▁` | +0.0 GB | +0.0 GB | +0.2 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired | swap |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 22:11 | T0 | done | 22m01s | 12 | 25.9K  52% | 6.5 | 13.8 GB | +0.2 |
| 02 | 22:33 | T1 | done | 18m05s | 21 | 21.0K  42% | 6.6 | 12.7 GB |  |
| 03 | 22:51 | T2 | done | 12m10s | 13 | 17.5K  35% | 7.1 | 12.7 GB |  |
| 04 | 23:03 | T3 | done | 16m16s | 16 | 25.5K  51% | 7.0 | 12.6 GB |  |
| 05 | 23:19 | T4 | done | 18m21s | 16 | 21.6K  43% | 7.2 | 12.6 GB |  |
| 06 | 23:38 | T5 | done | 7m20s | 9 | 13.2K  26% | 6.8 | 12.7 GB |  |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 6; 6/6 tasks done |
| time | 1.1 h writing, 30 min reading prompts, 0 min running tools |
| start-up | 1m49s per session until the first answer |
| speed | 6.4 tokens/s while writing; by context: 6.6 at 0–16K, 6.4 at 16–24K, 6.4 at 24–32K |
| tokens | 24.6K written, 100.1K read and 830.7K from the cache |
| context | at most 25.9K of 48K; full in 0 sessions |
| thinking | 90% of the text outside tool calls; the reasoning budget cut off 0 of 61 steps, the output limit 0 |
| tool calls | 87, 0 failed |
| memory | wired at most 13.8 GB, available at least 0.3 GB, swap +0.2 GB (at most 1.2 GB), model server 1.4 GB, worst pressure warn |
| power, whole Mac | peak 44 W, average 41 W, 64 Wh |

## Files

- changed by the agent: parson.c, parson.h, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
