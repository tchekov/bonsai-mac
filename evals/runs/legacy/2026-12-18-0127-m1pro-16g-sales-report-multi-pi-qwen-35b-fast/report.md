# sales-report · qwen-35b UD-IQ2_XXS · fast

**25 of 25 hidden tests passed after 1.1 h.** The agent said it was finished.

- run: `2026-12-18-0127-m1pro-16g-sales-report-multi-pi-qwen-35b-fast`, from suite `16g-variety`
- model: Qwen4 35B-A3B · UD-IQ2_XXS, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `sales-report` v1.0, from source @ `b0abe71`
- versions: bonsai 0.6.0, pi 1.8.0, llama-server 13368 (7b923e60a), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| hidden report checks | pass | report checks: 25 passed, 0 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `▆▄█▄▆▅▄▄█` | 4m39s | 7m27s | 11m46s |
| peak ctx | `▂▁▇▂▅▅▃▃█` | 11.7K | 16.1K | 21.9K |
| speed | `▇▃▃▄▁▆▅█▄` | 14.8 t/s | 16.3 t/s | 17.8 t/s |
| wired | `▁▃▄█▃▃▆▆▆` | 12.0 GB | 12.0 GB | 12.1 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 01:27 | T0 | done | 8m07s | 8 | 13.7K  27% | 17.3 | 12.0 GB |
| 02 | 01:35 | T1 | done | 4m39s | 8 | 11.7K  23% | 15.6 | 12.0 GB |
| 03 | 01:40 | T2 | done | 11m21s | 25 (3✗) | 20.2K  41% | 15.6 | 12.0 GB |
| 04 | 01:51 | T3 | done | 4m48s | 9 | 13.1K  26% | 16.1 | 12.1 GB |
| 05 | 01:56 | T4 | done | 8m52s | 16 | 18.2K  36% | 14.8 | 12.0 GB |
| 06 | 02:05 | T5 | done | 7m08s | 16 (2✗) | 16.8K  34% | 16.8 | 12.0 GB |
| 07 | 02:12 | T6 | done | 5m13s | 10 (2✗) | 14.4K  29% | 16.7 | 12.1 GB |
| 08 | 02:17 | T7 | done | 5m12s | 8 | 15.0K  30% | 17.8 | 12.1 GB |
| 09 | 02:22 | T8 | done | 11m46s | 18 (1✗) | 21.9K  44% | 16.3 | 12.1 GB |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 9; 9/9 tasks done |
| time | 43 min writing, 24 min reading prompts, 0 min running tools |
| start-up | 56s per session until the first answer |
| speed | 16.2 tokens/s while writing; by context: 16.2 at 0–16K, 16.4 at 16–24K |
| tokens | 41.9K written, 106.5K read and 1.3M from the cache |
| context | at most 21.9K of 48K; full in 0 sessions |
| thinking | 85% of the text outside tool calls; the reasoning budget cut off 0 of 104 steps, the output limit 0 |
| tool calls | 118, 8 failed |
| memory | wired at most 12.1 GB, available at least 0.8 GB, swap +0.0 GB (at most 0.3 GB), model server 1.9 GB, worst pressure warn |
| power, whole Mac | peak 32 W, average 26 W, 29 Wh |

## Files

- changed by the agent: analysis/aggregate.py, analysis/check.py, analysis/clean.py, analysis/customers.py, analysis/growth.py, analysis/main.py, analysis/report.py, analysis/returns.py, analysis/test_aggregate.py, analysis/test_clean.py, analysis/test_customers.py, analysis/test_growth.py, analysis/test_returns.py, answers.json, report.md
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
