# 2026-12-22-0335-m1pro-16g-parson-array-find-single-pi-glimmer-fast

- problem: `parson-array-find` (single-session)
- model: Muse Glimmer 1.5 30B · UD-IQ2_XXS (`glimmer`), profile `fast` (48K, f16 KV, variant high)
- harness: pi
- source: https://github.com/kgabis/parson.git @ `ec53fb6`
- status: **complete**, 21m59s wall clock
- bonsai 0.7.1, pi 1.8.0, Apple M1 Pro · 16 GB

## Checks

| check | result | summary |
|---|---|---|
| make test | pass | Tests passed: 408 |
| hidden find tests | pass | find tests: 15 passed, 0 failed |

## Numbers

- sessions: 1 (0 failed); tasks done: n/a
- tool calls: 17 (0 errors)
- tokens processed: 23,215 in (+271,288 from cache), 5,671 out; peak context 28,872
- compactions: 0
- session start-up (until the first answer, mostly prefill of the agent's prompt): 1m03s in total, 1m03s per session
- generation speed: 7.2 tokens/s on average
- model time: 15 min generating (5,671 tokens at 6.4 t/s), 7 min reading prompts (23,215 tokens) over 15 requests; tools ran 0 min
- generation speed by context (t/s): 0–16K 6.8, 16–24K 6.4, 24–32K 6.4
- thinking: 88% of the generated text was reasoning; 0 of 15 steps hit the reasoning budget, 0 stopped at the output limit
- memory: wired peak 12.3 GB, available at least 0.8 GB, swap +0.0 GB (peak 0.3 GB in use), model server footprint 1.4 GB, worst pressure normal
- power (the whole Mac): peak 39 W, average 38 W, 14 Wh
- files changed: parson.c, parson.h, tests.c

Artifacts: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`.
Interpretation: `bonsai eval analyze` writes `analysis.md`.
