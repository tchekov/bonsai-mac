# ledger-import · bonsai PTQ1_0 · fast

**14 of 20 hidden tests passed after 58 min.** The agent said it was finished.

- run: `2026-12-21-0034-m1pro-16g-ledger-import-multi-pi-bonsai-fast`, from suite `16g-repeats`
- model: Ternary Bonsai 2.5 27B · PTQ1_0, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `ledger-import` v1.0, from source @ `456aa5b`
- versions: bonsai 0.7.1, pi 1.8.0, llama-server prismml 12368 (cefef7c9d), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Ran 9 tests in 0.014s |
| hidden import checks | **fail** (exit 1) | ledger checks: 14 passed, 6 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `█▄▄▅▆▆` | 5m58s | 9m42s | 15m14s |
| peak ctx | `█▁▁▄█▇` | 12.1K | 16.1K | 19.3K |
| speed | `▄██▄▂▁` | 13.1 t/s | 13.4 t/s | 13.7 t/s |
| wired | `█▁▁▂▂▇` | 10.2 GB | 10.5 GB | 11.1 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 00:34 | T0 | done | 15m14s | 14 | 19.3K  39% | 13.3 | 11.1 GB |
| 02 | 00:49 | T1 | done | 6m14s | 12 | 12.1K  24% | 13.7 | 10.2 GB |
| 03 | 00:55 | T2 | done | 5m58s | 12 | 12.4K  25% | 13.7 | 10.2 GB |
| 04 | 01:01 | T3 | done | 8m16s | 14 | 15.5K  31% | 13.3 | 10.3 GB |
| 05 | 01:10 | T4 | done | 11m49s | 15 (2✗) | 19.1K  38% | 13.1 | 10.4 GB |
| 06 | 01:22 | T5 | done | 10m42s | 13 | 18.0K  36% | 13.1 | 10.9 GB |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 6; 6/6 tasks done |
| time | 42 min writing, 16 min reading prompts, 0 min running tools |
| start-up | 25s per session until the first answer |
| speed | 13.1 tokens/s while writing; by context: 13.3 at 0–16K, 12.7 at 16–24K |
| tokens | 32.9K written, 48.8K read and 680.8K from the cache |
| context | at most 19.3K of 48K; full in 0 sessions |
| thinking | 91% of the text outside tool calls; the reasoning budget cut off 4 of 62 steps, the output limit 0 |
| tool calls | 80, 2 failed |
| memory | wired at most 11.1 GB, available at least 1.6 GB, swap +0.0 GB (at most 0.2 GB), model server 4.1 GB, worst pressure normal |
| power, whole Mac | peak 46 W, average 42 W, 40 Wh |

## Files

- changed by the agent: ledger.py, tests/test_ledger.py
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
