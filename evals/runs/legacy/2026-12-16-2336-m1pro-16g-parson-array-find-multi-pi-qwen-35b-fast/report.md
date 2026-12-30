# parson-array-find · qwen-35b UD-IQ2_XXS · fast

**15 of 15 hidden tests passed after 17 min.** The agent said it was finished.

- run: `2026-12-16-2336-m1pro-16g-parson-array-find-multi-pi-qwen-35b-fast`, from suite `16g-defaults`
- model: Qwen4 35B-A3B · UD-IQ2_XXS, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `parson-array-find` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.6.0, pi 1.8.0, llama-server 13368 (7b923e60a), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 389 |
| hidden find tests | pass | find tests: 15 passed, 0 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `█▆▇` | 4m21s | 5m32s | 6m30s |
| peak ctx | `█▁▄` | 11.9K | 12.8K | 13.8K |
| speed | `▁▅█` | 16.6 t/s | 17.2 t/s | 17.9 t/s |
| wired | `█▁█` | 12.0 GB | 12.1 GB | 12.1 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 23:37 | T0 | done | 6m30s | 10 | 13.8K  28% | 16.6 | 12.1 GB |
| 02 | 23:43 | T1 | done | 4m21s | 16 | 11.9K  24% | 17.2 | 12.0 GB |
| 03 | 23:47 | T2 | done | 5m45s | 13 | 12.8K  26% | 17.9 | 12.1 GB |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 3; 3/3 tasks done |
| time | 10 min writing, 6 min reading prompts, 0 min running tools |
| start-up | 53s per session until the first answer |
| speed | 17.3 tokens/s while writing |
| tokens | 10.8K written, 28.3K read and 286.8K from the cache |
| context | at most 13.8K of 48K; full in 0 sessions |
| thinking | 81% of the text outside tool calls; the reasoning budget cut off 0 of 35 steps, the output limit 0 |
| tool calls | 39, 0 failed |
| memory | wired at most 12.1 GB, available at least 0.8 GB, swap +0.0 GB (at most 0.2 GB), model server 1.9 GB, worst pressure warn |

## Files

- changed by the agent: parson.c, parson.h, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
