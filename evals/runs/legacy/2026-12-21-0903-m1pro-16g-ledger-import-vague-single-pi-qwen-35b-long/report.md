# 2026-12-21-0903-m1pro-16g-ledger-import-vague-single-pi-qwen-35b-long

- problem: `ledger-import-vague` (single-session)
- model: Qwen4 35B-A3B · UD-IQ2_XXS (`qwen-35b`), profile `long` (96K, q4_0 KV, variant high)
- harness: pi
- source: source @ `456aa5b`
- status: **complete**, 23m44s wall clock
- bonsai 0.7.1, pi 1.8.0, Apple M1 Pro · 16 GB

## Checks

| check | result | summary |
|---|---|---|
| make test | pass | Ran 8 tests in 0.016s |
| hidden import checks | FAIL (exit 1) | ledger checks: 18 passed, 2 failed |

## Numbers

- sessions: 1 (0 failed); tasks done: n/a
- tool calls: 31 (2 errors)
- tokens processed: 16,693 in (+414,243 from cache), 22,906 out; peak context 33,017
- compactions: 0
- session start-up (until the first answer, mostly prefill of the agent's prompt): 28s in total, 28s per session
- generation speed: 18.4 tokens/s on average
- model time: 20 min generating (22,906 tokens at 18.9 t/s), 3 min reading prompts (16,693 tokens) over 23 requests; tools ran 0 min
- generation speed by context (t/s): 0–16K 20.5, 16–24K 17.9, 24–32K 18.6, 32–40K 18.2
- thinking: 91% of the generated text was reasoning; 3 of 23 steps hit the reasoning budget, 0 stopped at the output limit
- memory: wired peak 10.8 GB, available at least 1.4 GB, swap +0.0 GB (peak 0.1 GB in use), model server footprint 1.4 GB, worst pressure warn
- power (the whole Mac): peak 35 W, average 32 W, 12 Wh
- files changed: README.md, ledger.py, tests/test_ledger.py

Artifacts: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`.
Interpretation: `bonsai eval analyze` writes `analysis.md`.
