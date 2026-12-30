# parson-json-pointer · qwen-35b UD-IQ2_XXS · qwen-35b

**43 of 44 hidden tests passed after 58 min.** The agent said it was finished.

- run: `2026-12-15-0001-m1pro-16g-parson-json-pointer-multi-pi-qwen-35b`, from suite `16g-qwen-35b`
- model: Qwen4 35B-A3B · UD-IQ2_XXS, profile `qwen-35b` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `parson-json-pointer` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.6.0, pi 1.8.0, llama-server 12977 (1579b0254), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 446 |
| hidden pointer tests | **fail** (exit 1) | pointer tests: 43 passed, 1 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `▄▄▅▄█▆▂` | 2m52s | 8m15s | 14m59s |
| peak ctx | `▂▄▄▃█▆▁` | 10.6K | 18.8K | 29.3K |
| speed | `█▄▂▃▃▂▁` | 16.4 t/s | 17.4 t/s | 19.5 t/s |
| wired | `▇██▆▂▁▁` | 12.0 GB | 12.1 GB | 12.2 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 00:01 | T0 | done | 6m05s | 9 | 13.5K  27% | 19.5 | 12.2 GB |
| 02 | 00:07 | T1 | done | 6m49s | 17 | 18.7K  38% | 17.9 | 12.2 GB |
| 03 | 00:14 | T2 | done | 9m24s | 18 (1✗) | 19.1K  38% | 16.9 | 12.2 GB |
| 04 | 00:23 | T3 | done | 7m09s | 16 | 17.3K  35% | 17.1 | 12.2 GB |
| 05 | 00:30 | T4 | done | 14m59s | 23 | 29.3K  59% | 17.2 | 12.0 GB |
| 06 | 00:45 | T5 | done | 10m25s | 16 | 23.1K  47% | 16.8 | 12.0 GB |
| 07 | 00:56 | T6 | done | 2m52s | 11 | 10.6K  21% | 16.4 | 12.0 GB |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 7; 7/7 tasks done |
| time | 43 min writing, 14 min reading prompts, 0 min running tools |
| start-up | 18s per session until the first answer |
| speed | 17.8 tokens/s while writing; by context: 18.1 at 0–16K, 17.4 at 16–24K, 17.9 at 24–32K |
| tokens | 45.8K written, 68.2K read and 1.3M from the cache |
| context | at most 29.3K of 48K; full in 0 sessions |
| thinking | 90% of the text outside tool calls; the reasoning budget cut off 3 of 95 steps, the output limit 0 |
| tool calls | 110, 1 failed |
| memory | wired at most 12.2 GB, available at least 0.9 GB, swap +0.0 GB (at most 0.5 GB), model server 1.9 GB, worst pressure warn |

## Files

- changed by the agent: parson.c, parson.h, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
