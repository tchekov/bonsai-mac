# parson-json-patch · qwen-35b UD-IQ2_XXS · fast-qwen-35b

**100 of 124 hidden tests passed, but make test failed after 51 min.** It was interrupted.

- run: `2026-12-16-0647-m1pro-16g-parson-json-patch-multi-pi-fast-qwen-35b`, from suite `16g-profile-design`
- model: Qwen4 35B-A3B · UD-IQ2_XXS, profile `fast-qwen-35b` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `parson-json-patch` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.6.0, pi 1.8.0, llama-server 12977 (1579b0254), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | **fail** (exit 1) | Tests failed: 1 |
| hidden patch tests | **fail** (exit 1) | patch tests: 100 passed, 24 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `▅▇▆▆█` | 7m01s | 10m07s | 12m46s |
| peak ctx | `▁▇▄▄█` | 17.5K | 23.2K | 27.8K |
| speed | `█▄▇▅▁` | 17.0 t/s | 18.0 t/s | 18.6 t/s |
| wired | `▂▁▂▂█` | 12.5 GB | 12.6 GB | 12.8 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 06:48 | T0 | done | 7m01s | 13 | 17.5K  35% | 18.6 | 12.5 GB |
| 02 | 06:55 | T1 | done | 11m32s | 21 | 27.0K  54% | 17.8 | 12.5 GB |
| 03 | 07:06 | T2 | done | 9m55s | 27 (1✗) | 21.8K  44% | 18.4 | 12.5 GB |
| 04 | 07:16 | T3 | done | 9m18s | 17 | 22.0K  44% | 18.0 | 12.5 GB |
| 05 | 07:25 | T4 | interrupted | 12m46s | 24 | 27.8K  56% | 17.0 | 12.8 GB |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 5; 4/9 tasks done |
| time | 38 min writing, 11 min reading prompts, 0 min running tools |
| start-up | 18s per session until the first answer |
| speed | 18.3 tokens/s while writing; by context: 18.1 at 0–16K, 18.6 at 16–24K, 17.7 at 24–32K |
| tokens | 42.0K written, 61.4K read and 1.4M from the cache |
| context | at most 27.8K of 48K; full in 0 sessions |
| thinking | 92% of the text outside tool calls; the reasoning budget cut off 1 of 93 steps, the output limit 0 |
| tool calls | 102, 1 failed |
| memory | wired at most 12.8 GB, available at least 0.6 GB, swap +0.0 GB (at most 0.4 GB), model server 1.9 GB, worst pressure warn |

## Files

- changed by the agent: parson.c, parson.h, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
