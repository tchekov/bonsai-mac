# 2026-12-22-0609-m1pro-16g-sales-report-single-pi-glimmer-fast

- problem: `sales-report` (single-session)
- model: Muse Glimmer 1.5 30B · UD-IQ2_XXS (`glimmer`), profile `fast` (48K, f16 KV, variant high)
- harness: pi
- source: source @ `b0abe71`
- status: **complete**, 33m58s wall clock
- bonsai 0.7.1, pi 1.8.0, Apple M1 Pro · 16 GB

## Checks

| check | result | summary |
|---|---|---|
| hidden report checks | FAIL (exit 1) | report checks: 14 passed, 11 failed |

## Numbers

- sessions: 1 (0 failed); tasks done: n/a
- tool calls: 13 (0 errors)
- tokens processed: 10,966 in (+159,594 from cache), 11,926 out; peak context 22,880
- compactions: 0
- session start-up (until the first answer, mostly prefill of the agent's prompt): 1m23s in total, 1m23s per session
- generation speed: 6.9 tokens/s on average
- model time: 31 min generating (11,926 tokens at 6.5 t/s), 3 min reading prompts (10,966 tokens) over 13 requests; tools ran 0 min
- generation speed by context (t/s): 0–16K 6.6, 16–24K 6.4
- thinking: 96% of the generated text was reasoning; 0 of 13 steps hit the reasoning budget, 0 stopped at the output limit
- memory: wired peak 12.5 GB, available at least 0.7 GB, swap +0.0 GB (peak 0.3 GB in use), model server footprint 1.4 GB, worst pressure warn
- power (the whole Mac): peak 40 W, average 39 W, 22 Wh
- files changed: analysis/generate_report.py, answers.json, report.md

Artifacts: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`.
Interpretation: `bonsai eval analyze` writes `analysis.md`.
