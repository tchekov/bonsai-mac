# 2026-12-20-1905-m1pro-16g-parson-json-pointer-single-kilo-qwen-qwen3.8-27b

- problem: `parson-json-pointer` (single-session)
- model: `kilo/qwen/qwen3.8-27b` (variant high)
- harness: kilo
- source: https://github.com/kgabis/parson.git @ `ec53fb6`
- status: **complete**, 6m24s wall clock
- bonsai 0.7.0, kilo 7.9.0, Apple M1 Pro · 16 GB

## Checks

| check | result | summary |
|---|---|---|
| make test | pass | Tests passed: 408 |
| hidden pointer tests | pass | pointer tests: 44 passed, 0 failed |

## Numbers

- sessions: 1 (0 failed); tasks done: n/a
- tool calls: 26 (0 errors)
- tokens processed: 73,687 in (+817,536 from cache), 23,308 out; peak context 68,544
- compactions: 0
- cost: $0.19, as Kilo priced the requests
- session start-up (until the first answer, mostly prefill of the agent's prompt): 8s in total, 8s per session
- generation speed: 91.1 tokens/s on average
- thinking: 94% of the generated text was reasoning; 0 of 19 steps hit the reasoning budget, 0 stopped at the output limit
- memory: wired peak 2.6 GB, available at least 5.7 GB, swap +0.0 GB (peak 0.1 GB in use), worst pressure normal
- power (the whole Mac): peak 10 W, average 8 W, 0.83 Wh
- files changed: parson.c, parson.h, tests.c

Artifacts: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`.
Interpretation: `bonsai eval analyze` writes `analysis.md`.
