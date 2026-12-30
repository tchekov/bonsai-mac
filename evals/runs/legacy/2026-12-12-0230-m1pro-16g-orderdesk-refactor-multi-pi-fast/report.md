# orderdesk-refactor · bonsai Q2_0 · fast

**69 of 71 hidden tests passed after 3.8 h.** The agent said it was finished.

- run: `2026-12-12-0230-m1pro-16g-orderdesk-refactor-multi-pi-fast`, from suite `16g-all`
- model: Ternary Bonsai 2.5 27B · Q2_0, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `orderdesk-refactor` v1.0, from source @ `9080650`
- versions: bonsai 0.5.1, pi 1.8.0, Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Ran 180 tests in 0.011s |
| hidden shop tests | **fail** (exit 1) | shop tests: 69 passed, 2 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `▅▂▄▅▅▅▄▇▅█▃` | 8m00s | 20m38s | 38m51s |
| peak ctx | `▄▁▂▄▄▄▄▇▄█▃` | 15.2K | 24.3K | 35.8K |
| speed | `▆█▆▅▅▄▅▁▄▁▆` | 7.9 t/s | 8.2 t/s | 8.5 t/s |
| wired | `▂▃▃▅█▃▅▃▃▃▁` | 12.5 GB | 12.6 GB | 12.8 GB |
| swap | `▁▁▁▁▁▁▁█▁▁▁` | +0.0 GB | +0.0 GB | +0.1 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 02:30 | T0 | done | 20m35s | 12 | 23.5K  47% | 8.3 | 12.6 GB |
| 02 | 02:51 | T1 | done | 8m00s | 14 | 15.2K  30% | 8.5 | 12.6 GB |
| 03 | 02:59 | T2 | done | 13m57s | 13 | 19.4K  39% | 8.3 | 12.6 GB |
| 04 | 03:13 | T3 | done | 20m11s | 15 | 23.5K  47% | 8.2 | 12.7 GB |
| 05 | 03:33 | T4 | done | 19m47s | 15 (1✗) | 23.7K  48% | 8.2 | 12.8 GB |
| 06 | 03:53 | T5 | done | 21m19s | 16 | 25.2K  51% | 8.2 | 12.6 GB |
| 07 | 04:14 | T6 | done | 15m52s | 13 (1✗) | 22.9K  46% | 8.2 | 12.7 GB |
| 08 | 04:30 | T7 | done | 34m33s | 16 | 33.2K  67% | 7.9 | 12.6 GB |
| 09 | 05:04 | T8 | done | 22m45s | 14 | 25.4K  51% | 8.1 | 12.6 GB |
| 10 | 05:27 | T9 | done | 38m51s | 20 (1✗) | 35.8K  72% | 7.9 | 12.6 GB |
| 11 | 06:06 | T10 | done | 11m04s | 13 (1✗) | 20.1K  40% | 8.3 | 12.5 GB |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 11; 11/11 tasks done |
| time | 2.9 h writing, 51 min reading prompts, 0 min running tools |
| start-up | 30s per session until the first answer |
| speed | 8.0 tokens/s while writing; by context: 8.5 at 0–16K, 8.1 at 16–24K, 7.7 at 24–32K, 7.5 at 32–40K |
| tokens | 84.6K written, 174.8K read and 2.0M from the cache |
| context | at most 35.8K of 48K; full in 0 sessions |
| thinking | 91% of the text outside tool calls; the reasoning budget cut off 10 of 119 steps, the output limit 0 |
| tool calls | 161, 4 failed |
| memory | wired at most 12.8 GB, available at least 0.6 GB, swap +0.1 GB (at most 1.4 GB), model server 4.3 GB, worst pressure warn |

## Files

- changed by the agent: orderdesk.py, shop/__init__.py, shop/catalog.py, shop/errors.py, shop/inventory.py, shop/orders.py, shop/pricing.py, shop/storage.py, tests/test_catalog.py, tests/test_errors.py, tests/test_inventory.py, tests/test_orders.py, tests/test_pricing.py, tests/test_storage.py
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
