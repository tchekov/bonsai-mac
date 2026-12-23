# 2026-12-21-0548-m1pro-16g-parson-json-patch-single-pi-qwen-35b-long

- problem: `parson-json-patch` (single-session)
- model: Qwen4 35B-A3B · UD-IQ2_XXS (`qwen-35b`), profile `long` (96K, q4_0 KV, variant high)
- harness: pi
- source: https://github.com/kgabis/parson.git @ `ec53fb6`
- status: **stopped** (the context is nearly full (93.3K)), 1h06m wall clock
- bonsai 0.7.1, pi 1.8.0, Apple M1 Pro · 16 GB

## Checks

| check | result | summary |
|---|---|---|
| make test | pass | Tests passed: 376 |
| hidden patch tests | FAIL (exit 1) | patch tests: 123 passed, 1 failed |

## Numbers

- sessions: 1 (1 failed); tasks done: n/a
- tool calls: 75 (0 errors)
- tokens processed: 34,080 in (+3,840,226 from cache), 67,236 out; peak context 93,334
- compactions: 0
- session start-up (until the first answer, mostly prefill of the agent's prompt): 32s in total, 32s per session
- generation speed: 18.0 tokens/s on average
- model time: 58 min generating (67,236 tokens at 19.2 t/s), 8 min reading prompts (34,080 tokens) over 73 requests; tools ran 0 min
- generation speed by context (t/s): 0–16K 16.7, 16–24K 19.4, 24–32K 20.2, 32–40K 20.5, 40–48K 19.6, 48–64K 18.6, 64–96K 18.7
- thinking: 96% of the generated text was reasoning; 13 of 73 steps hit the reasoning budget, 0 stopped at the output limit
- memory: wired peak 10.4 GB, available at least 1.4 GB, swap +0.0 GB (peak 0.1 GB in use), model server footprint 1.5 GB, worst pressure normal
- power (the whole Mac): peak 34 W, average 31 W, 34 Wh
- files changed: parson-51f61143.o.tmp, parson-f0f60eec.o.tmp, parson.c, parson.h, tests.c
- **outside the allowed files:** parson-51f61143.o.tmp, parson-f0f60eec.o.tmp

Artifacts: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`.
Interpretation: `bonsai eval analyze` writes `analysis.md`.
