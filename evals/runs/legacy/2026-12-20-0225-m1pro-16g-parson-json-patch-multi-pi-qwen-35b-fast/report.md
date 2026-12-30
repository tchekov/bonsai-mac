# parson-json-patch · qwen-35b UD-IQ2_XXS · fast

**123 of 124 hidden tests passed after 5.7 h.** The agent said it was finished.

> ⚠ The agent changed files outside the allowed ones: test_asan.

- run: `2026-12-20-0225-m1pro-16g-parson-json-patch-multi-pi-qwen-35b-fast`, from suite `16g-repeats`
- model: Qwen4 35B-A3B · UD-IQ2_XXS, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `parson-json-patch` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.7.0, pi 1.8.0, llama-server 13368 (7b923e60a), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 846 |
| hidden patch tests | **fail** (exit 1) | patch tests: 123 passed, 1 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `▃▃▂▃▆▇▄▃▄▄▄▃▇▆█▆▄▂` | 4m05s | 18m51s | 40m06s |
| peak ctx | `▃▄▁▂▆▆▅▅▆▅▆▄▆▇█▆▅▁` | 14.8K | 29.4K | 40.9K |
| speed | `▅▆█▆▅▄▄▆▆▄▅█▆▅▄▄▃▁` | 13.2 t/s | 16.1 t/s | 18.4 t/s |
| wired | `▂▂▁▄▂▇▅▅▁▇▁▂▂▂▃▂██` | 11.8 GB | 11.9 GB | 11.9 GB |
| swap | `▂▄▁▁▁▇█▁▁▁▁▁▁▁▁▁▁▁` | +0.0 GB | +0.0 GB | +0.1 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 02:25 | T0 | done | 12m55s | 20 (2✗) | 22.7K  46% | 15.9 | 11.9 GB |
| 02 | 02:38 | T1 | done | 11m52s | 20 (1✗) | 27.0K  54% | 16.8 | 11.9 GB |
| 03 | 02:50 | T2 | done | 5m50s | 13 (1✗) | 14.8K  30% | 18.4 | 11.8 GB |
| 04 | 02:56 | T3 | done | 9m11s | 16 | 19.5K  39% | 17.1 | 11.9 GB |
| 05 | 03:05 | T4 | done | 28m16s | 32 (1✗) | 34.5K  70% | 15.8 | 11.9 GB |
| 06 | 03:33 | T5 | done | 31m51s | 50 (1✗) | 34.9K  70% | 15.5 | 11.9 GB |
| 07 | 04:05 | T6 | done | 16m38s | 19 | 30.5K  62% | 15.5 | 11.9 GB |
| 08 | 04:22 | T7 | done | 12m00s | 17 | 28.3K  57% | 16.6 | 11.9 GB |
| 09 | 04:34 | T8 | done | 17m15s | 21 | 33.2K  67% | 16.5 | 11.8 GB |
| 10 | 04:51 | T9 | done | 16m30s | 31 (1✗) | 30.5K  62% | 15.5 | 11.9 GB |
| 11 | 05:07 | T10 | done | 15m26s | 30 | 32.0K  65% | 16.1 | 11.8 GB |
| 12 | 05:23 | T11 | done | 12m57s | 19 | 27.7K  56% | 18.1 | 11.9 GB |
| 13 | 05:36 | T12 | continues | 32m13s | 20 | 34.6K  70% | 17.2 | 11.9 GB |
| 14 | 06:08 | T12 | done | 31m27s | 38 (2✗) | 38.1K  77% | 16.4 | 11.9 GB |
| 15 | 06:39 | T13 | continues | 40m06s | 40 (1✗) | 40.9K  83% | 15.1 | 11.9 GB |
| 16 | 07:20 | T13 | continues | 26m24s | 25 (1✗) | 34.8K  70% | 15.4 | 11.9 GB |
| 17 | 07:46 | T13 | done | 14m28s | 18 | 29.7K  60% | 14.8 | 11.9 GB |
| 18 | 08:00 | T14 | done | 4m05s | 8 | 15.0K  30% | 13.2 | 11.9 GB |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 18; 15/15 tasks done |
| time | 3.6 h writing, 1.9 h reading prompts, 0 min running tools |
| start-up | 52s per session until the first answer |
| speed | 16.3 tokens/s while writing; by context: 16.6 at 0–16K, 16.8 at 16–24K, 15.9 at 24–32K, 16.4 at 32–40K, 13.7 at 40–48K |
| tokens | 208.5K written, 536.4K read and 8.3M from the cache |
| context | at most 40.9K of 48K; full in 0 sessions |
| thinking | 93% of the text outside tool calls; the reasoning budget cut off 15 of 400 steps, the output limit 0 |
| tool calls | 437, 11 failed |
| memory | wired at most 11.9 GB, available at least 0.7 GB, swap +0.1 GB (at most 0.2 GB), model server 2.0 GB, worst pressure warn |
| power, whole Mac | peak 39 W, average 28 W, 156 Wh |

## Files

- changed by the agent: parson.c, parson.h, test_asan, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
