# orderdesk-refactor · qwen-35b UD-IQ2_XXS · fast

**71 of 71 hidden tests passed after 2.4 h.** The agent said it was finished.

- run: `2026-12-19-2359-m1pro-16g-orderdesk-refactor-multi-pi-qwen-35b-fast`, from suite `16g-repeats`
- model: Qwen4 35B-A3B · UD-IQ2_XXS, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `orderdesk-refactor` v1.0, from source @ `9080650`
- versions: bonsai 0.7.0, pi 1.8.0, llama-server 13368 (7b923e60a), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Ran 131 tests in 0.009s |
| hidden shop tests | pass | shop tests: 71 passed, 0 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `█▃▄▃▃▃▆▅▄▄▄▄▄▄▄▅▇▅▅` | 4m22s | 7m41s | 15m21s |
| peak ctx | `▇▁▂▂▂▁▆▃▃▃▃▃▃▃▃▄█▆▃` | 15.4K | 20.9K | 30.9K |
| speed | `▇▆▂▆█▅▂▁▅▁▂▁▃▁▂▄▂▄▃` | 15.8 t/s | 17.1 t/s | 19.5 t/s |
| wired | `▃▂█▂▂▂▇▂▂▂▁▁▁▁▁▁▂▁▁` | 11.8 GB | 11.9 GB | 12.3 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | Sat 23:59 | T0 | done | 15m21s | 17 (2✗) | 28.9K  58% | 19.0 | 12.0 GB |
| 02 | Sun 00:14 | T1 | done | 4m22s | 15 (2✗) | 15.4K  31% | 18.2 | 11.9 GB |
| 03 | Sun 00:19 | T2 | done | 5m50s | 11 | 17.2K  35% | 16.3 | 12.3 GB |
| 04 | Sun 00:24 | T3 | done | 5m27s | 11 | 17.5K  35% | 18.3 | 11.9 GB |
| 05 | Sun 00:30 | T4 | done | 5m18s | 12 | 17.6K  35% | 19.5 | 11.9 GB |
| 06 | Sun 00:35 | T5 | done | 4m56s | 10 | 16.3K  33% | 18.1 | 11.9 GB |
| 07 | Sun 00:40 | T6 | done | 11m24s | 16 | 26.0K  52% | 16.5 | 12.2 GB |
| 08 | Sun 00:51 | T7 | done | 7m48s | 15 | 20.2K  41% | 15.8 | 11.9 GB |
| 09 | Sun 00:59 | T8 | done | 6m33s | 12 | 19.7K  40% | 17.6 | 11.9 GB |
| 10 | Sun 01:06 | T9 | done | 6m20s | 12 | 19.2K  39% | 15.9 | 11.9 GB |
| 11 | Sun 01:12 | T10 | done | 6m11s | 9 | 19.4K  39% | 16.4 | 11.8 GB |
| 12 | Sun 01:18 | T11 | done | 6m59s | 15 | 20.4K  41% | 16.0 | 11.8 GB |
| 13 | Sun 01:25 | T12 | done | 6m37s | 11 | 20.2K  41% | 16.6 | 11.8 GB |
| 14 | Sun 01:32 | T13 | done | 6m44s | 10 | 19.4K  39% | 15.9 | 11.8 GB |
| 15 | Sun 01:39 | T14 | done | 6m24s | 13 | 20.7K  42% | 16.5 | 11.9 GB |
| 16 | Sun 01:45 | T15 | done | 8m14s | 14 | 22.2K  45% | 17.1 | 11.8 GB |
| 17 | Sun 01:53 | T16 | done | 13m43s | 15 | 30.9K  62% | 16.5 | 11.9 GB |
| 18 | Sun 02:07 | T17 | done | 9m01s | 16 (1✗) | 26.4K  53% | 17.4 | 11.8 GB |
| 19 | Sun 02:16 | T18 | done | 8m41s | 18 (1✗) | 19.7K  40% | 16.9 | 11.8 GB |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 19; 19/19 tasks done |
| time | 1.3 h writing, 1.1 h reading prompts, 0 min running tools |
| start-up | 50s per session until the first answer |
| speed | 17.2 tokens/s while writing; by context: 17.6 at 0–16K, 17.0 at 16–24K, 17.3 at 24–32K |
| tokens | 82.9K written, 319.8K read and 3.2M from the cache |
| context | at most 30.9K of 48K; full in 0 sessions |
| thinking | 85% of the text outside tool calls; the reasoning budget cut off 4 of 213 steps, the output limit 0 |
| tool calls | 252, 6 failed |
| memory | wired at most 12.3 GB, available at least 0.7 GB, swap +0.0 GB (at most 0.3 GB), model server 1.9 GB, worst pressure warn |
| power, whole Mac | peak 36 W, average 26 W, 63 Wh |

## Files

- changed by the agent: orderdesk.py, shop/__init__.py, shop/catalog.py, shop/errors.py, shop/inventory.py, shop/orders.py, shop/pricing.py, shop/storage.py, tests/test_catalog.py, tests/test_errors.py, tests/test_inventory.py, tests/test_orders.py, tests/test_pricing.py, tests/test_storage.py
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
