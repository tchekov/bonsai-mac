# 2026-12-22-0509-m1pro-16g-semver-tests-single-pi-glimmer-fast

- problem: `semver-tests` (single-session)
- model: Muse Glimmer 1.5 30B · UD-IQ2_XXS (`glimmer`), profile `fast` (48K, f16 KV, variant high)
- harness: pi
- source: source @ `523c9df`
- status: **stopped** (the context is nearly full (43.4K)), 59m49s wall clock
- bonsai 0.7.1, pi 1.8.0, Apple M1 Pro · 16 GB

## Checks

| check | result | summary |
|---|---|---|
| make test | pass | Ran 0 tests in 0.000s |
| hidden bugs caught | FAIL (exit 1) | semver checks: 0 passed, 50 failed |

## Numbers

- sessions: 1 (1 failed); tasks done: n/a
- tool calls: 23 (0 errors)
- tokens processed: 23,525 in (+451,850 from cache), 19,894 out; peak context 43,398
- compactions: 0
- session start-up (until the first answer, mostly prefill of the agent's prompt): 1m24s in total, 1m24s per session
- generation speed: 6.6 tokens/s on average
- model time: 52 min generating (19,894 tokens at 6.4 t/s), 8 min reading prompts (23,525 tokens) over 22 requests; tools ran 0 min
- generation speed by context (t/s): 0–16K 6.6, 16–24K 6.5, 24–32K 6.3, 32–40K 6.2, 40–48K 6.1
- thinking: 97% of the generated text was reasoning; 0 of 22 steps hit the reasoning budget, 0 stopped at the output limit
- memory: wired peak 12.4 GB, available at least 0.8 GB, swap +0.0 GB (peak 0.3 GB in use), model server footprint 1.4 GB, worst pressure warn
- power (the whole Mac): peak 40 W, average 39 W, 39 Wh
- files changed: none

Artifacts: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`.
Interpretation: `bonsai eval analyze` writes `analysis.md`.
