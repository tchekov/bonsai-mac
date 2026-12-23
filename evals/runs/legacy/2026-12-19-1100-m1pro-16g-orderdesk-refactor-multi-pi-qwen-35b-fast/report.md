# 2026-12-19-1100-m1pro-16g-orderdesk-refactor-multi-pi-qwen-35b-fast

- problem: `orderdesk-refactor` (multi-session)
- model: Qwen4 35B-A3B · UD-IQ2_XXS (`qwen-35b`), profile `fast` (48K, f16 KV, variant high)
- harness: pi
- source: source @ `9080650`
- status: **complete**, 1h44m wall clock
- bonsai 0.6.0, pi 1.8.0, Apple M1 Pro · 16 GB

## Checks

| check | result | summary |
|---|---|---|
| make test | pass | Ran 128 tests in 0.009s |
| hidden shop tests | pass | shop tests: 71 passed, 0 failed |

## Numbers

- sessions: 15 (0 failed); tasks done: 15/15
- tool calls: 182 (1 errors)
- tokens processed: 237,724 in (+2,266,182 from cache), 64,438 out; peak context 32,341
- compactions: 0
- sessions ended at full context: 0
- session start-up (until the first answer, mostly prefill of the agent's prompt): 11m29s in total, 45s per session
- generation speed: 18.5 tokens/s on average
- model time: 59 min generating (64,438 tokens at 18.3 t/s), 45 min reading prompts (237,724 tokens) over 152 requests; tools ran 0 min
- generation speed by context (t/s): 0–16K 18.2, 16–24K 18.3, 24–32K 18.5, 32–40K 17.8
- thinking: 87% of the generated text was reasoning; 1 of 152 steps hit the reasoning budget, 0 stopped at the output limit
- memory: wired peak 12.3 GB, available at least 0.6 GB, swap +0.2 GB (peak 0.2 GB in use), model server footprint 1.9 GB, worst pressure warn
- power (the whole Mac): peak 35 W, average 28 W, 47 Wh
- files changed: orderdesk.py, shop/__init__.py, shop/catalog.py, shop/errors.py, shop/inventory.py, shop/orders.py, shop/pricing.py, shop/storage.py, tests/test_catalog.py, tests/test_errors.py, tests/test_inventory.py, tests/test_orders.py, tests/test_pricing.py, tests/test_storage.py

## Sessions

| # | started | task | result | time | tools | peak ctx | t/s | wired | swap | start-up |
|---|---|---|---|---|---|---|---|---|---|---|
| 01 | 11:00 | T0 | done | 9m37s | 10 | 21.1K  42% | 19.7 | 11.9 GB |  | 50s |
| 02 | 11:10 | T1 | done | 4m27s | 12 (1✗) | 14.9K  30% | 19.9 | 11.7 GB |  | 47s |
| 03 | 11:14 | T2 | done | 3m56s | 10 | 14.7K  29% | 19.8 | 11.8 GB |  | 48s |
| 04 | 11:18 | T3 | done | 5m13s | 14 | 17.4K  35% | 20.0 | 11.7 GB |  | 42s |
| 05 | 11:23 | T4 | done | 8m27s | 13 | 21.8K  44% | 17.6 | 12.2 GB |  | 33s |
| 06 | 11:32 | T5 | done | 11m59s | 15 | 25.0K  50% | 17.6 | 11.8 GB |  | 52s |
| 07 | 11:44 | T6 | done | 4m46s | 9 | 16.2K  33% | 15.7 | 11.8 GB |  | 52s |
| 08 | 11:49 | T7 | done | 6m16s | 11 | 18.9K  38% | 19.2 | 12.3 GB | +0.2 | 53s |
| 09 | 11:55 | T8 | done | 5m11s | 9 | 18.1K  36% | 18.5 | 11.8 GB |  | 45s |
| 10 | 12:00 | T9 | done | 6m24s | 13 | 20.6K  41% | 18.3 | 11.8 GB |  | 42s |
| 11 | 12:06 | T10 | done | 8m30s | 14 | 24.6K  50% | 19.9 | 12.1 GB |  | 40s |
| 12 | 12:15 | T11 | done | 5m06s | 12 | 18.6K  37% | 17.6 | 11.8 GB |  | 43s |
| 13 | 12:20 | T12 | done | 7m01s | 13 | 21.2K  43% | 17.8 | 11.8 GB |  | 41s |
| 14 | 12:27 | T13 | done | 12m19s | 18 | 32.3K  65% | 18.6 | 12.2 GB |  | 42s |
| 15 | 12:39 | T14 | done | 4m46s | 9 | 16.4K  33% | 17.8 | 11.7 GB |  | 54s |

Artifacts: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`.
Interpretation: `bonsai eval analyze` writes `analysis.md`.
