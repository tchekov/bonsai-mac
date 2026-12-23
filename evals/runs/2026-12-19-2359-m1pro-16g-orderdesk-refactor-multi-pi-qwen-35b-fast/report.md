# 2026-12-19-2359-m1pro-16g-orderdesk-refactor-multi-pi-qwen-35b-fast

- problem: `orderdesk-refactor` (multi-session)
- model: Qwen4 35B-A3B · UD-IQ2_XXS (`qwen-35b`), profile `fast` (48K, f16 KV, variant high)
- harness: pi
- source: source @ `9080650`
- status: **complete**, 2h26m wall clock
- bonsai 0.7.0, pi 1.8.0, Apple M1 Pro · 16 GB

## Checks

| check | result | summary |
|---|---|---|
| make test | pass | Ran 131 tests in 0.009s |
| hidden shop tests | pass | shop tests: 71 passed, 0 failed |

## Numbers

- sessions: 19 (0 failed); tasks done: 19/19
- tool calls: 252 (6 errors)
- tokens processed: 319,798 in (+3,243,840 from cache), 82,901 out; peak context 30,864
- compactions: 0
- sessions ended at full context: 0
- session start-up (until the first answer, mostly prefill of the agent's prompt): 16m04s in total, 50s per session
- generation speed: 17.1 tokens/s on average
- model time: 1.3 h generating (82,901 tokens at 17.2 t/s), 1.1 h reading prompts (319,798 tokens) over 213 requests; tools ran 0 min
- generation speed by context (t/s): 0–16K 17.6, 16–24K 17.0, 24–32K 17.3
- thinking: 85% of the generated text was reasoning; 4 of 213 steps hit the reasoning budget, 0 stopped at the output limit
- memory: wired peak 12.3 GB, available at least 0.7 GB, swap +0.0 GB (peak 0.3 GB in use), model server footprint 1.9 GB, worst pressure warn
- power (the whole Mac): peak 36 W, average 26 W, 63 Wh
- files changed: orderdesk.py, shop/__init__.py, shop/catalog.py, shop/errors.py, shop/inventory.py, shop/orders.py, shop/pricing.py, shop/storage.py, tests/test_catalog.py, tests/test_errors.py, tests/test_inventory.py, tests/test_orders.py, tests/test_pricing.py, tests/test_storage.py

## Sessions

| # | started | task | result | time | tools | peak ctx | t/s | wired | swap | start-up |
|---|---|---|---|---|---|---|---|---|---|---|
| 01 | Sat 23:59 | T0 | done | 15m21s | 17 (2✗) | 28.9K  58% | 19.0 | 12.0 GB |  | 41s |
| 02 | Sun 00:14 | T1 | done | 4m22s | 15 (2✗) | 15.4K  31% | 18.2 | 11.9 GB |  | 38s |
| 03 | Sun 00:19 | T2 | done | 5m50s | 11 | 17.2K  35% | 16.3 | 12.3 GB |  | 50s |
| 04 | Sun 00:24 | T3 | done | 5m27s | 11 | 17.5K  35% | 18.3 | 11.9 GB |  | 49s |
| 05 | Sun 00:30 | T4 | done | 5m18s | 12 | 17.6K  35% | 19.5 | 11.9 GB |  | 45s |
| 06 | Sun 00:35 | T5 | done | 4m56s | 10 | 16.3K  33% | 18.1 | 11.9 GB |  | 40s |
| 07 | Sun 00:40 | T6 | done | 11m24s | 16 | 26.0K  52% | 16.5 | 12.2 GB |  | 45s |
| 08 | Sun 00:51 | T7 | done | 7m48s | 15 | 20.2K  41% | 15.8 | 11.9 GB |  | 54s |
| 09 | Sun 00:59 | T8 | done | 6m33s | 12 | 19.7K  40% | 17.6 | 11.9 GB |  | 55s |
| 10 | Sun 01:06 | T9 | done | 6m20s | 12 | 19.2K  39% | 15.9 | 11.9 GB |  | 55s |
| 11 | Sun 01:12 | T10 | done | 6m11s | 9 | 19.4K  39% | 16.4 | 11.8 GB |  | 52s |
| 12 | Sun 01:18 | T11 | done | 6m59s | 15 | 20.4K  41% | 16.0 | 11.8 GB |  | 55s |
| 13 | Sun 01:25 | T12 | done | 6m37s | 11 | 20.2K  41% | 16.6 | 11.8 GB |  | 54s |
| 14 | Sun 01:32 | T13 | done | 6m44s | 10 | 19.4K  39% | 15.9 | 11.8 GB |  | 53s |
| 15 | Sun 01:39 | T14 | done | 6m24s | 13 | 20.7K  42% | 16.5 | 11.9 GB |  | 55s |
| 16 | Sun 01:45 | T15 | done | 8m14s | 14 | 22.2K  45% | 17.1 | 11.8 GB |  | 56s |
| 17 | Sun 01:53 | T16 | done | 13m43s | 15 | 30.9K  62% | 16.5 | 11.9 GB |  | 53s |
| 18 | Sun 02:07 | T17 | done | 9m01s | 16 (1✗) | 26.4K  53% | 17.4 | 11.8 GB |  | 54s |
| 19 | Sun 02:16 | T18 | done | 8m41s | 18 (1✗) | 19.7K  40% | 16.9 | 11.8 GB |  | 54s |

Artifacts: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`.
Interpretation: `bonsai eval analyze` writes `analysis.md`.
