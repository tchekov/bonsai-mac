# orderdesk-refactor · qwen-35b UD-IQ2_XXS · fast

**53 of 71 hidden tests passed after 2.7 h.** The agent said it was finished.

- run: `2026-12-19-0733-m1pro-16g-orderdesk-refactor-multi-pi-qwen-35b-fast`, from suite `16g-hard`
- model: Qwen4 35B-A3B · UD-IQ2_XXS, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `orderdesk-refactor` v1.0, from source @ `9080650`
- versions: bonsai 0.6.0, pi 1.8.0, llama-server 13368 (7b923e60a), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Ran 124 tests in 0.010s |
| hidden shop tests | **fail** (exit 1) | shop tests: 53 passed, 18 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `▄▂▂▂▃▃▃▂▃▂▄▃▂▃█▇▄▃` | 3m23s | 9m07s | 26m58s |
| peak ctx | `▃▁▂▂▂▃▂▂▂▂▅▃▂▄██▅▃` | 11.9K | 19.9K | 36.2K |
| speed | `▄▇▄▅▂▂▃▅▁▃▄██▅▆▆▆▅` | 14.6 t/s | 16.9 t/s | 18.9 t/s |
| wired | `▁▁▁▁▃▁▂▁▁▁▇█▂▃█▃▄▂` | 11.8 GB | 11.9 GB | 12.3 GB |
| swap | `▁▁▁▁▁▁▁▁▁▁█▁▁▁▁▁▁▁` | +0.0 GB | +0.0 GB | +0.1 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired | swap |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 07:33 | T0 | done | 9m50s | 10 | 19.6K  39% | 16.6 | 11.8 GB |  |
| 02 | 07:43 | T1 | done | 3m23s | 8 | 11.9K  24% | 18.6 | 11.8 GB |  |
| 03 | 07:46 | T2 | done | 5m07s | 12 (2✗) | 14.2K  28% | 16.6 | 11.8 GB |  |
| 04 | 07:52 | T3 | done | 5m23s | 13 | 14.5K  29% | 17.2 | 11.8 GB |  |
| 05 | 07:57 | T4 | done | 6m46s | 10 | 16.9K  34% | 15.2 | 11.9 GB |  |
| 06 | 08:04 | T5 | done | 7m26s | 12 | 18.7K  37% | 15.3 | 11.8 GB |  |
| 07 | 08:11 | T6 | done | 9m07s | 16 | 16.5K  33% | 16.1 | 11.9 GB |  |
| 08 | 08:20 | T7 | done | 5m07s | 11 | 15.5K  31% | 16.9 | 11.8 GB |  |
| 09 | 08:25 | T8 | done | 6m35s | 10 | 16.9K  34% | 14.6 | 11.8 GB |  |
| 10 | 08:32 | T9 | done | 4m48s | 9 | 15.1K  30% | 15.7 | 11.8 GB |  |
| 11 | 08:37 | T10 | done | 11m42s | 22 | 24.7K  50% | 16.2 | 12.2 GB | +0.1 |
| 12 | 08:49 | T11 | done | 6m31s | 9 | 19.9K  40% | 18.9 | 12.3 GB |  |
| 13 | 08:55 | T12 | done | 4m21s | 9 | 16.4K  33% | 18.9 | 11.9 GB |  |
| 14 | 08:59 | T13 | done | 8m45s | 16 | 21.5K  43% | 17.3 | 11.9 GB |  |
| 15 | 09:08 | T14 | done | 26m58s | 25 | 34.5K  70% | 17.4 | 12.2 GB |  |
| 16 | 09:35 | T15 | done | 23m58s | 18 (1✗) | 36.2K  73% | 17.7 | 11.9 GB |  |
| 17 | 09:59 | T16 | done | 11m03s | 22 | 25.7K  52% | 17.6 | 12.0 GB |  |
| 18 | 10:10 | T17 | done | 7m18s | 14 (3✗) | 19.4K  39% | 16.8 | 11.9 GB |  |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 18; 18/18 tasks done |
| time | 1.6 h writing, 1.1 h reading prompts, 0 min running tools |
| start-up | 53s per session until the first answer |
| speed | 17.1 tokens/s while writing; by context: 16.4 at 0–16K, 17.1 at 16–24K, 17.9 at 24–32K, 17.6 at 32–40K |
| tokens | 98.5K written, 323.7K read and 3.1M from the cache |
| context | at most 36.2K of 48K; full in 0 sessions |
| thinking | 91% of the text outside tool calls; the reasoning budget cut off 9 of 215 steps, the output limit 0 |
| tool calls | 246, 6 failed |
| memory | wired at most 12.3 GB, available at least 0.7 GB, swap +0.1 GB (at most 0.3 GB), model server 1.9 GB, worst pressure warn |
| power, whole Mac | peak 36 W, average 26 W, 71 Wh |

## Files

- changed by the agent: orderdesk.py, shop/__init__.py, shop/catalog.py, shop/errors.py, shop/inventory.py, shop/orders.py, shop/pricing.py, shop/storage.py, tests/test_catalog.py, tests/test_errors.py, tests/test_inventory.py, tests/test_orders.py, tests/test_pricing.py, tests/test_storage.py
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
