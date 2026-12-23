# 2026-12-22-2107-m1pro-16g-signup-a11y-multi-pi-glimmer-fast

- problem: `signup-a11y` (multi-session)
- model: Muse Glimmer 1.5 30B · UD-IQ2_XXS (`glimmer`), profile `fast` (48K, f16 KV, variant high)
- harness: pi
- source: source @ `5c4869a`
- status: **complete**, 2h31m wall clock
- bonsai 0.7.1, pi 1.11.0, Apple M1 Pro · 16 GB

## Checks

| check | result | summary |
|---|---|---|
| node tests | pass | ℹ tests 37 |
| hidden signup checks | pass | signup checks: 35 passed, 0 failed |

## Numbers

- sessions: 12 (0 failed); tasks done: 12/12
- tool calls: 122 (0 errors)
- tokens processed: 166,299 in (+1,062,747 from cache), 39,179 out; peak context 20,863
- compactions: 0
- sessions ended at full context: 0
- session start-up (until the first answer, mostly prefill of the agent's prompt): 21m17s in total, 1m46s per session
- generation speed: 7.0 tokens/s on average
- model time: 1.7 h generating (39,179 tokens at 6.5 t/s), 50 min reading prompts (166,299 tokens) over 92 requests; tools ran 0 min
- generation speed by context (t/s): 0–16K 6.5, 16–24K 6.4
- thinking: 90% of the generated text was reasoning; 0 of 92 steps hit the reasoning budget, 0 stopped at the output limit
- memory: wired peak 12.5 GB, available at least 0.6 GB, swap +0.7 GB (peak 1.1 GB in use), model server footprint 1.4 GB, worst pressure warn
- power (the whole Mac): peak 45 W, average 39 W, 98 Wh
- files changed: app.js, index.html, styles.css, test/validate.test.js, validate.js

## Sessions

| # | started | task | result | time | tools | peak ctx | t/s | wired | swap | start-up |
|---|---|---|---|---|---|---|---|---|---|---|
| 01 | 21:07 | T0 | done | 29m16s | 15 | 19.7K  40% | 6.6 | 12.4 GB | +0.7 | 1m50s |
| 02 | 21:37 | T1 | done | 7m45s | 11 | 12.8K  26% | 7.2 | 12.2 GB |  | 1m45s |
| 03 | 21:44 | T2 | done | 10m29s | 10 | 14.5K  29% | 7.1 | 12.0 GB |  | 1m45s |
| 04 | 21:55 | T3 | done | 11m20s | 10 | 15.4K  31% | 6.7 | 12.0 GB |  | 1m45s |
| 05 | 22:06 | T4 | done | 9m33s | 10 | 16.2K  32% | 7.2 | 12.0 GB |  | 1m44s |
| 06 | 22:16 | T5 | done | 8m35s | 10 | 16.1K  32% | 7.3 | 12.0 GB |  | 1m46s |
| 07 | 22:24 | T6 | done | 18m08s | 9 | 20.9K  42% | 7.1 | 11.9 GB |  | 1m44s |
| 08 | 22:43 | T7 | done | 13m50s | 10 | 18.9K  38% | 6.6 | 12.5 GB | +0.4 | 1m47s |
| 09 | 22:56 | T8 | done | 12m32s | 9 | 17.6K  35% | 7.1 | 12.5 GB |  | 1m45s |
| 10 | 23:09 | T9 | done | 10m40s | 10 | 17.6K  35% | 7.1 | 12.2 GB |  | 1m46s |
| 11 | 23:20 | T10 | done | 11m06s | 11 | 18.9K  38% | 6.7 | 12.2 GB |  | 1m50s |
| 12 | 23:31 | T11 | done | 7m52s | 7 | 16.5K  33% | 6.8 | 12.2 GB |  | 1m44s |

Artifacts: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`.
Interpretation: `bonsai eval analyze` writes `analysis.md`.
