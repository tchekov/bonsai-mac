# orderdesk-refactor · bonsai PTQ1_0 · fast

**71 of 71 hidden tests passed after 2.8 h.** The agent said it was finished.

- run: `2026-12-19-0039-m1pro-16g-orderdesk-refactor-multi-pi-bonsai-fast`, from suite `16g-hard`
- model: Ternary Bonsai 2.5 27B · PTQ1_0, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `orderdesk-refactor` v1.0, from source @ `9080650`
- versions: bonsai 0.6.0, pi 1.8.0, llama-server prismml 12368 (cefef7c9d), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Ran 141 tests in 0.011s |
| hidden shop tests | pass | shop tests: 71 passed, 0 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `▄▃▄▄▄▃▆▄█` | 9m55s | 18m26s | 40m12s |
| peak ctx | `▃▁▃▄▂▁▆▃█` | 18.3K | 25.2K | 37.4K |
| speed | `▇█▆▄▆▇▁▅▂` | 11.8 t/s | 12.5 t/s | 13.0 t/s |
| wired | `▄▁▄██▂▁▁█` | 10.7 GB | 10.7 GB | 10.8 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 00:39 | T0 | done | 18m16s | 12 | 22.6K  45% | 12.8 | 10.7 GB |
| 02 | 00:57 | T1 | done | 9m55s | 16 | 18.3K  37% | 13.0 | 10.7 GB |
| 03 | 01:07 | T2 | done | 14m42s | 17 | 23.6K  48% | 12.7 | 10.7 GB |
| 04 | 01:22 | T3 | done | 14m48s | 17 | 25.5K  51% | 12.4 | 10.8 GB |
| 05 | 01:37 | T4 | done | 15m31s | 14 | 22.3K  45% | 12.7 | 10.8 GB |
| 06 | 01:52 | T5 | done | 10m18s | 16 | 19.5K  39% | 12.8 | 10.7 GB |
| 07 | 02:03 | T6 | done | 26m51s | 26 | 33.1K  67% | 11.8 | 10.7 GB |
| 08 | 02:30 | T7 | done | 15m19s | 14 | 24.5K  49% | 12.4 | 10.7 GB |
| 09 | 02:45 | T8 | done | 40m12s | 22 (1✗) | 37.4K  76% | 12.0 | 10.8 GB |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 9; 9/9 tasks done |
| time | 1.9 h writing, 52 min reading prompts, 0 min running tools |
| start-up | 24s per session until the first answer |
| speed | 12.2 tokens/s while writing; by context: 13.2 at 0–16K, 12.4 at 16–24K, 11.7 at 24–32K, 10.9 at 32–40K |
| tokens | 82.8K written, 151.3K read and 2.1M from the cache |
| context | at most 37.4K of 48K; full in 0 sessions |
| thinking | 93% of the text outside tool calls; the reasoning budget cut off 14 of 117 steps, the output limit 0 |
| tool calls | 154, 1 failed |
| memory | wired at most 10.8 GB, available at least 1.4 GB, swap +0.0 GB (at most 0.1 GB), model server 4.3 GB, worst pressure normal |
| power, whole Mac | peak 45 W, average 41 W, 112 Wh |

## Files

- changed by the agent: orderdesk.py, shop/__init__.py, shop/catalog.py, shop/errors.py, shop/inventory.py, shop/orders.py, shop/pricing.py, shop/storage.py, tests/test_catalog.py, tests/test_inventory.py, tests/test_orders.py, tests/test_pricing.py, tests/test_storage.py
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
