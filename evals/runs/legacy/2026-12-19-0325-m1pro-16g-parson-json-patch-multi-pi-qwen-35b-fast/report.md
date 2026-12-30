# parson-json-patch · qwen-35b UD-IQ2_XXS · fast

**124 of 124 hidden tests passed after 4.1 h.** The agent said it was finished.

- run: `2026-12-19-0325-m1pro-16g-parson-json-patch-multi-pi-qwen-35b-fast`, from suite `16g-hard`
- model: Qwen4 35B-A3B · UD-IQ2_XXS, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `parson-json-patch` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.6.0, pi 1.8.0, llama-server 13368 (7b923e60a), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 590 |
| hidden patch tests | pass | patch tests: 124 passed, 0 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `▂▅▄▂▇▇▃█▂▃` | 8m01s | 24m46s | 53m04s |
| peak ctx | `▁▆▅▂▆█▅█▃▅` | 15.1K | 30.9K | 43.7K |
| speed | `▃▁▃▅▄▇▄▅█▄` | 15.4 t/s | 16.9 t/s | 18.5 t/s |
| wired | `▇▆█▆█▆▂▆▁▆` | 11.8 GB | 11.8 GB | 11.9 GB |
| swap | `▅▅█▁▁▁▁▁▁▁` | +0.0 GB | +0.0 GB | +0.1 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 03:25 | T0 | done | 8m27s | 15 (1✗) | 15.1K  30% | 16.1 | 11.8 GB |
| 02 | 03:34 | T1 | done | 30m08s | 50 (2✗) | 34.5K  70% | 15.4 | 11.8 GB |
| 03 | 04:04 | T2 | done | 21m04s | 32 | 31.2K  63% | 16.5 | 11.9 GB |
| 04 | 04:25 | T3 | done | 9m13s | 14 | 19.2K  39% | 17.1 | 11.8 GB |
| 05 | 04:34 | T4 | continues | 43m10s | 36 (1✗) | 36.2K  73% | 16.8 | 11.9 GB |
| 06 | 05:18 | T4 | context full | 45m33s | 53 (5✗) | 43.7K  88% | 17.9 | 11.8 GB |
| 07 | 06:03 | T4 | done | 15m23s | 28 (1✗) | 30.8K  62% | 16.5 | 11.8 GB |
| 08 | 06:18 | T5 | context full | 53m04s | 60 (6✗) | 43.5K  88% | 17.3 | 11.8 GB |
| 09 | 07:12 | T5 | done | 8m01s | 17 | 23.6K  48% | 18.5 | 11.8 GB |
| 10 | 07:20 | T6 | done | 13m37s | 20 | 30.8K  62% | 16.8 | 11.8 GB |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 10; 7/7 tasks done |
| time | 2.5 h writing, 1.1 h reading prompts, 0 min running tools |
| start-up | 54s per session until the first answer |
| speed | 17.3 tokens/s while writing; by context: 16.9 at 0–16K, 17.6 at 16–24K, 16.9 at 24–32K, 18.0 at 32–40K, 18.4 at 40–48K |
| tokens | 154.2K written, 297.4K read and 6.1M from the cache |
| context | at most 43.7K of 48K; full in 2 sessions |
| thinking | 94% of the text outside tool calls; the reasoning budget cut off 18 of 294 steps, the output limit 0 |
| tool calls | 325, 16 failed |
| memory | wired at most 11.9 GB, available at least 0.7 GB, swap +0.1 GB (at most 0.3 GB), model server 2.0 GB, worst pressure warn |
| power, whole Mac | peak 33 W, average 24 W, 98 Wh |

## Files

- changed by the agent: parson.c, parson.h, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
