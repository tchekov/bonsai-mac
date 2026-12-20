# 2026-12-20-0945-m1pro-16g-sales-report-multi-pi-bonsai-fast

- problem: `sales-report` (multi-session)
- model: Ternary Bonsai 2.5 27B · PTQ1_0 (`bonsai`), profile `fast` (48K, f16 KV, variant high)
- harness: pi
- source: source @ `b0abe71`
- status: **interrupted**, 37m29s wall clock
- bonsai 0.7.0, pi 1.8.0, Apple M1 Pro · 16 GB

## Checks

| check | result | summary |
|---|---|---|
| hidden report checks | FAIL (exit 1) | report checks: 0 passed, 25 failed |

## Numbers

- sessions: 2 (0 failed); tasks done: 1/10
- tool calls: 23 (3 errors)
- tokens processed: 19,288 in (+237,475 from cache), 21,550 out; peak context 22,474
- compactions: 0
- sessions ended at full context: 0
- session start-up (until the first answer, mostly prefill of the agent's prompt): 1m48s in total, 54s per session
- generation speed: 12.3 tokens/s on average
- model time: 30 min generating (21,550 tokens at 12.0 t/s), 6 min reading prompts (19,288 tokens) over 20 requests; tools ran 0 min
- generation speed by context (t/s): 0–16K 12.4, 16–24K 11.7
- thinking: 97% of the generated text was reasoning; 2 of 20 steps hit the reasoning budget, 0 stopped at the output limit
- memory: wired peak 11.1 GB, available at least 1.5 GB, swap +0.0 GB (peak 0.3 GB in use), model server footprint 4.1 GB, worst pressure normal
- power (the whole Mac): peak 57 W, average 47 W, 29 Wh
- files changed: analysis/clean.py, analysis/test_clean.py

## Sessions

| # | started | task | result | time | tools | peak ctx | t/s | wired | swap | start-up |
|---|---|---|---|---|---|---|---|---|---|---|
| 01 | 09:45 | T0 | done | 19m12s | 12 (1✗) | 20.0K  40% | 12.6 | 10.9 GB |  | 1m25s |
| 02 | 10:04 | T1 | interrupted | 18m08s | 11 (2✗) | 22.5K  45% | 12.0 | 11.1 GB |  | 23s |

Artifacts: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`.
Interpretation: `bonsai eval analyze` writes `analysis.md`.
