# 2026-12-21-0505-m1pro-16g-orderdesk-refactor-single-pi-qwen-35b-long

- problem: `orderdesk-refactor` (single-session)
- model: Qwen4 35B-A3B · UD-IQ2_XXS (`qwen-35b`), profile `long` (96K, q4_0 KV, variant high)
- harness: pi
- source: source @ `9080650`
- status: **complete**, 42m54s wall clock
- bonsai 0.7.1, pi 1.8.0, Apple M1 Pro · 16 GB

## Checks

| check | result | summary |
|---|---|---|
| make test | pass | Ran 62 tests in 0.004s |
| hidden shop tests | pass | shop tests: 71 passed, 0 failed |

## Numbers

- sessions: 1 (0 failed); tasks done: n/a
- tool calls: 61 (1 errors)
- tokens processed: 19,780 in (+1,649,406 from cache), 45,152 out; peak context 60,623
- compactions: 0
- session start-up (until the first answer, mostly prefill of the agent's prompt): 40s in total, 40s per session
- generation speed: 19.2 tokens/s on average
- model time: 38 min generating (45,152 tokens at 19.7 t/s), 4 min reading prompts (19,780 tokens) over 51 requests; tools ran 0 min
- generation speed by context (t/s): 0–16K 20.9, 16–24K 20.1, 24–32K 19.5, 32–40K 18.6, 40–48K 20.3, 48–64K 19.1
- thinking: 91% of the generated text was reasoning; 4 of 51 steps hit the reasoning budget, 0 stopped at the output limit
- memory: wired peak 10.4 GB, available at least 1.4 GB, swap +0.0 GB (peak 0.1 GB in use), model server footprint 1.5 GB, worst pressure normal
- power (the whole Mac): peak 34 W, average 31 W, 22 Wh
- files changed: orderdesk.py, shop/__init__.py, shop/catalog.py, shop/errors.py, shop/inventory.py, shop/orders.py, shop/pricing.py, shop/storage.py, tests/test_catalog.py, tests/test_errors.py, tests/test_inventory.py, tests/test_orders.py, tests/test_pricing.py, tests/test_storage.py

Artifacts: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`.
Interpretation: `bonsai eval analyze` writes `analysis.md`.
