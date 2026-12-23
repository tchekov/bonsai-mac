# 2026-12-19-2211-m1pro-16g-parson-json-pointer-multi-pi-glimmer-fast

- problem: `parson-json-pointer` (multi-session)
- model: Muse Glimmer 1.5 30B · UD-IQ2_XXS (`glimmer`), profile `fast` (48K, f16 KV, variant high)
- harness: pi
- source: https://github.com/kgabis/parson.git @ `ec53fb6`
- status: **complete**, 1h34m wall clock
- bonsai 0.7.0, pi 1.8.0, Apple M1 Pro · 16 GB

## Checks

| check | result | summary |
|---|---|---|
| make test | pass | Tests passed: 454 |
| hidden pointer tests | pass | pointer tests: 44 passed, 0 failed |

## Numbers

- sessions: 6 (0 failed); tasks done: 6/6
- tool calls: 87 (0 errors)
- tokens processed: 100,094 in (+830,672 from cache), 24,575 out; peak context 25,886
- compactions: 0
- sessions ended at full context: 0
- session start-up (until the first answer, mostly prefill of the agent's prompt): 10m55s in total, 1m49s per session
- generation speed: 6.9 tokens/s on average
- model time: 1.1 h generating (24,575 tokens at 6.4 t/s), 30 min reading prompts (100,094 tokens) over 61 requests; tools ran 0 min
- generation speed by context (t/s): 0–16K 6.6, 16–24K 6.4, 24–32K 6.4
- thinking: 90% of the generated text was reasoning; 0 of 61 steps hit the reasoning budget, 0 stopped at the output limit
- memory: wired peak 13.8 GB, available at least 0.3 GB, swap +0.2 GB (peak 1.2 GB in use), model server footprint 1.4 GB, worst pressure warn
- power (the whole Mac): peak 44 W, average 41 W, 64 Wh
- files changed: parson.c, parson.h, tests.c

## Sessions

| # | started | task | result | time | tools | peak ctx | t/s | wired | swap | start-up |
|---|---|---|---|---|---|---|---|---|---|---|
| 01 | 22:11 | T0 | done | 22m01s | 12 | 25.9K  52% | 6.5 | 13.8 GB | +0.2 | 1m47s |
| 02 | 22:33 | T1 | done | 18m05s | 21 | 21.0K  42% | 6.6 | 12.7 GB |  | 1m46s |
| 03 | 22:51 | T2 | done | 12m10s | 13 | 17.5K  35% | 7.1 | 12.7 GB |  | 1m49s |
| 04 | 23:03 | T3 | done | 16m16s | 16 | 25.5K  51% | 7.0 | 12.6 GB |  | 1m50s |
| 05 | 23:19 | T4 | done | 18m21s | 16 | 21.6K  43% | 7.2 | 12.6 GB |  | 1m47s |
| 06 | 23:38 | T5 | done | 7m20s | 9 | 13.2K  26% | 6.8 | 12.7 GB |  | 1m53s |

Artifacts: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`.
Interpretation: `bonsai eval analyze` writes `analysis.md`.
