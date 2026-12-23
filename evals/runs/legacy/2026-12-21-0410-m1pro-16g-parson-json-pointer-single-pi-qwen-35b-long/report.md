# 2026-12-21-0410-m1pro-16g-parson-json-pointer-single-pi-qwen-35b-long

- problem: `parson-json-pointer` (single-session)
- model: Qwen4 35B-A3B · UD-IQ2_XXS (`qwen-35b`), profile `long` (96K, q4_0 KV, variant high)
- harness: pi
- source: https://github.com/kgabis/parson.git @ `ec53fb6`
- status: **complete**, 54m20s wall clock
- bonsai 0.7.1, pi 1.8.0, Apple M1 Pro · 16 GB

## Checks

| check | result | summary |
|---|---|---|
| make test | pass | Tests passed: 409 |
| hidden pointer tests | pass | pointer tests: 44 passed, 0 failed |

## Numbers

- sessions: 1 (0 failed); tasks done: n/a
- tool calls: 61 (4 errors)
- tokens processed: 31,634 in (+2,729,210 from cache), 53,345 out; peak context 80,625
- compactions: 0
- session start-up (until the first answer, mostly prefill of the agent's prompt): 35s in total, 35s per session
- generation speed: 18.1 tokens/s on average
- model time: 47 min generating (53,345 tokens at 19.0 t/s), 7 min reading prompts (31,634 tokens) over 61 requests; tools ran 0 min
- generation speed by context (t/s): 0–16K 17.2, 16–24K 19.5, 24–32K 19.0, 32–40K 19.4, 40–48K 19.3, 48–64K 20.2, 64–96K 17.6
- thinking: 96% of the generated text was reasoning; 11 of 61 steps hit the reasoning budget, 0 stopped at the output limit
- memory: wired peak 10.4 GB, available at least 1.5 GB, swap +0.0 GB (peak 0.1 GB in use), model server footprint 1.5 GB, worst pressure normal
- power (the whole Mac): peak 34 W, average 30 W, 28 Wh
- files changed: parson.c, parson.h, tests.c

Artifacts: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`.
Interpretation: `bonsai eval analyze` writes `analysis.md`.
