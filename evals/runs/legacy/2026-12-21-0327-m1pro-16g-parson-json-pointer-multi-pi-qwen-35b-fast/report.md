# parson-json-pointer · qwen-35b UD-IQ2_XXS · fast

**43 of 44 hidden tests passed after 44 min.** The agent said it was finished.

- run: `2026-12-21-0327-m1pro-16g-parson-json-pointer-multi-pi-qwen-35b-fast`, from suite `16g-repeats`
- model: Qwen4 35B-A3B · UD-IQ2_XXS, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `parson-json-pointer` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.7.1, pi 1.8.0, llama-server 13368 (7b923e60a), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 431 |
| hidden pointer tests | **fail** (exit 1) | pointer tests: 43 passed, 1 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `▄▇▄█▄` | 6m07s | 8m42s | 13m45s |
| peak ctx | `▁▇▁█▂` | 14.7K | 19.5K | 26.2K |
| speed | `▁▆██▇` | 18.1 t/s | 19.2 t/s | 19.6 t/s |
| wired | `▄█▁▃▂` | 11.5 GB | 11.5 GB | 11.6 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 03:27 | T0 | done | 6m12s | 13 | 14.7K  29% | 18.1 | 11.5 GB |
| 02 | 03:33 | T1 | done | 10m58s | 26 (1✗) | 25.2K  51% | 19.1 | 11.6 GB |
| 03 | 03:44 | T2 | done | 6m31s | 14 | 15.1K  30% | 19.6 | 11.5 GB |
| 04 | 03:51 | T3 | done | 13m45s | 30 (5✗) | 26.2K  53% | 19.5 | 11.5 GB |
| 05 | 04:04 | T4 | done | 6m07s | 14 | 16.3K  33% | 19.5 | 11.5 GB |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 5; 5/5 tasks done |
| time | 30 min writing, 13 min reading prompts, 0 min running tools |
| start-up | 50s per session until the first answer |
| speed | 19.6 tokens/s while writing; by context: 19.6 at 0–16K, 19.4 at 16–24K, 20.0 at 24–32K |
| tokens | 35.0K written, 66.0K read and 1.2M from the cache |
| context | at most 26.2K of 48K; full in 0 sessions |
| thinking | 90% of the text outside tool calls; the reasoning budget cut off 3 of 86 steps, the output limit 0 |
| tool calls | 97, 6 failed |
| memory | wired at most 11.6 GB, available at least 0.9 GB, swap +0.0 GB (at most 0.1 GB), model server 1.9 GB, worst pressure warn |
| power, whole Mac | peak 33 W, average 28 W, 20 Wh |

## Files

- changed by the agent: parson.c, parson.h, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
