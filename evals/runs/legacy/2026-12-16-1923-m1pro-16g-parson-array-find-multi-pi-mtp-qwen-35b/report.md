# parson-array-find · qwen-35b UD-IQ2_XXS · mtp-qwen-35b

**15 of 15 hidden tests passed after 24 min.** The agent said it was finished.

- run: `2026-12-16-1923-m1pro-16g-parson-array-find-multi-pi-mtp-qwen-35b`, from suite `16g-showdown-candidates`
- model: Qwen4 35B-A3B · UD-IQ2_XXS, profile `mtp-qwen-35b` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `parson-array-find` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.6.0, pi 1.8.0, llama-server 13368 (7b923e60a), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 382 |
| hidden find tests | pass | find tests: 15 passed, 0 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `█▇▄▆▄` | 2m59s | 4m52s | 7m03s |
| peak ctx | `▇█▁▃▁` | 8.9K | 11.7K | 15.4K |
| speed | `▁████` | 13.0 t/s | 15.7 t/s | 16.6 t/s |
| wired | `██▁▂▅` | 12.6 GB | 12.7 GB | 12.8 GB |
| swap | `█▁▁▁▁` | +0.0 GB | +0.0 GB | +0.1 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired | swap |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 19:23 | T0 | done | 7m03s | 9 | 14.1K  28% | 13.0 | 12.7 GB | +0.1 |
| 02 | 19:30 | T1 | done | 6m24s | 15 | 15.4K  31% | 16.3 | 12.8 GB |  |
| 03 | 19:36 | T2 | done | 3m19s | 8 | 8.9K  18% | 16.6 | 12.6 GB |  |
| 04 | 19:40 | T3 | done | 4m35s | 12 | 11.1K  22% | 16.3 | 12.6 GB |  |
| 05 | 19:44 | T4 | done | 2m59s | 8 | 9.1K  18% | 16.5 | 12.7 GB |  |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 5; 5/5 tasks done |
| time | 14 min writing, 10 min reading prompts, 0 min running tools |
| start-up | 56s per session until the first answer |
| speed | 15.1 tokens/s while writing |
| tokens | 12.6K written, 46.1K read and 374.3K from the cache |
| context | at most 15.4K of 48K; full in 0 sessions |
| thinking | 76% of the text outside tool calls; the reasoning budget cut off 0 of 46 steps, the output limit 0 |
| tool calls | 52, 0 failed |
| memory | wired at most 12.8 GB, available at least 0.6 GB, swap +0.1 GB (at most 0.5 GB), model server 2.2 GB, worst pressure warn |

## Files

- changed by the agent: parson.c, parson.h, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
