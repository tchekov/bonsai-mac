# 2026-12-19-1244-m1pro-16g-parson-json-patch-multi-pi-qwen-35b-fast

- problem: `parson-json-patch` (multi-session)
- model: Qwen4 35B-A3B · UD-IQ2_XXS (`qwen-35b`), profile `fast` (48K, f16 KV, variant high)
- harness: pi
- source: https://github.com/kgabis/parson.git @ `ec53fb6`
- status: **complete**, 2h32m wall clock
- bonsai 0.6.0, pi 1.8.0, Apple M1 Pro · 16 GB

## Checks

| check | result | summary |
|---|---|---|
| make test | pass | Tests passed: 620 |
| hidden patch tests | FAIL (exit 1) | patch tests: 123 passed, 1 failed |

## Numbers

- sessions: 9 (0 failed); tasks done: 9/9
- tool calls: 191 (7 errors)
- tokens processed: 250,745 in (+3,403,094 from cache), 110,427 out; peak context 39,879
- compactions: 0
- sessions ended at full context: 0
- session start-up (until the first answer, mostly prefill of the agent's prompt): 7m50s in total, 52s per session
- generation speed: 18.1 tokens/s on average
- model time: 1.7 h generating (110,427 tokens at 18.3 t/s), 51 min reading prompts (250,745 tokens) over 175 requests; tools ran 0 min
- generation speed by context (t/s): 0–16K 18.6, 16–24K 18.8, 24–32K 17.6, 32–40K 18.5
- thinking: 94% of the generated text was reasoning; 8 of 175 steps hit the reasoning budget, 0 stopped at the output limit
- memory: wired peak 12.2 GB, available at least 0.7 GB, swap +0.1 GB (peak 0.2 GB in use), model server footprint 2.0 GB, worst pressure warn
- power (the whole Mac): peak 35 W, average 28 W, 69 Wh
- files changed: parson.c, parson.h, tests.c

## Sessions

| # | started | task | result | time | tools | peak ctx | t/s | wired | swap | start-up |
|---|---|---|---|---|---|---|---|---|---|---|
| 01 | 12:44 | T0 | done | 12m03s | 13 | 24.6K  49% | 19.8 | 11.8 GB |  | 56s |
| 02 | 12:56 | T1 | done | 15m44s | 22 | 31.0K  63% | 17.7 | 11.8 GB |  | 50s |
| 03 | 13:12 | T2 | done | 8m17s | 13 (2✗) | 17.3K  35% | 18.6 | 11.7 GB |  | 53s |
| 04 | 13:20 | T3 | done | 10m59s | 17 | 24.3K  49% | 18.2 | 11.7 GB |  | 52s |
| 05 | 13:31 | T4 | done | 28m56s | 31 (2✗) | 34.9K  71% | 17.5 | 11.8 GB |  | 50s |
| 06 | 14:00 | T5 | done | 17m08s | 21 | 32.5K  66% | 15.7 | 11.8 GB |  | 59s |
| 07 | 14:17 | T6 | done | 22m38s | 29 (1✗) | 34.8K  70% | 16.9 | 12.2 GB |  | 59s |
| 08 | 14:40 | T7 | done | 32m31s | 36 (2✗) | 39.9K  81% | 18.9 | 12.2 GB |  | 38s |
| 09 | 15:13 | T8 | done | 3m39s | 9 | 11.8K  24% | 19.4 | 11.8 GB |  | 49s |

Artifacts: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`.
Interpretation: `bonsai eval analyze` writes `analysis.md`.
