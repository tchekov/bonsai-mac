# 2026-12-21-0132-m1pro-16g-sales-report-single-pi-qwen-35b-fast

- problem: `sales-report` (single-session)
- model: Qwen4 35B-A3B · UD-IQ2_XXS (`qwen-35b`), profile `fast` (48K, f16 KV, variant high)
- harness: pi
- source: source @ `b0abe71`
- status: **stopped** (the context is nearly full (43.5K)), 20m25s wall clock
- bonsai 0.7.1, pi 1.8.0, Apple M1 Pro · 16 GB

## Checks

| check | result | summary |
|---|---|---|
| hidden report checks | pass | report checks: 25 passed, 0 failed |

## Numbers

- sessions: 1 (1 failed); tasks done: n/a
- tool calls: 25 (4 errors)
- tokens processed: 23,131 in (+498,850 from cache), 20,710 out; peak context 43,458
- compactions: 0
- session start-up (until the first answer, mostly prefill of the agent's prompt): 41s in total, 41s per session
- generation speed: 19.1 tokens/s on average
- model time: 17 min generating (20,710 tokens at 19.9 t/s), 3 min reading prompts (23,131 tokens) over 25 requests; tools ran 0 min
- generation speed by context (t/s): 0–16K 20.2, 24–32K 19.2, 32–40K 19.5, 40–48K 20.5
- thinking: 95% of the generated text was reasoning; 0 of 25 steps hit the reasoning budget, 0 stopped at the output limit
- memory: wired peak 11.7 GB, available at least 1.0 GB, swap +0.0 GB (peak 0.1 GB in use), model server footprint 1.9 GB, worst pressure warn
- power (the whole Mac): peak 36 W, average 33 W, 11 Wh
- files changed: analysis/report.py, answers.json, report.md

Artifacts: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`.
Interpretation: `bonsai eval analyze` writes `analysis.md`.
