# 2026-12-21-0000-m1pro-16g-ledger-import-vague-multi-pi-qwen-35b-fast

- problem: `ledger-import-vague` (multi-session)
- model: Qwen4 35B-A3B · UD-IQ2_XXS (`qwen-35b`), profile `fast` (48K, f16 KV, variant high)
- harness: pi
- source: source @ `456aa5b`
- status: **complete**, 34m13s wall clock
- bonsai 0.7.1, pi 1.8.0, Apple M1 Pro · 16 GB

## Checks

| check | result | summary |
|---|---|---|
| make test | pass | Ran 9 tests in 0.008s |
| hidden import checks | FAIL (exit 1) | ledger checks: 15 passed, 5 failed |

## Numbers

- sessions: 7 (0 failed); tasks done: 7/7
- tool calls: 83 (2 errors)
- tokens processed: 69,651 in (+677,648 from cache), 24,903 out; peak context 16,182
- compactions: 0
- sessions ended at full context: 0
- session start-up (until the first answer, mostly prefill of the agent's prompt): 4m35s in total, 39s per session
- generation speed: 19.6 tokens/s on average
- model time: 21 min generating (24,903 tokens at 19.5 t/s), 12 min reading prompts (69,651 tokens) over 76 requests; tools ran 0 min
- generation speed by context (t/s): 0–16K 19.5
- thinking: 84% of the generated text was reasoning; 1 of 76 steps hit the reasoning budget, 0 stopped at the output limit
- memory: wired peak 12.2 GB, available at least 0.7 GB, swap +0.2 GB (peak 0.2 GB in use), model server footprint 1.9 GB, worst pressure warn
- power (the whole Mac): peak 36 W, average 30 W, 17 Wh
- files changed: ledger.py, tests/test_ledger.py

## Sessions

| # | started | task | result | time | tools | peak ctx | t/s | wired | swap | start-up |
|---|---|---|---|---|---|---|---|---|---|---|
| 01 | 00:00 | T0 | done | 8m47s | 13 | 16.2K  32% | 18.4 | 12.2 GB | +0.2 | 54s |
| 02 | 00:09 | T1 | done | 5m41s | 16 (2✗) | 13.9K  28% | 19.1 | 11.8 GB |  | 37s |
| 03 | 00:14 | T2 | done | 3m29s | 12 | 10.8K  22% | 19.5 | 11.7 GB |  | 33s |
| 04 | 00:18 | T3 | done | 4m17s | 11 | 12.3K  25% | 18.7 | 11.7 GB |  | 39s |
| 05 | 00:22 | T4 | done | 4m51s | 12 | 14.5K  29% | 20.2 | 11.6 GB |  | 37s |
| 06 | 00:27 | T5 | done | 4m09s | 13 | 14.3K  29% | 21.2 | 11.7 GB |  | 35s |
| 07 | 00:31 | T6 | done | 2m39s | 6 | 9.8K  19% | 19.8 | 11.7 GB |  | 36s |

Artifacts: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`.
Interpretation: `bonsai eval analyze` writes `analysis.md`.
