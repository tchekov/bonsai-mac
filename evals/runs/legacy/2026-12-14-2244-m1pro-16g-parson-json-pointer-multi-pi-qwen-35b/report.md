# parson-json-pointer · qwen-35b UD-IQ2_XXS · qwen-35b

**Failed: hidden pointer tests after 26 min.** It was interrupted.

- run: `2026-12-14-2244-m1pro-16g-parson-json-pointer-multi-pi-qwen-35b`, from suite `16g-new-models`
- model: Qwen4 35B-A3B · UD-IQ2_XXS, profile `qwen-35b` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `parson-json-pointer` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.6.0, pi 1.8.0, llama-server 12977 (1579b0254), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 366 |
| hidden pointer tests | **fail** (exit 1) | FAIL: pointer tests do not link (missing or misdeclared API?) |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `▆█▂` | 1m38s | 8m28s | 13m28s |
| peak ctx | `▇█▁` | 9.3K | 20.0K | 26.0K |
| speed | `▂▁█` | 18.8 t/s | 19.4 t/s | 20.6 t/s |
| wired | `█▁▄` | 12.2 GB | 12.6 GB | 13.0 GB |
| swap | `█▁▁` | +0.0 GB | +0.2 GB | +0.5 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired | swap |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 22:45 | T0 | done | 10m18s | 18 | 24.7K  50% | 19.0 | 13.0 GB | +0.5 |
| 02 | 22:55 | T1 | done | 13m28s | 25 (2✗) | 26.0K  52% | 18.8 | 12.2 GB |  |
| 03 | 23:08 | T2 | interrupted | 1m38s | 7 | 9.3K  18% | 20.6 | 12.6 GB |  |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 3; 2/5 tasks done |
| time | 19 min writing, 6 min reading prompts, 0 min running tools |
| start-up | 23s per session until the first answer |
| speed | 18.8 tokens/s while writing; by context: 19.5 at 0–16K, 18.4 at 16–24K, 19.9 at 24–32K |
| tokens | 21.8K written, 32.5K read and 579.4K from the cache |
| context | at most 26.0K of 48K; full in 0 sessions |
| thinking | 95% of the text outside tool calls; the reasoning budget cut off 3 of 39 steps, the output limit 0 |
| tool calls | 50, 2 failed |
| memory | wired at most 13.0 GB, available at least 0.5 GB, swap +0.5 GB (at most 1.1 GB), model server 1.9 GB, worst pressure warn |

## Files

- changed by the agent: parson.c, parson.h, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
