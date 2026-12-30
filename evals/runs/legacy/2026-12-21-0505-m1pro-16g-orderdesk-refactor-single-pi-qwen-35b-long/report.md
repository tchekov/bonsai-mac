# orderdesk-refactor · qwen-35b UD-IQ2_XXS · long

**71 of 71 hidden tests passed after 43 min.** The agent said it was finished.

- run: `2026-12-21-0505-m1pro-16g-orderdesk-refactor-single-pi-qwen-35b-long`, from suite `16g-repeats`
- model: Qwen4 35B-A3B · UD-IQ2_XXS, profile `long` (96K window, q4_0 KV cache, effort high)
- mode: one session (`single`), ends at a full context
- problem: `orderdesk-refactor` v1.0, from source @ `9080650`
- versions: bonsai 0.7.1, pi 1.8.0, llama-server 13368 (7b923e60a), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Ran 62 tests in 0.004s |
| hidden shop tests | pass | shop tests: 71 passed, 0 failed |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 1 |
| time | 38 min writing, 4 min reading prompts, 0 min running tools |
| start-up | 40s per session until the first answer |
| speed | 19.7 tokens/s while writing; by context: 20.9 at 0–16K, 20.1 at 16–24K, 19.5 at 24–32K, 18.6 at 32–40K, 20.3 at 40–48K, 19.1 at 48–64K |
| tokens | 45.2K written, 19.8K read and 1.6M from the cache |
| context | at most 60.6K of 96K |
| thinking | 91% of the text outside tool calls; the reasoning budget cut off 4 of 51 steps, the output limit 0 |
| tool calls | 61, 1 failed |
| memory | wired at most 10.4 GB, available at least 1.4 GB, swap +0.0 GB (at most 0.1 GB), model server 1.5 GB, worst pressure normal |
| power, whole Mac | peak 34 W, average 31 W, 22 Wh |

## Files

- changed by the agent: orderdesk.py, shop/__init__.py, shop/catalog.py, shop/errors.py, shop/inventory.py, shop/orders.py, shop/pricing.py, shop/storage.py, tests/test_catalog.py, tests/test_errors.py, tests/test_inventory.py, tests/test_orders.py, tests/test_pricing.py, tests/test_storage.py
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
