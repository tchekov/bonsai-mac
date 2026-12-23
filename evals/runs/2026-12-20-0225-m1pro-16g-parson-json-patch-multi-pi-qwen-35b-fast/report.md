# 2026-12-20-0225-m1pro-16g-parson-json-patch-multi-pi-qwen-35b-fast

- problem: `parson-json-patch` (multi-session)
- model: Qwen4 35B-A3B · UD-IQ2_XXS (`qwen-35b`), profile `fast` (48K, f16 KV, variant high)
- harness: pi
- source: https://github.com/kgabis/parson.git @ `ec53fb6`
- status: **complete**, 5h39m wall clock
- bonsai 0.7.0, pi 1.8.0, Apple M1 Pro · 16 GB

## Checks

| check | result | summary |
|---|---|---|
| make test | pass | Tests passed: 846 |
| hidden patch tests | FAIL (exit 1) | patch tests: 123 passed, 1 failed |

## Numbers

- sessions: 18 (0 failed); tasks done: 15/15
- tool calls: 437 (11 errors)
- tokens processed: 536,411 in (+8,259,721 from cache), 208,493 out; peak context 40,874
- compactions: 0
- sessions ended at full context: 0
- session start-up (until the first answer, mostly prefill of the agent's prompt): 15m47s in total, 52s per session
- generation speed: 16.1 tokens/s on average
- model time: 3.6 h generating (208,493 tokens at 16.3 t/s), 1.9 h reading prompts (536,411 tokens) over 399 requests; tools ran 0 min
- generation speed by context (t/s): 0–16K 16.6, 16–24K 16.8, 24–32K 15.9, 32–40K 16.4, 40–48K 13.7
- thinking: 93% of the generated text was reasoning; 15 of 400 steps hit the reasoning budget, 0 stopped at the output limit
- memory: wired peak 11.9 GB, available at least 0.7 GB, swap +0.1 GB (peak 0.2 GB in use), model server footprint 2.0 GB, worst pressure warn
- power (the whole Mac): peak 39 W, average 28 W, 156 Wh
- files changed: parson.c, parson.h, test_asan, tests.c
- **outside the allowed files:** test_asan

## Sessions

| # | started | task | result | time | tools | peak ctx | t/s | wired | swap | start-up |
|---|---|---|---|---|---|---|---|---|---|---|
| 01 | 02:25 | T0 | done | 12m55s | 20 (2✗) | 22.7K  46% | 15.9 | 11.9 GB |  | 57s |
| 02 | 02:38 | T1 | done | 11m52s | 20 (1✗) | 27.0K  54% | 16.8 | 11.9 GB |  | 56s |
| 03 | 02:50 | T2 | done | 5m50s | 13 (1✗) | 14.8K  30% | 18.4 | 11.8 GB |  | 53s |
| 04 | 02:56 | T3 | done | 9m11s | 16 | 19.5K  39% | 17.1 | 11.9 GB |  | 54s |
| 05 | 03:05 | T4 | done | 28m16s | 32 (1✗) | 34.5K  70% | 15.8 | 11.9 GB |  | 1m00s |
| 06 | 03:33 | T5 | done | 31m51s | 50 (1✗) | 34.9K  70% | 15.5 | 11.9 GB |  | 55s |
| 07 | 04:05 | T6 | done | 16m38s | 19 | 30.5K  62% | 15.5 | 11.9 GB |  | 57s |
| 08 | 04:22 | T7 | done | 12m00s | 17 | 28.3K  57% | 16.6 | 11.9 GB |  | 57s |
| 09 | 04:34 | T8 | done | 17m15s | 21 | 33.2K  67% | 16.5 | 11.8 GB |  | 52s |
| 10 | 04:51 | T9 | done | 16m30s | 31 (1✗) | 30.5K  62% | 15.5 | 11.9 GB |  | 53s |
| 11 | 05:07 | T10 | done | 15m26s | 30 | 32.0K  65% | 16.1 | 11.8 GB |  | 54s |
| 12 | 05:23 | T11 | done | 12m57s | 19 | 27.7K  56% | 18.1 | 11.9 GB |  | 54s |
| 13 | 05:36 | T12 | continues | 32m13s | 20 | 34.6K  70% | 17.2 | 11.9 GB |  | 53s |
| 14 | 06:08 | T12 | done | 31m27s | 38 (2✗) | 38.1K  77% | 16.4 | 11.9 GB |  | 11s |
| 15 | 06:39 | T13 | continues | 40m06s | 40 (1✗) | 40.9K  83% | 15.1 | 11.9 GB |  | 59s |
| 16 | 07:20 | T13 | continues | 26m24s | 25 (1✗) | 34.8K  70% | 15.4 | 11.9 GB |  | 53s |
| 17 | 07:46 | T13 | done | 14m28s | 18 | 29.7K  60% | 14.8 | 11.9 GB |  | 49s |
| 18 | 08:00 | T14 | done | 4m05s | 8 | 15.0K  30% | 13.2 | 11.9 GB |  | 51s |

Artifacts: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`.
Interpretation: `bonsai eval analyze` writes `analysis.md`.
