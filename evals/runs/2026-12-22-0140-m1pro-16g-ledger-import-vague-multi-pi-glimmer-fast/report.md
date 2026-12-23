# 2026-12-22-0140-m1pro-16g-ledger-import-vague-multi-pi-glimmer-fast

- problem: `ledger-import-vague` (multi-session)
- model: Muse Glimmer 1.5 30B · UD-IQ2_XXS (`glimmer`), profile `fast` (48K, f16 KV, variant high)
- harness: pi
- source: source @ `456aa5b`
- status: **complete**, 1h55m wall clock
- bonsai 0.7.1, pi 1.8.0, Apple M1 Pro · 16 GB

## Checks

| check | result | summary |
|---|---|---|
| make test | pass | Ran 21 tests in 0.443s |
| hidden import checks | FAIL (exit 1) | ledger checks: 16 passed, 4 failed |

## Numbers

- sessions: 8 (0 failed); tasks done: 8/8
- tool calls: 107 (0 errors)
- tokens processed: 99,808 in (+952,197 from cache), 33,186 out; peak context 17,933
- compactions: 0
- sessions ended at full context: 0
- session start-up (until the first answer, mostly prefill of the agent's prompt): 14m23s in total, 1m47s per session
- generation speed: 7.0 tokens/s on average
- model time: 1.4 h generating (33,186 tokens at 6.5 t/s), 30 min reading prompts (99,808 tokens) over 85 requests; tools ran 0 min
- generation speed by context (t/s): 0–16K 6.6, 16–24K 6.5
- thinking: 92% of the generated text was reasoning; 0 of 85 steps hit the reasoning budget, 0 stopped at the output limit
- memory: wired peak 12.4 GB, available at least 0.6 GB, swap +0.1 GB (peak 0.3 GB in use), model server footprint 1.4 GB, worst pressure warn
- power (the whole Mac): peak 42 W, average 39 W, 73 Wh
- files changed: README.md, ledger.py, tests/test_ledger.py

## Sessions

| # | started | task | result | time | tools | peak ctx | t/s | wired | swap | start-up |
|---|---|---|---|---|---|---|---|---|---|---|
| 01 | 01:40 | T0 | done | 21m54s | 16 | 17.6K  35% | 6.7 | 12.2 GB |  | 1m49s |
| 02 | 02:02 | T1 | done | 17m37s | 14 | 15.6K  31% | 7.2 | 12.2 GB |  | 1m46s |
| 03 | 02:19 | T2 | done | 11m31s | 14 | 14.6K  29% | 7.3 | 12.3 GB |  | 1m49s |
| 04 | 02:31 | T3 | done | 14m48s | 17 | 17.9K  36% | 6.9 | 12.3 GB |  | 1m52s |
| 05 | 02:46 | T4 | done | 16m13s | 13 | 17.7K  36% | 7.2 | 12.4 GB | +0.1 | 1m48s |
| 06 | 03:02 | T5 | done | 13m04s | 13 | 16.8K  34% | 7.1 | 12.4 GB |  | 1m45s |
| 07 | 03:15 | T6 | done | 11m14s | 10 | 16.9K  34% | 7.3 | 12.4 GB |  | 1m44s |
| 08 | 03:26 | T7 | done | 8m35s | 10 | 14.1K  28% | 6.7 | 12.3 GB |  | 1m44s |

Artifacts: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`.
Interpretation: `bonsai eval analyze` writes `analysis.md`.
