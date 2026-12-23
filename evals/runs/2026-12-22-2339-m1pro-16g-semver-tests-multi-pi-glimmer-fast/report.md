# 2026-12-22-2339-m1pro-16g-semver-tests-multi-pi-glimmer-fast

- problem: `semver-tests` (multi-session)
- model: Muse Glimmer 1.5 30B · UD-IQ2_XXS (`glimmer`), profile `fast` (48K, f16 KV, variant high)
- harness: pi
- source: source @ `523c9df`
- status: **complete**, 5h26m wall clock
- bonsai 0.7.1, pi 1.11.0, Apple M1 Pro · 16 GB

## Checks

| check | result | summary |
|---|---|---|
| make test | pass | Ran 250 tests in 0.043s |
| hidden bugs caught | pass | semver checks: 50 passed, 0 failed |

## Numbers

- sessions: 13 (0 failed); tasks done: 13/13
- tool calls: 174 (4 errors)
- tokens processed: 246,053 in (+2,150,019 from cache), 96,640 out; peak context 29,223
- compactions: 0
- sessions ended at full context: 0
- session start-up (until the first answer, mostly prefill of the agent's prompt): 23m26s in total, 1m48s per session
- generation speed: 6.9 tokens/s on average
- model time: 4.2 h generating (96,640 tokens at 6.4 t/s), 1.2 h reading prompts (246,053 tokens) over 133 requests; tools ran 0 min
- generation speed by context (t/s): 0–16K 6.6, 16–24K 6.4, 24–32K 6.4
- thinking: 91% of the generated text was reasoning; 0 of 133 steps hit the reasoning budget, 0 stopped at the output limit
- memory: wired peak 12.7 GB, available at least 0.6 GB, swap +0.2 GB (peak 1.5 GB in use), model server footprint 1.4 GB, worst pressure warn
- power (the whole Mac): peak 42 W, average 39 W, 210 Wh
- files changed: tests/test_range_basic.py, tests/test_range_hyphen.py, tests/test_range_malformed.py, tests/test_range_partial.py, tests/test_range_prerelease.py, tests/test_range_tilde_caret.py, tests/test_readme_examples.py, tests/test_satisfying.py, tests/test_version_bump.py, tests/test_version_compare.py, tests/test_version_parse.py, tests/test_version_parse_reject.py

## Sessions

| # | started | task | result | time | tools | peak ctx | t/s | wired | swap | start-up |
|---|---|---|---|---|---|---|---|---|---|---|
| 01 | Tue 23:39 | T0 | done | 16m01s | 12 | 14.2K  28% | 6.8 | 12.6 GB | +0.2 | 1m46s |
| 02 | Tue 23:55 | T1 | done | 19m12s | 13 | 16.7K  34% | 7.3 | 12.5 GB |  | 1m47s |
| 03 | Wed 00:14 | T2 | done | 27m33s | 15 (1✗) | 26.6K  54% | 6.8 | 12.5 GB | +0.1 | 1m53s |
| 04 | Wed 00:41 | T3 | done | 29m37s | 14 (1✗) | 29.1K  59% | 7.3 | 12.6 GB |  | 1m42s |
| 05 | Wed 01:11 | T4 | done | 16m59s | 10 | 19.3K  39% | 7.1 | 12.5 GB |  | 1m42s |
| 06 | Wed 01:28 | T5 | done | 24m17s | 13 | 25.9K  52% | 7.0 | 12.7 GB |  | 1m43s |
| 07 | Wed 01:52 | T6 | done | 25m12s | 11 | 26.4K  53% | 6.9 | 12.5 GB |  | 1m54s |
| 08 | Wed 02:18 | T7 | done | 32m42s | 13 | 29.2K  59% | 6.9 | 12.6 GB | +0.1 | 1m46s |
| 09 | Wed 02:50 | T8 | done | 28m27s | 11 | 27.7K  56% | 6.6 | 12.6 GB |  | 1m45s |
| 10 | Wed 03:19 | T9 | done | 20m48s | 14 | 25.1K  51% | 6.9 | 12.6 GB |  | 2m07s |
| 11 | Wed 03:40 | T10 | done | 33m14s | 18 (2✗) | 29.1K  59% | 6.9 | 12.7 GB | +0.1 | 1m46s |
| 12 | Wed 04:13 | T11 | done | 24m50s | 12 | 23.4K  47% | 7.0 | 12.6 GB |  | 1m48s |
| 13 | Wed 04:38 | T12 | done | 27m07s | 18 | 27.9K  56% | 6.7 | 12.7 GB |  | 1m41s |

Artifacts: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`.
Interpretation: `bonsai eval analyze` writes `analysis.md`.
