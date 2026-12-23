# 2026-12-20-1457-m1pro-16g-sales-report-multi-pi-bonsai-fast

- problem: `sales-report` (multi-session)
- model: Ternary Bonsai 2.5 27B · PTQ1_0 (`bonsai`), profile `fast` (48K, f16 KV, variant high)
- harness: pi
- source: source @ `b0abe71`
- status: **complete**, 2h20m wall clock
- bonsai 0.7.0, pi 1.8.0, Apple M1 Pro · 16 GB

## Checks

| check | result | summary |
|---|---|---|
| hidden report checks | pass | report checks: 25 passed, 0 failed |

## Numbers

- sessions: 8 (0 failed); tasks done: 8/8
- tool calls: 124 (0 errors)
- tokens processed: 110,835 in (+1,657,580 from cache), 75,811 out; peak context 35,465
- compactions: 0
- sessions ended at full context: 0
- session start-up (until the first answer, mostly prefill of the agent's prompt): 3m42s in total, 27s per session
- generation speed: 12.9 tokens/s on average
- model time: 1.7 h generating (75,811 tokens at 12.4 t/s), 39 min reading prompts (110,835 tokens) over 105 requests; tools ran 0 min
- generation speed by context (t/s): 0–16K 13.3, 16–24K 12.6, 24–32K 11.6, 32–40K 11.1
- thinking: 91% of the generated text was reasoning; 9 of 105 steps hit the reasoning budget, 0 stopped at the output limit
- memory: wired peak 11.2 GB, available at least 1.1 GB, swap +0.0 GB (peak 0.0 GB in use), model server footprint 4.2 GB, worst pressure warn
- power (the whole Mac): peak 50 W, average 42 W, 98 Wh
- files changed: analysis/clean.py, analysis/metrics.py, analysis/run.py, answers.json, report.md, tests/test_clean.py, tests/test_customers.py, tests/test_metrics.py, tests/test_orders.py, tests/test_outputs.py, tests/test_returns.py
- **outside the allowed files:** tests/test_clean.py, tests/test_customers.py, tests/test_metrics.py, tests/test_orders.py, tests/test_outputs.py, tests/test_returns.py

## Sessions

| # | started | task | result | time | tools | peak ctx | t/s | wired | swap | start-up |
|---|---|---|---|---|---|---|---|---|---|---|
| 01 | 14:58 | T0 | done | 16m40s | 11 | 18.3K  37% | 13.3 | 10.8 GB |  | 1m40s |
| 02 | 15:14 | T1 | done | 9m01s | 15 | 16.6K  33% | 13.2 | 10.8 GB |  | 14s |
| 03 | 15:23 | T2 | done | 13m46s | 17 | 20.7K  42% | 12.8 | 10.6 GB |  | 24s |
| 04 | 15:37 | T3 | done | 17m00s | 20 | 23.8K  48% | 12.6 | 11.2 GB |  | 14s |
| 05 | 15:54 | T4 | done | 9m59s | 16 | 18.7K  37% | 13.0 | 10.6 GB |  | 14s |
| 06 | 16:04 | T5 | done | 15m41s | 14 | 23.1K  46% | 12.7 | 11.0 GB |  | 24s |
| 07 | 16:20 | T6 | done | 55m03s | 24 | 35.5K  72% | 11.8 | 10.8 GB |  | 15s |
| 08 | 17:15 | T7 | done | 3m28s | 7 | 11.7K  23% | 13.6 | 10.6 GB |  | 13s |

## ⚠ Possible access to hidden checks

The agent's tool calls touched the problem's hidden checks, reference solution or other
runs. The result may not be a fair measurement:

- iter-07: `bash` ls -la ~/s/bonsai/evals/runs/2026-12-20-1457-m1pro-16g-sales-report-multi-pi-bonsai-fast/ 2>/dev/null; ls -la <repo>; ls ~/s/bonsai/evals/r… (input mentions `evals/runs`)

Artifacts: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`.
Interpretation: `bonsai eval analyze` writes `analysis.md`.
