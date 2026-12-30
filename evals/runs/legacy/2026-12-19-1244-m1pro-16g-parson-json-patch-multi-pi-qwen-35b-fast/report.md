# parson-json-patch · qwen-35b UD-IQ2_XXS · fast

**123 of 124 hidden tests passed after 2.5 h.** The agent said it was finished.

- run: `2026-12-19-1244-m1pro-16g-parson-json-patch-multi-pi-qwen-35b-fast`, from suite `16g-repeats`
- model: Qwen4 35B-A3B · UD-IQ2_XXS, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `parson-json-patch` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.6.0, pi 1.8.0, llama-server 13368 (7b923e60a), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 620 |
| hidden patch tests | **fail** (exit 1) | patch tests: 123 passed, 1 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `▄▄▃▃▇▅▆█▂` | 3m39s | 16m53s | 32m31s |
| peak ctx | `▄▆▂▄▇▆▇█▁` | 11.8K | 27.9K | 39.9K |
| speed | `█▄▆▅▄▁▃▆▇` | 15.7 t/s | 18.1 t/s | 19.8 t/s |
| wired | `▂▂▁▁▂▃█▇▂` | 11.7 GB | 11.8 GB | 12.2 GB |
| swap | `▁▁▁▁▁▁█▁▁` | +0.0 GB | +0.0 GB | +0.1 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 12:44 | T0 | done | 12m03s | 13 | 24.6K  49% | 19.8 | 11.8 GB |
| 02 | 12:56 | T1 | done | 15m44s | 22 | 31.0K  63% | 17.7 | 11.8 GB |
| 03 | 13:12 | T2 | done | 8m17s | 13 (2✗) | 17.3K  35% | 18.6 | 11.7 GB |
| 04 | 13:20 | T3 | done | 10m59s | 17 | 24.3K  49% | 18.2 | 11.7 GB |
| 05 | 13:31 | T4 | done | 28m56s | 31 (2✗) | 34.9K  71% | 17.5 | 11.8 GB |
| 06 | 14:00 | T5 | done | 17m08s | 21 | 32.5K  66% | 15.7 | 11.8 GB |
| 07 | 14:17 | T6 | done | 22m38s | 29 (1✗) | 34.8K  70% | 16.9 | 12.2 GB |
| 08 | 14:40 | T7 | done | 32m31s | 36 (2✗) | 39.9K  81% | 18.9 | 12.2 GB |
| 09 | 15:13 | T8 | done | 3m39s | 9 | 11.8K  24% | 19.4 | 11.8 GB |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 9; 9/9 tasks done |
| time | 1.7 h writing, 51 min reading prompts, 0 min running tools |
| start-up | 52s per session until the first answer |
| speed | 18.3 tokens/s while writing; by context: 18.6 at 0–16K, 18.8 at 16–24K, 17.6 at 24–32K, 18.5 at 32–40K |
| tokens | 110.4K written, 250.7K read and 3.4M from the cache |
| context | at most 39.9K of 48K; full in 0 sessions |
| thinking | 94% of the text outside tool calls; the reasoning budget cut off 8 of 175 steps, the output limit 0 |
| tool calls | 191, 7 failed |
| memory | wired at most 12.2 GB, available at least 0.7 GB, swap +0.1 GB (at most 0.2 GB), model server 2.0 GB, worst pressure warn |
| power, whole Mac | peak 35 W, average 28 W, 69 Wh |

## Files

- changed by the agent: parson.c, parson.h, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
