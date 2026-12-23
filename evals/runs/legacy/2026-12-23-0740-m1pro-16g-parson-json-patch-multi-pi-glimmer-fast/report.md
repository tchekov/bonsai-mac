# 2026-12-23-0740-m1pro-16g-parson-json-patch-multi-pi-glimmer-fast

- problem: `parson-json-patch` (multi-session)
- model: Muse Glimmer 1.5 30B · UD-IQ2_XXS (`glimmer`), profile `fast` (48K, f16 KV, variant high)
- harness: pi
- source: https://github.com/kgabis/parson.git @ `ec53fb6`
- status: **interrupted**, 38m42s wall clock
- bonsai 0.7.1, pi 1.11.0, Apple M1 Pro · 16 GB

## Checks

| check | result | summary |
|---|---|---|
| make test | pass | Tests passed: 362 |
| hidden patch tests | FAIL (exit 1) | FAIL: patch tests do not link (missing or misdeclared API?) |

## Numbers

- sessions: 2 (0 failed); tasks done: 1/8
- tool calls: 30 (0 errors)
- tokens processed: 30,696 in (+214,832 from cache), 10,575 out; peak context 22,983
- compactions: 0
- sessions ended at full context: 0
- session start-up (until the first answer, mostly prefill of the agent's prompt): 3m31s in total, 1m45s per session
- generation speed: 6.8 tokens/s on average
- model time: 27 min generating (10,575 tokens at 6.5 t/s), 9 min reading prompts (30,696 tokens) over 18 requests; tools ran 0 min
- generation speed by context (t/s): 0–16K 6.6, 16–24K 6.4
- thinking: 93% of the generated text was reasoning; 0 of 18 steps hit the reasoning budget, 0 stopped at the output limit
- memory: wired peak 13.1 GB, available at least 0.5 GB, swap +0.3 GB (peak 1.5 GB in use), model server footprint 1.4 GB, worst pressure warn
- power (the whole Mac): peak 41 W, average 39 W, 25 Wh
- files changed: parson.h

## Sessions

| # | started | task | result | time | tools | peak ctx | t/s | wired | swap | start-up |
|---|---|---|---|---|---|---|---|---|---|---|
| 01 | 07:40 | T0 | done | 25m46s | 12 | 23.0K  46% | 6.7 | 13.1 GB | +0.3 | 1m48s |
| 02 | 08:06 | T1 | interrupted | 12m54s | 18 | 18.3K  37% | 6.8 | 12.8 GB |  | 1m42s |

Artifacts: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`.
Interpretation: `bonsai eval analyze` writes `analysis.md`.
