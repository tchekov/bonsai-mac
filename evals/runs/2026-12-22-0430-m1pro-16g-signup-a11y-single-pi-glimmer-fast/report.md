# 2026-12-22-0430-m1pro-16g-signup-a11y-single-pi-glimmer-fast

- problem: `signup-a11y` (single-session)
- model: Muse Glimmer 1.5 30B · UD-IQ2_XXS (`glimmer`), profile `fast` (48K, f16 KV, variant high)
- harness: pi
- source: source @ `5c4869a`
- status: **complete**, 39m26s wall clock
- bonsai 0.7.1, pi 1.8.0, Apple M1 Pro · 16 GB

## Checks

| check | result | summary |
|---|---|---|
| node tests | pass | ℹ tests 27 |
| hidden signup checks | pass | signup checks: 35 passed, 0 failed |

## Numbers

- sessions: 1 (0 failed); tasks done: n/a
- tool calls: 19 (0 errors)
- tokens processed: 7,497 in (+168,534 from cache), 14,466 out; peak context 21,950
- compactions: 0
- session start-up (until the first answer, mostly prefill of the agent's prompt): 1m13s in total, 1m13s per session
- generation speed: 7.0 tokens/s on average
- model time: 37 min generating (14,466 tokens at 6.5 t/s), 2 min reading prompts (7,497 tokens) over 14 requests; tools ran 0 min
- generation speed by context (t/s): 0–16K 6.5, 16–24K 6.4
- thinking: 94% of the generated text was reasoning; 0 of 14 steps hit the reasoning budget, 0 stopped at the output limit
- memory: wired peak 12.4 GB, available at least 0.8 GB, swap +0.0 GB (peak 0.3 GB in use), model server footprint 1.4 GB, worst pressure warn
- power (the whole Mac): peak 40 W, average 39 W, 26 Wh
- files changed: app.js, index.html, styles.css, test/validate.test.js, validate.js

Artifacts: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`.
Interpretation: `bonsai eval analyze` writes `analysis.md`.
