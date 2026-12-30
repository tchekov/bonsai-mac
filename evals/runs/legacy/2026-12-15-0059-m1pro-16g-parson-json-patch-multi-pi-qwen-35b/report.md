# parson-json-patch · qwen-35b UD-IQ2_XXS · qwen-35b

**124 of 124 hidden tests passed after 1.8 h.** The agent said it was finished.

- run: `2026-12-15-0059-m1pro-16g-parson-json-patch-multi-pi-qwen-35b`, from suite `16g-qwen-35b`
- model: Qwen4 35B-A3B · UD-IQ2_XXS, profile `qwen-35b` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `parson-json-patch` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.6.0, pi 1.8.0, llama-server 12977 (1579b0254), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 595 |
| hidden patch tests | pass | patch tests: 124 passed, 0 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `▆▃▅▅▅▇▄██▅` | 5m39s | 10m53s | 16m44s |
| peak ctx | `▄▁▂▃▄█▂▇█▄` | 16.1K | 24.4K | 34.2K |
| speed | `█▅▆▆▄▆▄▁█▃` | 15.2 t/s | 16.6 t/s | 17.7 t/s |
| wired | `█▁▁▁▂▂▂▅▅▄` | 12.0 GB | 12.0 GB | 12.0 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 00:59 | T0 | done | 12m07s | 14 | 23.1K  47% | 17.5 | 12.0 GB |
| 02 | 01:11 | T1 | done | 5m39s | 17 | 16.1K  32% | 16.5 | 12.0 GB |
| 03 | 01:17 | T2 | done | 8m33s | 26 | 17.8K  36% | 16.9 | 12.0 GB |
| 04 | 01:25 | T3 | done | 9m41s | 15 | 20.5K  41% | 17.1 | 12.0 GB |
| 05 | 01:35 | T4 | done | 10m10s | 19 | 24.5K  49% | 16.4 | 12.0 GB |
| 06 | 01:45 | T5 | done | 15m01s | 26 | 33.5K  68% | 16.9 | 12.0 GB |
| 07 | 02:00 | T6 | done | 6m24s | 15 | 18.7K  37% | 16.4 | 12.0 GB |
| 08 | 02:07 | T7 | done | 16m44s | 24 | 32.9K  66% | 15.2 | 12.0 GB |
| 09 | 02:23 | T8 | done | 15m48s | 18 | 34.2K  69% | 17.7 | 12.0 GB |
| 10 | 02:39 | T9 | done | 8m38s | 18 | 22.6K  45% | 15.9 | 12.0 GB |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 10; 10/10 tasks done |
| time | 1.3 h writing, 29 min reading prompts, 0 min running tools |
| start-up | 19s per session until the first answer |
| speed | 17.3 tokens/s while writing; by context: 16.9 at 0–16K, 17.4 at 16–24K, 17.3 at 24–32K, 18.2 at 32–40K |
| tokens | 82.5K written, 132.3K read and 2.6M from the cache |
| context | at most 34.2K of 48K; full in 0 sessions |
| thinking | 91% of the text outside tool calls; the reasoning budget cut off 5 of 162 steps, the output limit 0 |
| tool calls | 192, 0 failed |
| memory | wired at most 12.0 GB, available at least 0.9 GB, swap +0.0 GB (at most 0.5 GB), model server 1.9 GB, worst pressure warn |

## Files

- changed by the agent: parson.c, parson.h, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
