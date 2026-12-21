# 2026-12-21-0153-m1pro-16g-parson-json-pointer-multi-pi-bonsai-fast

- problem: `parson-json-pointer` (multi-session)
- model: Ternary Bonsai 2.5 27B · PTQ1_0 (`bonsai`), profile `fast` (48K, f16 KV, variant high)
- harness: pi
- source: https://github.com/kgabis/parson.git @ `ec53fb6`
- status: **complete**, 1h33m wall clock
- bonsai 0.7.1, pi 1.8.0, Apple M1 Pro · 16 GB

## Checks

| check | result | summary |
|---|---|---|
| make test | pass | Tests passed: 413 |
| hidden pointer tests | pass | pointer tests: 44 passed, 0 failed |

## Numbers

- sessions: 6 (0 failed); tasks done: 6/6
- tool calls: 116 (1 errors)
- tokens processed: 71,168 in (+1,377,422 from cache), 51,897 out; peak context 31,954
- compactions: 0
- sessions ended at full context: 0
- session start-up (until the first answer, mostly prefill of the agent's prompt): 2m34s in total, 25s per session
- generation speed: 13.0 tokens/s on average
- model time: 1.1 h generating (51,897 tokens at 12.5 t/s), 25 min reading prompts (71,168 tokens) over 92 requests; tools ran 0 min
- generation speed by context (t/s): 0–16K 13.4, 16–24K 12.5, 24–32K 11.6
- thinking: 93% of the generated text was reasoning; 8 of 92 steps hit the reasoning budget, 0 stopped at the output limit
- memory: wired peak 10.5 GB, available at least 1.4 GB, swap +0.0 GB (peak 0.1 GB in use), model server footprint 4.3 GB, worst pressure normal
- power (the whole Mac): peak 46 W, average 41 W, 64 Wh
- files changed: parson.c, parson.h, tests.c

## Sessions

| # | started | task | result | time | tools | peak ctx | t/s | wired | swap | start-up |
|---|---|---|---|---|---|---|---|---|---|---|
| 01 | 01:53 | T0 | done | 13m25s | 12 | 19.6K  39% | 13.4 | 10.3 GB |  | 1m25s |
| 02 | 02:06 | T1 | done | 19m13s | 28 | 26.2K  53% | 12.6 | 10.4 GB |  | 14s |
| 03 | 02:26 | T2 | done | 13m06s | 18 | 18.8K  38% | 13.2 | 10.3 GB |  | 13s |
| 04 | 02:39 | T3 | done | 16m52s | 23 (1✗) | 24.5K  49% | 12.8 | 10.4 GB |  | 14s |
| 05 | 02:56 | T4 | done | 27m01s | 26 | 32.0K  65% | 12.3 | 10.5 GB |  | 13s |
| 06 | 03:23 | T5 | done | 4m05s | 9 | 10.8K  22% | 13.8 | 10.4 GB |  | 12s |

Artifacts: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`.
Interpretation: `bonsai eval analyze` writes `analysis.md`.
