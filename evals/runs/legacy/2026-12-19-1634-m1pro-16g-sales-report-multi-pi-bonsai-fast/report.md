# 2026-12-19-1634-m1pro-16g-sales-report-multi-pi-bonsai-fast

- problem: `sales-report` (multi-session)
- model: Ternary Bonsai 2.5 27B · PTQ1_0 (`bonsai`), profile `fast` (48K, f16 KV, variant high)
- harness: pi
- source: source @ `b0abe71`
- status: **interrupted**, 3s wall clock
- bonsai 0.6.0, pi 1.8.0, Apple M1 Pro · 16 GB

## Checks

| check | result | summary |
|---|---|---|
| hidden report checks | FAIL (exit 1) | report checks: 0 passed, 25 failed |

## Numbers

- no session logs were recorded for this run
- files changed: none

Artifacts: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`.
Interpretation: `bonsai eval analyze` writes `analysis.md`.
