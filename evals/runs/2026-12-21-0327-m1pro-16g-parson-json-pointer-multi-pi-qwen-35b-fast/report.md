# 2026-12-21-0327-m1pro-16g-parson-json-pointer-multi-pi-qwen-35b-fast

- problem: `parson-json-pointer` (multi-session)
- model: Qwen4 35B-A3B · UD-IQ2_XXS (`qwen-35b`), profile `fast` (48K, f16 KV, variant high)
- harness: pi
- source: https://github.com/kgabis/parson.git @ `ec53fb6`
- status: **complete**, 43m46s wall clock
- bonsai 0.7.1, pi 1.8.0, Apple M1 Pro · 16 GB

## Checks

| check | result | summary |
|---|---|---|
| make test | pass | Tests passed: 431 |
| hidden pointer tests | FAIL (exit 1) | pointer tests: 43 passed, 1 failed |

## Numbers

- sessions: 5 (0 failed); tasks done: 5/5
- tool calls: 97 (6 errors)
- tokens processed: 65,964 in (+1,240,596 from cache), 34,989 out; peak context 26,229
- compactions: 0
- sessions ended at full context: 0
- session start-up (until the first answer, mostly prefill of the agent's prompt): 4m10s in total, 50s per session
- generation speed: 19.2 tokens/s on average
- model time: 30 min generating (34,989 tokens at 19.6 t/s), 13 min reading prompts (65,964 tokens) over 86 requests; tools ran 0 min
- generation speed by context (t/s): 0–16K 19.6, 16–24K 19.4, 24–32K 20.0
- thinking: 90% of the generated text was reasoning; 3 of 86 steps hit the reasoning budget, 0 stopped at the output limit
- memory: wired peak 11.6 GB, available at least 0.9 GB, swap +0.0 GB (peak 0.1 GB in use), model server footprint 1.9 GB, worst pressure warn
- power (the whole Mac): peak 33 W, average 28 W, 20 Wh
- files changed: parson.c, parson.h, tests.c

## Sessions

| # | started | task | result | time | tools | peak ctx | t/s | wired | swap | start-up |
|---|---|---|---|---|---|---|---|---|---|---|
| 01 | 03:27 | T0 | done | 6m12s | 13 | 14.7K  29% | 18.1 | 11.5 GB |  | 55s |
| 02 | 03:33 | T1 | done | 10m58s | 26 (1✗) | 25.2K  51% | 19.1 | 11.6 GB |  | 50s |
| 03 | 03:44 | T2 | done | 6m31s | 14 | 15.1K  30% | 19.6 | 11.5 GB |  | 49s |
| 04 | 03:51 | T3 | done | 13m45s | 30 (5✗) | 26.2K  53% | 19.5 | 11.5 GB |  | 48s |
| 05 | 04:04 | T4 | done | 6m07s | 14 | 16.3K  33% | 19.5 | 11.5 GB |  | 46s |

Artifacts: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`.
Interpretation: `bonsai eval analyze` writes `analysis.md`.
