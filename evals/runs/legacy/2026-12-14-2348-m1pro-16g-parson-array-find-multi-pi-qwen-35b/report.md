# parson-array-find · qwen-35b UD-IQ2_XXS · qwen-35b

**15 of 15 hidden tests passed after 13 min.** The agent said it was finished.

- run: `2026-12-14-2348-m1pro-16g-parson-array-find-multi-pi-qwen-35b`, from suite `16g-qwen-35b`
- model: Qwen4 35B-A3B · UD-IQ2_XXS, profile `qwen-35b` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `parson-array-find` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.6.0, pi 1.8.0, llama-server 12977 (1579b0254), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 393 |
| hidden find tests | pass | find tests: 15 passed, 0 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `██▅▅` | 2m16s | 3m11s | 4m12s |
| peak ctx | `▇█▁▂` | 8.7K | 10.6K | 12.4K |
| speed | `█▁▁▄` | 17.3 t/s | 18.7 t/s | 21.4 t/s |
| wired | `▆▁▁█` | 12.1 GB | 12.2 GB | 12.2 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 23:48 | T0 | done | 4m12s | 10 | 11.8K  24% | 21.4 | 12.2 GB |
| 02 | 23:52 | T1 | done | 3m59s | 16 | 12.4K  25% | 17.3 | 12.1 GB |
| 03 | 23:56 | T2 | done | 2m16s | 9 | 8.7K  17% | 17.5 | 12.1 GB |
| 04 | 23:59 | T3 | done | 2m18s | 6 | 9.5K  19% | 18.8 | 12.2 GB |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 4; 4/4 tasks done |
| time | 8 min writing, 5 min reading prompts, 0 min running tools |
| start-up | 21s per session until the first answer |
| speed | 19.1 tokens/s while writing |
| tokens | 9.2K written, 23.0K read and 258.8K from the cache |
| context | at most 12.4K of 48K; full in 0 sessions |
| thinking | 72% of the text outside tool calls; the reasoning budget cut off 0 of 34 steps, the output limit 0 |
| tool calls | 41, 0 failed |
| memory | wired at most 12.2 GB, available at least 0.9 GB, swap +0.0 GB (at most 0.5 GB), model server 1.8 GB, worst pressure normal |

## Files

- changed by the agent: parson.c, parson.h, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
