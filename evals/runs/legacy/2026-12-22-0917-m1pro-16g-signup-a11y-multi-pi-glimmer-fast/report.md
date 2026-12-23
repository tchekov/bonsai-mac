# 2026-12-22-0917-m1pro-16g-signup-a11y-multi-pi-glimmer-fast

- problem: `signup-a11y` (multi-session)
- model: Muse Glimmer 1.5 30B · UD-IQ2_XXS (`glimmer`), profile `fast` (48K, f16 KV, variant high)
- harness: pi
- source: source @ `5c4869a`
- status: **interrupted**, 50m24s wall clock
- bonsai 0.7.1, pi 1.8.0, Apple M1 Pro · 16 GB

## Checks

| check | result | summary |
|---|---|---|
| node tests | pass | ℹ tests 9 |
| hidden signup checks | FAIL (exit 1) | signup checks: 0 passed, 35 failed |

## Numbers

- sessions: 3 (0 failed); tasks done: 2/13
- tool calls: 32 (0 errors)
- tokens processed: 35,316 in (+247,380 from cache), 15,304 out; peak context 22,388
- compactions: 0
- sessions ended at full context: 0
- session start-up (until the first answer, mostly prefill of the agent's prompt): 5m28s in total, 1m49s per session
- generation speed: 6.9 tokens/s on average
- model time: 39 min generating (15,304 tokens at 6.5 t/s), 11 min reading prompts (35,316 tokens) over 22 requests; tools ran 0 min
- generation speed by context (t/s): 0–16K 6.6, 16–24K 6.5
- thinking: 94% of the generated text was reasoning; 0 of 22 steps hit the reasoning budget, 0 stopped at the output limit
- memory: wired peak 12.8 GB, available at least 0.6 GB, swap +2.2 GB (peak 3.7 GB in use), model server footprint 1.4 GB, worst pressure warn
- power (the whole Mac): peak 40 W, average 39 W, 32 Wh
- files changed: test/validate.test.js, validate.js

## Sessions

| # | started | task | result | time | tools | peak ctx | t/s | wired | swap | start-up |
|---|---|---|---|---|---|---|---|---|---|---|
| 01 | 09:17 | T0 | done | 33m55s | 15 | 22.4K  45% | 6.7 | 12.6 GB | +2.2 | 1m54s |
| 02 | 09:51 | T1 | done | 9m00s | 10 | 14.3K  29% | 7.2 | 12.5 GB |  | 1m45s |
| 03 | 10:00 | T2 | interrupted | 7m27s | 7 | 13.9K  28% | 6.7 | 12.8 GB | +0.5 | 1m48s |

Artifacts: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`.
Interpretation: `bonsai eval analyze` writes `analysis.md`.
