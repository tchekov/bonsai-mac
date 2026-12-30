# semver-tests · bonsai Q2_0 · fast

**48 of 50 hidden tests passed after 3.1 h.** The agent said it was finished.

- run: `2026-12-10-0341-m1pro-16g-semver-tests-multi-pi-fast`, from suite `16g-breadth`
- model: Ternary Bonsai 2.5 27B · Q2_0, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `semver-tests` v1.0, from source @ `523c9df`
- versions: bonsai 0.5.1, pi 1.8.0, Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Ran 166 tests in 0.006s |
| hidden bugs caught | **fail** (exit 1) | semver checks: 48 passed, 2 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `▄▃▄▄▇▄██▄` | 11m05s | 20m30s | 35m43s |
| peak ctx | `▂▁▂▂▇▃██▂` | 14.8K | 21.1K | 31.4K |
| speed | `███▇▂▇▁▁▆` | 8.0 t/s | 8.4 t/s | 8.6 t/s |
| wired | `▂▂█▁▄▃▃▂▁` | 12.2 GB | 12.2 GB | 12.3 GB |
| swap | `▁▁▁▁█▁▁▁▁` | +0.0 GB | +0.0 GB | +0.1 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired | swap |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 03:41 | T0 | done | 14m35s | 12 (1✗) | 16.3K  33% | 8.6 | 12.2 GB |  |
| 02 | 03:56 | T1 | done | 11m05s | 10 | 14.8K  30% | 8.5 | 12.2 GB |  |
| 03 | 04:07 | T2 | done | 14m08s | 11 | 16.3K  33% | 8.5 | 12.3 GB |  |
| 04 | 04:21 | T3 | done | 13m45s | 13 | 16.5K  33% | 8.5 | 12.2 GB |  |
| 05 | 04:35 | T4 | done | 31m09s | 17 | 27.9K  56% | 8.1 | 12.2 GB | +0.1 |
| 06 | 05:06 | T5 | done | 16m42s | 15 | 19.0K  38% | 8.5 | 12.2 GB |  |
| 07 | 05:23 | T6 | done | 33m55s | 19 | 30.4K  61% | 8.0 | 12.2 GB |  |
| 08 | 05:57 | T7 | done | 35m43s | 19 (2✗) | 31.4K  63% | 8.0 | 12.2 GB |  |
| 09 | 06:32 | T8 | done | 13m32s | 19 (1✗) | 17.7K  36% | 8.4 | 12.2 GB |  |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 9; 9/9 tasks done |
| time | 2.6 h writing, 30 min reading prompts, 0 min running tools |
| start-up | 28s per session until the first answer |
| speed | 8.2 tokens/s while writing; by context: 8.5 at 0–16K, 8.2 at 16–24K, 7.7 at 24–32K |
| tokens | 75.8K written, 103.4K read and 1.5M from the cache |
| context | at most 31.4K of 48K; full in 0 sessions |
| thinking | 92% of the text outside tool calls; the reasoning budget cut off 11 of 101 steps, the output limit 0 |
| tool calls | 135, 4 failed |
| memory | wired at most 12.3 GB, available at least 0.7 GB, swap +0.1 GB (at most 0.5 GB), model server 4.2 GB, worst pressure warn |

## Files

- changed by the agent: tests/test_bump.py, tests/test_compare.py, tests/test_parse.py, tests/test_range.py, tests/test_range_hyphen.py, tests/test_range_prerelease.py, tests/test_range_tilde_caret.py, tests/test_satisfying.py
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
