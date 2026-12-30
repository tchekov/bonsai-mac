# ledger-import · bonsai PTQ1_0 · fast

**13 of 20 hidden tests passed after 1.2 h.** The agent said it was finished.

- run: `2026-12-17-0046-m1pro-16g-ledger-import-multi-pi-bonsai-fast`, from suite `16g-vague-prompt`
- model: Ternary Bonsai 2.5 27B · PTQ1_0, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `ledger-import` v1.0, from source @ `456aa5b`
- versions: bonsai 0.6.0, pi 1.8.0, llama-server prismml 12368 (cefef7c9d), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Ran 8 tests in 0.012s |
| hidden import checks | **fail** (exit 1) | ledger checks: 13 passed, 7 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `▇▄▅▆▅█` | 7m26s | 12m17s | 17m33s |
| peak ctx | `▄▁▃▃▂█` | 14.7K | 18.3K | 24.0K |
| speed | `██▇▅▇▁` | 12.7 t/s | 13.2 t/s | 13.4 t/s |
| wired | `▆█▄▄▁▆` | 10.8 GB | 10.9 GB | 11.0 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 00:46 | T0 | done | 15m48s | 17 | 19.2K  39% | 13.3 | 10.9 GB |
| 02 | 01:02 | T1 | done | 7m26s | 12 | 14.7K  29% | 13.4 | 11.0 GB |
| 03 | 01:10 | T2 | done | 11m16s | 15 | 17.2K  35% | 13.2 | 10.9 GB |
| 04 | 01:21 | T3 | done | 12m40s | 16 | 18.0K  36% | 13.1 | 10.9 GB |
| 05 | 01:34 | T4 | done | 9m02s | 16 | 16.6K  33% | 13.3 | 10.8 GB |
| 06 | 01:43 | T5 | done | 17m33s | 22 (1✗) | 24.0K  48% | 12.7 | 10.9 GB |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 6; 6/6 tasks done |
| time | 58 min writing, 16 min reading prompts, 0 min running tools |
| start-up | 26s per session until the first answer |
| speed | 13.0 tokens/s while writing; by context: 13.3 at 0–16K, 12.6 at 16–24K |
| tokens | 45.3K written, 45.9K read and 1.0M from the cache |
| context | at most 24.0K of 48K; full in 0 sessions |
| thinking | 92% of the text outside tool calls; the reasoning budget cut off 9 of 79 steps, the output limit 0 |
| tool calls | 98, 1 failed |
| memory | wired at most 11.0 GB, available at least 1.6 GB, swap +0.0 GB (at most 0.3 GB), model server 4.1 GB, worst pressure normal |

## Files

- changed by the agent: ledger.py, tests/test_ledger.py
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
