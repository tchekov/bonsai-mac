# 2026-12-19-1716-m1pro-16g-parson-json-pointer-multi-pi-glimmer-fast

- problem: `parson-json-pointer` (multi-session)
- model: Muse Glimmer 1.5 30B · UD-IQ2_XXS (`glimmer`), profile `fast` (48K, f16 KV, variant high)
- harness: pi
- source: https://github.com/kgabis/parson.git @ `ec53fb6`
- status: **interrupted**, 34m16s wall clock
- bonsai 0.7.0, pi 1.8.0, Apple M1 Pro · 16 GB

## Checks

| check | result | summary |
|---|---|---|
| make test | pass | Tests passed: 375 |
| hidden pointer tests | FAIL (exit 1) | FAIL: pointer tests do not link (missing or misdeclared API?) |

## Numbers

- sessions: 3 (0 failed); tasks done: 2/7
- tool calls: 35 (0 errors)
- tokens processed: 33,753 in (+314,879 from cache), 9,208 out; peak context 22,686
- compactions: 0
- sessions ended at full context: 0
- session start-up (until the first answer, mostly prefill of the agent's prompt): 3m34s in total, 1m11s per session
- generation speed: 6.8 tokens/s on average
- model time: 24 min generating (9,208 tokens at 6.5 t/s), 10 min reading prompts (33,753 tokens) over 23 requests; tools ran 0 min
- generation speed by context (t/s): 0–16K 6.6, 16–24K 6.4
- thinking: 90% of the generated text was reasoning; 0 of 23 steps hit the reasoning budget, 0 stopped at the output limit
- memory: wired peak 12.4 GB, available at least 1.0 GB, swap +0.0 GB (peak 0.7 GB in use), model server footprint 1.4 GB, worst pressure normal
- power (the whole Mac): peak 42 W, average 41 W, 23 Wh
- files changed: parson.c, parson.h, tests.c

## Sessions

| # | started | task | result | time | tools | peak ctx | t/s | wired | swap | start-up |
|---|---|---|---|---|---|---|---|---|---|---|
| 01 | 17:16 | T0 | done | 19m01s | 14 | 22.7K  46% | 6.6 | 12.4 GB |  | 1m48s |
| 02 | 17:35 | T1 | done | 15m04s | 21 | 20.1K  40% | 7.0 | 12.4 GB |  | 1m45s |
| 03 | 17:50 | T2 | interrupted | 9s | 0 | 0 |  | 12.4 GB |  |  |

Artifacts: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`.
Interpretation: `bonsai eval analyze` writes `analysis.md`.
