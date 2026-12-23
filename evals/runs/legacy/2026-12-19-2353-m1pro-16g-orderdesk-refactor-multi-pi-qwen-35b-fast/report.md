# 2026-12-19-2353-m1pro-16g-orderdesk-refactor-multi-pi-qwen-35b-fast

- problem: `orderdesk-refactor` (multi-session)
- model: Qwen4 35B-A3B · UD-IQ2_XXS (`qwen-35b`), profile `fast` (48K, f16 KV, variant high)
- harness: pi
- source: source @ `9080650`
- status: **interrupted**, 5s wall clock
- bonsai 0.7.0, pi 1.8.0, Apple M1 Pro · 16 GB

## Checks

| check | result | summary |
|---|---|---|
| make test | pass | Ran 15 tests in 0.000s |
| hidden shop tests | FAIL (exit 1) | shop tests: 0 passed, 71 failed |

## Numbers

- sessions: 1 (0 failed); tasks done: 0/1
- tool calls: 0 (0 errors)
- tokens processed: 0 in, 0 out; peak context 0
- compactions: 0
- sessions ended at full context: 0
- memory: wired peak 11.7 GB, available at least 1.3 GB, swap +0.0 GB (peak 0.0 GB in use), model server footprint 1.5 GB, worst pressure normal
- power (the whole Mac): peak 15 W
- files changed: none

Artifacts: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`.
Interpretation: `bonsai eval analyze` writes `analysis.md`.
