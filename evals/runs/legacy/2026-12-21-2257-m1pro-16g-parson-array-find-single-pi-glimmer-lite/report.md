# 2026-12-21-2257-m1pro-16g-parson-array-find-single-pi-glimmer-lite

- problem: `parson-array-find` (single-session)
- model: Muse Glimmer 1.5 30B · UD-IQ2_XXS (`glimmer`), profile `lite` (48K, q4_0 KV, variant high)
- harness: pi
- source: https://github.com/kgabis/parson.git @ `ec53fb6`
- status: **complete**, 15m31s wall clock
- bonsai 0.7.1, pi 1.8.0, Apple M1 Pro · 16 GB

## Checks

| check | result | summary |
|---|---|---|
| make test | pass | Tests passed: 383 |
| hidden find tests | pass | find tests: 15 passed, 0 failed |

## Numbers

- sessions: 1 (0 failed); tasks done: n/a
- tool calls: 18 (0 errors)
- tokens processed: 13,717 in (+143,298 from cache), 4,195 out; peak context 17,900
- compactions: 0
- session start-up (until the first answer, mostly prefill of the agent's prompt): 1m04s in total, 1m04s per session
- generation speed: 6.6 tokens/s on average
- model time: 11 min generating (4,195 tokens at 6.3 t/s), 4 min reading prompts (13,717 tokens) over 13 requests; tools ran 0 min
- generation speed by context (t/s): 0–16K 6.3, 16–24K 6.2
- thinking: 78% of the generated text was reasoning; 0 of 13 steps hit the reasoning budget, 0 stopped at the output limit
- memory: wired peak 11.5 GB, available at least 1.3 GB, swap +0.0 GB (peak 0.0 GB in use), model server footprint 0.5 GB, worst pressure normal
- power (the whole Mac): peak 38 W, average 38 W, 9.61 Wh
- files changed: parson.c, parson.h, tests.c

Artifacts: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`.
Interpretation: `bonsai eval analyze` writes `analysis.md`.
