# ledger-import · glimmer UD-IQ2_XXS · fast

**16 of 20 hidden tests passed after 1.9 h.** The agent said it was finished.

- run: `2026-12-22-0140-m1pro-16g-ledger-import-multi-pi-glimmer-fast`, from suite `16g-vague-prompt`
- model: Muse Glimmer 1.5 30B · UD-IQ2_XXS, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `ledger-import` v1.0, from source @ `456aa5b`
- versions: bonsai 0.7.1, pi 1.8.0, llama-server 13368 (7b923e60a), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Ran 21 tests in 0.443s |
| hidden import checks | **fail** (exit 1) | ledger checks: 16 passed, 4 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `█▇▅▆▆▅▅▄` | 8m35s | 14m22s | 21m54s |
| peak ctx | `▇▄▂██▆▆▁` | 14.1K | 16.4K | 17.9K |
| speed | `▁▇█▃▆▆▇▁` | 6.7 t/s | 7.1 t/s | 7.3 t/s |
| wired | `▁▁▄▂███▅` | 12.2 GB | 12.3 GB | 12.4 GB |
| swap | `▁▁▁▁█▁▁▁` | +0.0 GB | +0.0 GB | +0.1 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired | swap |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 01:40 | T0 | done | 21m54s | 16 | 17.6K  35% | 6.7 | 12.2 GB |  |
| 02 | 02:02 | T1 | done | 17m37s | 14 | 15.6K  31% | 7.2 | 12.2 GB |  |
| 03 | 02:19 | T2 | done | 11m31s | 14 | 14.6K  29% | 7.3 | 12.3 GB |  |
| 04 | 02:31 | T3 | done | 14m48s | 17 | 17.9K  36% | 6.9 | 12.3 GB |  |
| 05 | 02:46 | T4 | done | 16m13s | 13 | 17.7K  36% | 7.2 | 12.4 GB | +0.1 |
| 06 | 03:02 | T5 | done | 13m04s | 13 | 16.8K  34% | 7.1 | 12.4 GB |  |
| 07 | 03:15 | T6 | done | 11m14s | 10 | 16.9K  34% | 7.3 | 12.4 GB |  |
| 08 | 03:26 | T7 | done | 8m35s | 10 | 14.1K  28% | 6.7 | 12.3 GB |  |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 8; 8/8 tasks done |
| time | 1.4 h writing, 30 min reading prompts, 0 min running tools |
| start-up | 1m47s per session until the first answer |
| speed | 6.5 tokens/s while writing; by context: 6.6 at 0–16K, 6.5 at 16–24K |
| tokens | 33.2K written, 99.8K read and 952.2K from the cache |
| context | at most 17.9K of 48K; full in 0 sessions |
| thinking | 92% of the text outside tool calls; the reasoning budget cut off 0 of 85 steps, the output limit 0 |
| tool calls | 107, 0 failed |
| memory | wired at most 12.4 GB, available at least 0.6 GB, swap +0.1 GB (at most 0.3 GB), model server 1.4 GB, worst pressure warn |
| power, whole Mac | peak 42 W, average 39 W, 73 Wh |

## Files

- changed by the agent: README.md, ledger.py, tests/test_ledger.py
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
