# 2026-12-23-0505-m1pro-16g-sales-report-multi-pi-glimmer-fast

- problem: `sales-report` (multi-session)
- model: Muse Glimmer 1.5 30B · UD-IQ2_XXS (`glimmer`), profile `fast` (48K, f16 KV, variant high)
- harness: pi
- source: source @ `b0abe71`
- status: **complete**, 2h35m wall clock
- bonsai 0.7.1, pi 1.11.0, Apple M1 Pro · 16 GB

## Checks

| check | result | summary |
|---|---|---|
| hidden report checks | pass | report checks: 25 passed, 0 failed |

## Numbers

- sessions: 9 (0 failed); tasks done: 9/9
- tool calls: 116 (0 errors)
- tokens processed: 131,476 in (+1,286,168 from cache), 44,766 out; peak context 24,480
- compactions: 0
- sessions ended at full context: 0
- session start-up (until the first answer, mostly prefill of the agent's prompt): 16m49s in total, 1m52s per session
- generation speed: 7.0 tokens/s on average
- model time: 1.9 h generating (44,766 tokens at 6.5 t/s), 40 min reading prompts (131,476 tokens) over 97 requests; tools ran 0 min
- generation speed by context (t/s): 0–16K 6.5, 16–24K 6.4, 24–32K 6.2
- thinking: 88% of the generated text was reasoning; 0 of 97 steps hit the reasoning budget, 0 stopped at the output limit
- memory: wired peak 13.0 GB, available at least 0.5 GB, swap +0.4 GB (peak 1.9 GB in use), model server footprint 1.4 GB, worst pressure warn
- power (the whole Mac): peak 44 W, average 39 W, 101 Wh
- files changed: analysis/analyze.py, analysis/test_analyze.py, answers.json, report.md

## Sessions

| # | started | task | result | time | tools | peak ctx | t/s | wired | swap | start-up |
|---|---|---|---|---|---|---|---|---|---|---|
| 01 | 05:05 | T0 | done | 21m21s | 9 | 15.9K  32% | 6.7 | 12.6 GB |  | 2m24s |
| 02 | 05:26 | T1 | done | 15m02s | 13 | 15.4K  31% | 6.9 | 12.6 GB |  | 1m44s |
| 03 | 05:41 | T2 | done | 17m33s | 14 | 17.9K  36% | 6.8 | 12.7 GB |  | 1m47s |
| 04 | 05:59 | T3 | done | 14m43s | 11 | 18.1K  36% | 6.7 | 12.6 GB |  | 1m46s |
| 05 | 06:14 | T4 | done | 14m47s | 11 | 19.9K  40% | 7.6 | 12.6 GB |  | 1m45s |
| 06 | 06:28 | T5 | done | 14m13s | 12 | 19.0K  38% | 7.2 | 12.6 GB |  | 1m44s |
| 07 | 06:43 | T6 | done | 21m19s | 14 | 24.5K  49% | 7.0 | 13.0 GB | +0.4 | 1m43s |
| 08 | 07:04 | T7 | done | 20m10s | 17 | 23.0K  46% | 7.0 | 13.0 GB | +0.2 | 2m02s |
| 09 | 07:24 | T8 | done | 16m07s | 15 | 22.5K  45% | 6.8 | 13.0 GB |  | 1m50s |

Artifacts: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`.
Interpretation: `bonsai eval analyze` writes `analysis.md`.
