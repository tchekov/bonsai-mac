# 2026-12-20-1912-m1pro-16g-parson-json-patch-single-kilo-qwen-qwen3.8-27b

- problem: `parson-json-patch` (single-session)
- model: `kilo/qwen/qwen3.8-27b` (variant high)
- harness: kilo
- source: https://github.com/kgabis/parson.git @ `ec53fb6`
- status: **complete**, 20m42s wall clock
- bonsai 0.7.0, kilo 7.9.0, Apple M1 Pro · 16 GB

## Checks

| check | result | summary |
|---|---|---|
| make test | pass | Tests passed: 638 |
| hidden patch tests | pass | patch tests: 124 passed, 0 failed |

## Numbers

- sessions: 1 (0 failed); tasks done: n/a
- tool calls: 47 (3 errors)
- tokens processed: 292,257 in (+4,044,416 from cache), 92,161 out; peak context 162,165
- compactions: 0
- cost: $0.83, as Kilo priced the requests
- session start-up (until the first answer, mostly prefill of the agent's prompt): 6s in total, 6s per session
- generation speed: 98.9 tokens/s on average
- thinking: 97% of the generated text was reasoning; 0 of 40 steps hit the reasoning budget, 0 stopped at the output limit
- memory: wired peak 3.2 GB, available at least 5.2 GB, swap +0.0 GB (peak 0.1 GB in use), worst pressure normal
- power (the whole Mac): peak 12 W, average 8 W, 2.72 Wh
- files changed: parson.c, parson.h, tests.c

Artifacts: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`.
Interpretation: `bonsai eval analyze` writes `analysis.md`.
