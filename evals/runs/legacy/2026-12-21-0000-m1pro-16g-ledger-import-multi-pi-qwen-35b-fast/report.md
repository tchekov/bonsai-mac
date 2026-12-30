# ledger-import · qwen-35b UD-IQ2_XXS · fast

**15 of 20 hidden tests passed after 34 min.** The agent said it was finished.

- run: `2026-12-21-0000-m1pro-16g-ledger-import-multi-pi-qwen-35b-fast`, from suite `16g-repeats`
- model: Qwen4 35B-A3B · UD-IQ2_XXS, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `ledger-import` v1.0, from source @ `456aa5b`
- versions: bonsai 0.7.1, pi 1.8.0, llama-server 13368 (7b923e60a), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Ran 9 tests in 0.008s |
| hidden import checks | **fail** (exit 1) | ledger checks: 15 passed, 5 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `█▆▄▄▅▄▃` | 2m39s | 4m50s | 8m47s |
| peak ctx | `█▆▂▄▆▆▁` | 9.8K | 13.1K | 16.2K |
| speed | `▁▃▄▂▆█▅` | 18.4 t/s | 19.6 t/s | 21.2 t/s |
| wired | `█▃▂▂▁▂▁` | 11.6 GB | 11.8 GB | 12.2 GB |
| swap | `█▁▁▁▁▁▁` | +0.0 GB | +0.0 GB | +0.2 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired | swap |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 00:00 | T0 | done | 8m47s | 13 | 16.2K  32% | 18.4 | 12.2 GB | +0.2 |
| 02 | 00:09 | T1 | done | 5m41s | 16 (2✗) | 13.9K  28% | 19.1 | 11.8 GB |  |
| 03 | 00:14 | T2 | done | 3m29s | 12 | 10.8K  22% | 19.5 | 11.7 GB |  |
| 04 | 00:18 | T3 | done | 4m17s | 11 | 12.3K  25% | 18.7 | 11.7 GB |  |
| 05 | 00:22 | T4 | done | 4m51s | 12 | 14.5K  29% | 20.2 | 11.6 GB |  |
| 06 | 00:27 | T5 | done | 4m09s | 13 | 14.3K  29% | 21.2 | 11.7 GB |  |
| 07 | 00:31 | T6 | done | 2m39s | 6 | 9.8K  19% | 19.8 | 11.7 GB |  |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 7; 7/7 tasks done |
| time | 21 min writing, 12 min reading prompts, 0 min running tools |
| start-up | 39s per session until the first answer |
| speed | 19.5 tokens/s while writing |
| tokens | 24.9K written, 69.7K read and 677.6K from the cache |
| context | at most 16.2K of 48K; full in 0 sessions |
| thinking | 84% of the text outside tool calls; the reasoning budget cut off 1 of 76 steps, the output limit 0 |
| tool calls | 83, 2 failed |
| memory | wired at most 12.2 GB, available at least 0.7 GB, swap +0.2 GB (at most 0.2 GB), model server 1.9 GB, worst pressure warn |
| power, whole Mac | peak 36 W, average 30 W, 17 Wh |

## Files

- changed by the agent: ledger.py, tests/test_ledger.py
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
