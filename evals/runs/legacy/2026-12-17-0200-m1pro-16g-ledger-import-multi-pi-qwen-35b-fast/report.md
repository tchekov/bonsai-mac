# ledger-import · qwen-35b UD-IQ2_XXS · fast

**17 of 20 hidden tests passed after 55 min.** The agent said it was finished.

- run: `2026-12-17-0200-m1pro-16g-ledger-import-multi-pi-qwen-35b-fast`, from suite `16g-vague-prompt`
- model: Qwen4 35B-A3B · UD-IQ2_XXS, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `ledger-import` v1.0, from source @ `456aa5b`
- versions: bonsai 0.6.0, pi 1.8.0, llama-server 13368 (7b923e60a), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Ran 13 tests in 0.552s |
| hidden import checks | **fail** (exit 1) | ledger checks: 17 passed, 3 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `▇▃▃▃▃▆█▅` | 3m04s | 6m52s | 12m33s |
| peak ctx | `▅▁▂▂▂▅█▄` | 9.3K | 15.4K | 25.0K |
| speed | `█▂▄▄█▅▁▄` | 16.6 t/s | 17.2 t/s | 17.7 t/s |
| wired | `▃▂▂▁▃▆▄█` | 12.0 GB | 12.0 GB | 12.1 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 02:01 | T0 | done | 10m48s | 15 | 18.3K  37% | 17.7 | 12.0 GB |
| 02 | 02:11 | T1 | done | 3m04s | 9 | 9.3K  18% | 16.8 | 12.0 GB |
| 03 | 02:14 | T2 | done | 3m54s | 11 | 11.0K  22% | 17.1 | 12.0 GB |
| 04 | 02:18 | T3 | done | 3m55s | 11 (1✗) | 11.5K  23% | 17.1 | 12.0 GB |
| 05 | 02:22 | T4 | done | 4m04s | 10 | 12.2K  24% | 17.7 | 12.0 GB |
| 06 | 02:26 | T5 | done | 9m47s | 23 (4✗) | 19.0K  38% | 17.3 | 12.1 GB |
| 07 | 02:36 | T6 | done | 12m33s | 22 (3✗) | 25.0K  50% | 16.6 | 12.0 GB |
| 08 | 02:49 | T7 | done | 6m52s | 15 | 16.9K  34% | 17.1 | 12.1 GB |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 8; 8/8 tasks done |
| time | 35 min writing, 19 min reading prompts, 0 min running tools |
| start-up | 54s per session until the first answer |
| speed | 17.0 tokens/s while writing; by context: 17.2 at 0–16K, 16.8 at 16–24K, 15.7 at 24–32K |
| tokens | 36.0K written, 87.6K read and 1.1M from the cache |
| context | at most 25.0K of 48K; full in 0 sessions |
| thinking | 89% of the text outside tool calls; the reasoning budget cut off 3 of 96 steps, the output limit 0 |
| tool calls | 116, 8 failed |
| memory | wired at most 12.1 GB, available at least 0.7 GB, swap +0.0 GB (at most 0.2 GB), model server 1.9 GB, worst pressure warn |

## Files

- changed by the agent: README.md, ledger.py, tests/test_ledger.py
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
