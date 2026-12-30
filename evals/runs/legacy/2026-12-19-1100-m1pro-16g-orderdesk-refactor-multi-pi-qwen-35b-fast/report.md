# orderdesk-refactor · qwen-35b UD-IQ2_XXS · fast

**71 of 71 hidden tests passed after 1.7 h.** The agent said it was finished.

- run: `2026-12-19-1100-m1pro-16g-orderdesk-refactor-multi-pi-qwen-35b-fast`, from suite `16g-repeats`
- model: Qwen4 35B-A3B · UD-IQ2_XXS, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `orderdesk-refactor` v1.0, from source @ `9080650`
- versions: bonsai 0.6.0, pi 1.8.0, llama-server 13368 (7b923e60a), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Ran 128 tests in 0.009s |
| hidden shop tests | pass | shop tests: 71 passed, 0 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `▆▄▃▄▆█▄▅▄▅▆▄▅█▄` | 3m56s | 6m56s | 12m19s |
| peak ctx | `▄▁▁▂▄▅▂▃▂▃▅▃▄█▂` | 14.7K | 20.1K | 32.3K |
| speed | `████▄▄▁▇▆▅█▄▄▆▄` | 15.7 t/s | 18.5 t/s | 20.0 t/s |
| wired | `▃▁▁▁▆▂▁█▂▂▅▂▁▆▁` | 11.7 GB | 11.9 GB | 12.3 GB |
| swap | `▁▁▁▁▁▁▁█▁▁▁▁▁▁▁` | +0.0 GB | +0.0 GB | +0.2 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired | swap |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 11:00 | T0 | done | 9m37s | 10 | 21.1K  42% | 19.7 | 11.9 GB |  |
| 02 | 11:10 | T1 | done | 4m27s | 12 (1✗) | 14.9K  30% | 19.9 | 11.7 GB |  |
| 03 | 11:14 | T2 | done | 3m56s | 10 | 14.7K  29% | 19.8 | 11.8 GB |  |
| 04 | 11:18 | T3 | done | 5m13s | 14 | 17.4K  35% | 20.0 | 11.7 GB |  |
| 05 | 11:23 | T4 | done | 8m27s | 13 | 21.8K  44% | 17.6 | 12.2 GB |  |
| 06 | 11:32 | T5 | done | 11m59s | 15 | 25.0K  50% | 17.6 | 11.8 GB |  |
| 07 | 11:44 | T6 | done | 4m46s | 9 | 16.2K  33% | 15.7 | 11.8 GB |  |
| 08 | 11:49 | T7 | done | 6m16s | 11 | 18.9K  38% | 19.2 | 12.3 GB | +0.2 |
| 09 | 11:55 | T8 | done | 5m11s | 9 | 18.1K  36% | 18.5 | 11.8 GB |  |
| 10 | 12:00 | T9 | done | 6m24s | 13 | 20.6K  41% | 18.3 | 11.8 GB |  |
| 11 | 12:06 | T10 | done | 8m30s | 14 | 24.6K  50% | 19.9 | 12.1 GB |  |
| 12 | 12:15 | T11 | done | 5m06s | 12 | 18.6K  37% | 17.6 | 11.8 GB |  |
| 13 | 12:20 | T12 | done | 7m01s | 13 | 21.2K  43% | 17.8 | 11.8 GB |  |
| 14 | 12:27 | T13 | done | 12m19s | 18 | 32.3K  65% | 18.6 | 12.2 GB |  |
| 15 | 12:39 | T14 | done | 4m46s | 9 | 16.4K  33% | 17.8 | 11.7 GB |  |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 15; 15/15 tasks done |
| time | 59 min writing, 45 min reading prompts, 0 min running tools |
| start-up | 45s per session until the first answer |
| speed | 18.3 tokens/s while writing; by context: 18.2 at 0–16K, 18.3 at 16–24K, 18.5 at 24–32K, 17.8 at 32–40K |
| tokens | 64.4K written, 237.7K read and 2.3M from the cache |
| context | at most 32.3K of 48K; full in 0 sessions |
| thinking | 87% of the text outside tool calls; the reasoning budget cut off 1 of 152 steps, the output limit 0 |
| tool calls | 182, 1 failed |
| memory | wired at most 12.3 GB, available at least 0.6 GB, swap +0.2 GB (at most 0.2 GB), model server 1.9 GB, worst pressure warn |
| power, whole Mac | peak 35 W, average 28 W, 47 Wh |

## Files

- changed by the agent: orderdesk.py, shop/__init__.py, shop/catalog.py, shop/errors.py, shop/inventory.py, shop/orders.py, shop/pricing.py, shop/storage.py, tests/test_catalog.py, tests/test_errors.py, tests/test_inventory.py, tests/test_orders.py, tests/test_pricing.py, tests/test_storage.py
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
