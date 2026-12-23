# 2026-12-21-0034-m1pro-16g-ledger-import-vague-multi-pi-bonsai-fast

- problem: `ledger-import-vague` (multi-session)
- model: Ternary Bonsai 2.5 27B · PTQ1_0 (`bonsai`), profile `fast` (48K, f16 KV, variant high)
- harness: pi
- source: source @ `456aa5b`
- status: **complete**, 58m25s wall clock
- bonsai 0.7.1, pi 1.8.0, Apple M1 Pro · 16 GB

## Checks

| check | result | summary |
|---|---|---|
| make test | pass | Ran 9 tests in 0.014s |
| hidden import checks | FAIL (exit 1) | ledger checks: 14 passed, 6 failed |

## Numbers

- sessions: 6 (0 failed); tasks done: 6/6
- tool calls: 80 (2 errors)
- tokens processed: 48,819 in (+680,750 from cache), 32,852 out; peak context 19,343
- compactions: 0
- sessions ended at full context: 0
- session start-up (until the first answer, mostly prefill of the agent's prompt): 2m35s in total, 25s per session
- generation speed: 13.4 tokens/s on average
- model time: 42 min generating (32,852 tokens at 13.1 t/s), 16 min reading prompts (48,819 tokens) over 62 requests; tools ran 0 min
- generation speed by context (t/s): 0–16K 13.3, 16–24K 12.7
- thinking: 91% of the generated text was reasoning; 4 of 62 steps hit the reasoning budget, 0 stopped at the output limit
- memory: wired peak 11.1 GB, available at least 1.6 GB, swap +0.0 GB (peak 0.2 GB in use), model server footprint 4.1 GB, worst pressure normal
- power (the whole Mac): peak 46 W, average 42 W, 40 Wh
- files changed: ledger.py, tests/test_ledger.py

## Sessions

| # | started | task | result | time | tools | peak ctx | t/s | wired | swap | start-up |
|---|---|---|---|---|---|---|---|---|---|---|
| 01 | 00:34 | T0 | done | 15m14s | 14 | 19.3K  39% | 13.3 | 11.1 GB |  | 1m22s |
| 02 | 00:49 | T1 | done | 6m14s | 12 | 12.1K  24% | 13.7 | 10.2 GB |  | 16s |
| 03 | 00:55 | T2 | done | 5m58s | 12 | 12.4K  25% | 13.7 | 10.2 GB |  | 13s |
| 04 | 01:01 | T3 | done | 8m16s | 14 | 15.5K  31% | 13.3 | 10.3 GB |  | 14s |
| 05 | 01:10 | T4 | done | 11m49s | 15 (2✗) | 19.1K  38% | 13.1 | 10.4 GB |  | 13s |
| 06 | 01:22 | T5 | done | 10m42s | 13 | 18.0K  36% | 13.1 | 10.9 GB |  | 14s |

Artifacts: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`.
Interpretation: `bonsai eval analyze` writes `analysis.md`.
