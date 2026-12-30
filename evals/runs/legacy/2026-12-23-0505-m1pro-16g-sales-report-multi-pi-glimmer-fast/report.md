# sales-report · glimmer UD-IQ2_XXS · fast

**25 of 25 hidden tests passed after 2.6 h.** The agent said it was finished.

- run: `2026-12-23-0505-m1pro-16g-sales-report-multi-pi-glimmer-fast`, from suite `16g-variety`
- model: Muse Glimmer 1.5 30B · UD-IQ2_XXS, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `sales-report` v1.0, from source @ `b0abe71`
- versions: bonsai 0.7.1, pi 1.11.0, llama-server 13368 (7b923e60a), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| hidden report checks | pass | report checks: 25 passed, 0 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `█▆▇▆▆▆██▆` | 14m13s | 17m15s | 21m21s |
| peak ctx | `▁▁▃▃▄▄█▇▆` | 15.4K | 19.6K | 24.5K |
| speed | `▁▃▂▂█▅▃▃▂` | 6.7 t/s | 7.0 t/s | 7.6 t/s |
| wired | `▁▁▃▂▁▁▇▇█` | 12.6 GB | 12.7 GB | 13.0 GB |
| swap | `▁▂▂▁▁▁█▄▁` | +0.0 GB | +0.1 GB | +0.4 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired | swap |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 05:05 | T0 | done | 21m21s | 9 | 15.9K  32% | 6.7 | 12.6 GB |  |
| 02 | 05:26 | T1 | done | 15m02s | 13 | 15.4K  31% | 6.9 | 12.6 GB |  |
| 03 | 05:41 | T2 | done | 17m33s | 14 | 17.9K  36% | 6.8 | 12.7 GB |  |
| 04 | 05:59 | T3 | done | 14m43s | 11 | 18.1K  36% | 6.7 | 12.6 GB |  |
| 05 | 06:14 | T4 | done | 14m47s | 11 | 19.9K  40% | 7.6 | 12.6 GB |  |
| 06 | 06:28 | T5 | done | 14m13s | 12 | 19.0K  38% | 7.2 | 12.6 GB |  |
| 07 | 06:43 | T6 | done | 21m19s | 14 | 24.5K  49% | 7.0 | 13.0 GB | +0.4 |
| 08 | 07:04 | T7 | done | 20m10s | 17 | 23.0K  46% | 7.0 | 13.0 GB | +0.2 |
| 09 | 07:24 | T8 | done | 16m07s | 15 | 22.5K  45% | 6.8 | 13.0 GB |  |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 9; 9/9 tasks done |
| time | 1.9 h writing, 40 min reading prompts, 0 min running tools |
| start-up | 1m52s per session until the first answer |
| speed | 6.5 tokens/s while writing; by context: 6.5 at 0–16K, 6.4 at 16–24K, 6.2 at 24–32K |
| tokens | 44.8K written, 131.5K read and 1.3M from the cache |
| context | at most 24.5K of 48K; full in 0 sessions |
| thinking | 88% of the text outside tool calls; the reasoning budget cut off 0 of 97 steps, the output limit 0 |
| tool calls | 116, 0 failed |
| memory | wired at most 13.0 GB, available at least 0.5 GB, swap +0.4 GB (at most 1.9 GB), model server 1.4 GB, worst pressure warn |
| power, whole Mac | peak 44 W, average 39 W, 101 Wh |

## Files

- changed by the agent: analysis/analyze.py, analysis/test_analyze.py, answers.json, report.md
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
