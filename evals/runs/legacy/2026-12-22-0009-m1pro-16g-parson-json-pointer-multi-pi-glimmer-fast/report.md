# 2026-12-22-0009-m1pro-16g-parson-json-pointer-multi-pi-glimmer-fast

- problem: `parson-json-pointer` (multi-session)
- model: Muse Glimmer 1.5 30B · UD-IQ2_XXS (`glimmer`), profile `fast` (48K, f16 KV, variant high)
- harness: pi
- source: https://github.com/kgabis/parson.git @ `ec53fb6`
- status: **complete**, 1h30m wall clock
- bonsai 0.7.1, pi 1.8.0, Apple M1 Pro · 16 GB

## Checks

| check | result | summary |
|---|---|---|
| make test | pass | Tests passed: 494 |
| hidden pointer tests | pass | pointer tests: 44 passed, 0 failed |

## Numbers

- sessions: 6 (0 failed); tasks done: 6/6
- tool calls: 89 (0 errors)
- tokens processed: 98,926 in (+924,263 from cache), 23,015 out; peak context 24,077
- compactions: 0
- sessions ended at full context: 0
- session start-up (until the first answer, mostly prefill of the agent's prompt): 10m49s in total, 1m48s per session
- generation speed: 7.0 tokens/s on average
- model time: 60 min generating (23,015 tokens at 6.4 t/s), 30 min reading prompts (98,926 tokens) over 66 requests; tools ran 0 min
- generation speed by context (t/s): 0–16K 6.6, 16–24K 6.4
- thinking: 90% of the generated text was reasoning; 0 of 66 steps hit the reasoning budget, 0 stopped at the output limit
- memory: wired peak 12.7 GB, available at least 0.7 GB, swap +0.1 GB (peak 0.2 GB in use), model server footprint 1.4 GB, worst pressure warn
- power (the whole Mac): peak 41 W, average 39 W, 59 Wh
- files changed: parson.c, parson.h, tests.c

## Sessions

| # | started | task | result | time | tools | peak ctx | t/s | wired | swap | start-up |
|---|---|---|---|---|---|---|---|---|---|---|
| 01 | 00:09 | T0 | done | 21m01s | 20 | 23.2K  47% | 6.7 | 12.6 GB |  | 1m50s |
| 02 | 00:30 | T1 | done | 18m47s | 19 | 22.8K  46% | 6.9 | 12.7 GB |  | 1m48s |
| 03 | 00:49 | T2 | done | 10m55s | 11 | 18.9K  38% | 7.3 | 12.3 GB |  | 1m45s |
| 04 | 01:00 | T3 | done | 15m26s | 20 | 22.5K  45% | 6.9 | 12.3 GB |  | 1m47s |
| 05 | 01:16 | T4 | done | 18m43s | 11 | 24.1K  48% | 6.9 | 12.3 GB |  | 1m51s |
| 06 | 01:34 | T5 | done | 5m22s | 8 | 10.5K  21% | 7.2 | 12.2 GB |  | 1m45s |

Artifacts: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`.
Interpretation: `bonsai eval analyze` writes `analysis.md`.
