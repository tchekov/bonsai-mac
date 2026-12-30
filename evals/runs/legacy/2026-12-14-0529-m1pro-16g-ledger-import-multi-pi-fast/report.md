# ledger-import · bonsai Q2_0 · fast

**13 of 20 hidden tests passed after 1.4 h.** The agent said it was finished.

- run: `2026-12-14-0529-m1pro-16g-ledger-import-multi-pi-fast`
- model: Ternary Bonsai 2.5 27B · Q2_0, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `ledger-import` v1.0, from source @ `456aa5b`
- versions: bonsai 0.6.0, pi 1.8.0, Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Ran 9 tests in 0.007s |
| hidden import checks | **fail** (exit 1) | ledger checks: 13 passed, 7 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `▇▃▄▅▄█▅` | 7m10s | 12m18s | 20m12s |
| peak ctx | `▄▁▂▃▂█▄` | 11.8K | 15.5K | 22.4K |
| speed | `▆█▇▆▇▁▅` | 8.2 t/s | 8.5 t/s | 8.7 t/s |
| wired | `▇▅█▇▁▂▂` | 12.7 GB | 12.7 GB | 12.8 GB |
| swap | `▁▁█▄▁▁▁` | +0.0 GB | +0.0 GB | +0.1 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 05:29 | T0 | done | 18m18s | 10 (1✗) | 16.6K  33% | 8.6 | 12.8 GB |
| 02 | 05:47 | T1 | done | 7m10s | 14 | 11.8K  24% | 8.7 | 12.7 GB |
| 03 | 05:54 | T2 | done | 8m16s | 12 | 12.7K  25% | 8.6 | 12.8 GB |
| 04 | 06:02 | T3 | done | 11m04s | 11 | 14.2K  28% | 8.6 | 12.8 GB |
| 05 | 06:13 | T4 | done | 8m56s | 13 | 14.0K  28% | 8.6 | 12.7 GB |
| 06 | 06:22 | T5 | done | 20m12s | 20 | 22.4K  45% | 8.2 | 12.7 GB |
| 07 | 06:43 | T6 | done | 12m11s | 11 | 16.6K  33% | 8.5 | 12.7 GB |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 7; 7/7 tasks done |
| time | 1.2 h writing, 15 min reading prompts, 0 min running tools |
| start-up | 37s per session until the first answer |
| speed | 8.4 tokens/s while writing; by context: 8.5 at 0–16K, 8.2 at 16–24K |
| tokens | 35.7K written, 54.2K read and 747.4K from the cache |
| context | at most 22.4K of 48K; full in 0 sessions |
| thinking | 90% of the text outside tool calls; the reasoning budget cut off 4 of 69 steps, the output limit 0 |
| tool calls | 91, 1 failed |
| memory | wired at most 12.8 GB, available at least 0.6 GB, swap +0.1 GB (at most 0.8 GB), model server 4.2 GB, worst pressure warn |

## Files

- changed by the agent: ledger.py, tests/test_ledger.py
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
