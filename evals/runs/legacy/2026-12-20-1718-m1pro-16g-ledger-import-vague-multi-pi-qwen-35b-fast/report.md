# 2026-12-20-1718-m1pro-16g-ledger-import-vague-multi-pi-qwen-35b-fast

- problem: `ledger-import-vague` (multi-session)
- model: Qwen4 35B-A3B · UD-IQ2_XXS (`qwen-35b`), profile `fast` (48K, f16 KV, variant high)
- harness: pi
- source: source @ `456aa5b`
- status: **interrupted**, 6m50s wall clock
- bonsai 0.7.0, pi 1.8.0, Apple M1 Pro · 16 GB

## Checks

| check | result | summary |
|---|---|---|
| make test | pass | Ran 3 tests in 0.008s |
| hidden import checks | FAIL (exit 1) | ledger checks: 5 passed, 15 failed |

## Numbers

- sessions: 1 (0 failed); tasks done: 1/6
- tool calls: 7 (0 errors)
- tokens processed: 8,146 in (+33,431 from cache), 4,512 out; peak context 12,653
- compactions: 0
- sessions ended at full context: 0
- session start-up (until the first answer, mostly prefill of the agent's prompt): 56s in total, 56s per session
- generation speed: 16.8 tokens/s on average
- model time: 4 min generating (4,512 tokens at 17.1 t/s), 2 min reading prompts (8,146 tokens) over 6 requests; tools ran 0 min
- generation speed by context (t/s): 0–16K 17.1
- thinking: 92% of the generated text was reasoning; 1 of 6 steps hit the reasoning budget, 0 stopped at the output limit
- memory: wired peak 12.2 GB, available at least 0.8 GB, swap +0.1 GB (peak 0.1 GB in use), model server footprint 1.9 GB, worst pressure warn
- power (the whole Mac): peak 31 W, average 27 W, 2.96 Wh
- files changed: none

Artifacts: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`.
Interpretation: `bonsai eval analyze` writes `analysis.md`.
