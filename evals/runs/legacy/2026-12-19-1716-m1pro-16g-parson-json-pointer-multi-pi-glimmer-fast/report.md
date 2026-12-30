# parson-json-pointer · glimmer UD-IQ2_XXS · fast

**Failed: hidden pointer tests after 34 min.** It was interrupted.

- run: `2026-12-19-1716-m1pro-16g-parson-json-pointer-multi-pi-glimmer-fast`
- model: Muse Glimmer 1.5 30B · UD-IQ2_XXS, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `parson-json-pointer` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.7.0, pi 1.8.0, llama-server 13368 (7b923e60a), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 375 |
| hidden pointer tests | **fail** (exit 1) | FAIL: pointer tests do not link (missing or misdeclared API?) |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `█▇▁` | 9s | 11m25s | 19m01s |
| peak ctx | `█▁·` | 20.1K | 21.4K | 22.7K |
| speed | `▁█·` | 6.6 t/s | 6.8 t/s | 7.0 t/s |
| wired | `▁█▁` | 12.4 GB | 12.4 GB | 12.4 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 17:16 | T0 | done | 19m01s | 14 | 22.7K  46% | 6.6 | 12.4 GB |
| 02 | 17:35 | T1 | done | 15m04s | 21 | 20.1K  40% | 7.0 | 12.4 GB |
| 03 | 17:50 | T2 | interrupted | 9s | 0 | 0 |  | 12.4 GB |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 3; 2/7 tasks done |
| time | 24 min writing, 10 min reading prompts, 0 min running tools |
| start-up | 1m11s per session until the first answer |
| speed | 6.5 tokens/s while writing; by context: 6.6 at 0–16K, 6.4 at 16–24K |
| tokens | 9.2K written, 33.8K read and 314.9K from the cache |
| context | at most 22.7K of 48K; full in 0 sessions |
| thinking | 90% of the text outside tool calls; the reasoning budget cut off 0 of 23 steps, the output limit 0 |
| tool calls | 35, 0 failed |
| memory | wired at most 12.4 GB, available at least 1.0 GB, swap +0.0 GB (at most 0.7 GB), model server 1.4 GB, worst pressure normal |
| power, whole Mac | peak 42 W, average 41 W, 23 Wh |

## Files

- changed by the agent: parson.c, parson.h, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
