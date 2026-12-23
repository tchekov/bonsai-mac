# 2026-12-21-2313-m1pro-16g-parson-array-find-multi-pi-glimmer-fast

- problem: `parson-array-find` (multi-session)
- model: Muse Glimmer 1.5 30B · UD-IQ2_XXS (`glimmer`), profile `fast` (48K, f16 KV, variant high)
- harness: pi
- source: https://github.com/kgabis/parson.git @ `ec53fb6`
- status: **complete**, 56m40s wall clock
- bonsai 0.7.1, pi 1.8.0, Apple M1 Pro · 16 GB

## Checks

| check | result | summary |
|---|---|---|
| make test | pass | Tests passed: 419 |
| hidden find tests | pass | find tests: 15 passed, 0 failed |

## Numbers

- sessions: 4 (0 failed); tasks done: 4/4
- tool calls: 56 (0 errors)
- tokens processed: 79,924 in (+420,071 from cache), 12,530 out; peak context 20,333
- compactions: 0
- sessions ended at full context: 0
- session start-up (until the first answer, mostly prefill of the agent's prompt): 7m02s in total, 1m45s per session
- generation speed: 6.9 tokens/s on average
- model time: 32 min generating (12,530 tokens at 6.5 t/s), 24 min reading prompts (79,924 tokens) over 38 requests; tools ran 0 min
- generation speed by context (t/s): 0–16K 6.6, 16–24K 6.4
- thinking: 87% of the generated text was reasoning; 0 of 38 steps hit the reasoning budget, 0 stopped at the output limit
- memory: wired peak 12.6 GB, available at least 0.6 GB, swap +0.1 GB (peak 0.1 GB in use), model server footprint 1.4 GB, worst pressure warn
- power (the whole Mac): peak 47 W, average 39 W, 36 Wh
- files changed: parson.c, parson.h, tests.c

## Sessions

| # | started | task | result | time | tools | peak ctx | t/s | wired | swap | start-up |
|---|---|---|---|---|---|---|---|---|---|---|
| 01 | 23:13 | T0 | done | 14m32s | 14 | 17.6K  35% | 6.9 | 12.0 GB |  | 1m46s |
| 02 | 23:27 | T1 | done | 10m55s | 17 | 17.1K  34% | 6.8 | 11.9 GB |  | 1m47s |
| 03 | 23:38 | T2 | done | 11m06s | 10 | 17.8K  36% | 7.2 | 11.9 GB |  | 1m46s |
| 04 | 23:49 | T3 | done | 19m59s | 15 | 20.3K  41% | 6.8 | 12.6 GB | +0.1 | 1m42s |

Artifacts: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`.
Interpretation: `bonsai eval analyze` writes `analysis.md`.
