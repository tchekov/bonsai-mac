# parson-json-pointer · qwen-35b UD-IQ2_XXS · fast

**43 of 44 hidden tests passed after 53 min.** The agent said it was finished.

- run: `2026-12-16-2353-m1pro-16g-parson-json-pointer-multi-pi-qwen-35b-fast`, from suite `16g-defaults`
- model: Qwen4 35B-A3B · UD-IQ2_XXS, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `parson-json-pointer` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.6.0, pi 1.8.0, llama-server 13368 (7b923e60a), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 482 |
| hidden pointer tests | **fail** (exit 1) | pointer tests: 43 passed, 1 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `▆█▅▇██` | 5m38s | 8m50s | 10m43s |
| peak ctx | `▂▇▁▅▆█` | 13.3K | 18.8K | 23.6K |
| speed | `▄▅▁▆▂█` | 15.4 t/s | 16.5 t/s | 17.6 t/s |
| wired | `█▇▆▃▁▁` | 12.0 GB | 12.1 GB | 12.2 GB |
| swap | `▁▁█▁▁▁` | +0.0 GB | +0.0 GB | +0.1 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | Wed 23:53 | T0 | done | 7m16s | 11 (1✗) | 14.2K  28% | 16.5 | 12.2 GB |
| 02 | Thu 00:01 | T1 | done | 10m43s | 24 (1✗) | 22.4K  45% | 16.8 | 12.2 GB |
| 03 | Thu 00:11 | T2 | done | 5m38s | 10 | 13.3K  26% | 15.4 | 12.2 GB |
| 04 | Thu 00:17 | T3 | done | 9m04s | 17 | 18.5K  37% | 17.1 | 12.0 GB |
| 05 | Thu 00:26 | T4 | done | 10m00s | 20 | 20.5K  41% | 15.6 | 12.0 GB |
| 06 | Thu 00:36 | T5 | done | 10m17s | 15 | 23.6K  47% | 17.6 | 12.0 GB |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 6; 6/6 tasks done |
| time | 35 min writing, 18 min reading prompts, 0 min running tools |
| start-up | 54s per session until the first answer |
| speed | 16.9 tokens/s while writing; by context: 16.6 at 0–16K, 17.2 at 16–24K |
| tokens | 35.4K written, 79.3K read and 1.1M from the cache |
| context | at most 23.6K of 48K; full in 0 sessions |
| thinking | 91% of the text outside tool calls; the reasoning budget cut off 1 of 90 steps, the output limit 0 |
| tool calls | 97, 2 failed |
| memory | wired at most 12.2 GB, available at least 0.7 GB, swap +0.1 GB (at most 0.3 GB), model server 1.9 GB, worst pressure warn |

## Files

- changed by the agent: parson.c, parson.h, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
