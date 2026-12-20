# 2026-12-20-1902-m1pro-16g-parson-array-find-single-kilo-qwen-qwen3.8-27b

- problem: `parson-array-find` (single-session)
- model: `kilo/qwen/qwen3.8-27b` (variant high)
- harness: kilo
- source: https://github.com/kgabis/parson.git @ `ec53fb6`
- status: **complete**, 2m53s wall clock
- bonsai 0.7.0, kilo 7.9.0, Apple M1 Pro · 16 GB

## Checks

| check | result | summary |
|---|---|---|
| make test | pass | Tests passed: 387 |
| hidden find tests | pass | find tests: 15 passed, 0 failed |

## Numbers

- sessions: 1 (0 failed); tasks done: n/a
- tool calls: 19 (0 errors)
- tokens processed: 70,881 in (+424,704 from cache), 8,097 out; peak context 40,225
- compactions: 0
- cost: $0.10, as Kilo priced the requests
- session start-up (until the first answer, mostly prefill of the agent's prompt): 10s in total, 10s per session
- generation speed: 81.5 tokens/s on average
- thinking: 89% of the generated text was reasoning; 0 of 16 steps hit the reasoning budget, 0 stopped at the output limit
- memory: wired peak 2.3 GB, available at least 6.2 GB, swap +0.0 GB (peak 0.1 GB in use), worst pressure normal
- power (the whole Mac): peak 6 W, average 6 W, 0.27 Wh
- files changed: parson.c, parson.h, tests.c

Artifacts: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`.
Interpretation: `bonsai eval analyze` writes `analysis.md`.
