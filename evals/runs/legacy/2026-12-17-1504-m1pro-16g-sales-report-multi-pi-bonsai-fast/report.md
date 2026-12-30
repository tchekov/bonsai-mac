# sales-report · bonsai PTQ1_0 · fast

**25 of 25 hidden tests passed after 2.0 h.** The agent said it was finished.

- run: `2026-12-17-1504-m1pro-16g-sales-report-multi-pi-bonsai-fast`, from suite `16g-variety`
- model: Ternary Bonsai 2.5 27B · PTQ1_0, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `sales-report` v1.0, from source @ `b0abe71`
- versions: bonsai 0.6.0, pi 1.8.0, llama-server prismml 12368 (cefef7c9d), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| hidden report checks | pass | report checks: 25 passed, 0 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `▅▄██▅▇▂` | 3m32s | 17m00s | 27m21s |
| peak ctx | `▂▂▇█▅█▁` | 12.3K | 22.5K | 31.8K |
| speed | `█▆▂▁▄▁█` | 12.0 t/s | 12.8 t/s | 13.6 t/s |
| wired | `▆▂█▄▃▂▁` | 10.8 GB | 10.9 GB | 11.0 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 15:04 | T0 | done | 13m46s | 8 | 14.7K  30% | 13.6 | 10.9 GB |
| 02 | 15:18 | T1 | done | 10m01s | 14 | 16.2K  32% | 13.2 | 10.8 GB |
| 03 | 15:28 | T2 | done | 26m03s | 28 (3✗) | 28.7K  58% | 12.2 | 11.0 GB |
| 04 | 15:54 | T3 | done | 27m21s | 24 (2✗) | 31.8K  64% | 12.1 | 10.9 GB |
| 05 | 16:21 | T4 | done | 15m43s | 15 | 23.1K  47% | 12.7 | 10.8 GB |
| 06 | 16:37 | T5 | done | 22m32s | 26 (5✗) | 30.8K  62% | 12.0 | 10.8 GB |
| 07 | 17:00 | T6 | done | 3m32s | 6 | 12.3K  25% | 13.6 | 10.8 GB |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 7; 7/7 tasks done |
| time | 1.5 h writing, 27 min reading prompts, 0 min running tools |
| start-up | 25s per session until the first answer |
| speed | 12.5 tokens/s while writing; by context: 13.3 at 0–16K, 12.5 at 16–24K, 11.7 at 24–32K |
| tokens | 69.0K written, 77.2K read and 1.8M from the cache |
| context | at most 31.8K of 48K; full in 0 sessions |
| thinking | 91% of the text outside tool calls; the reasoning budget cut off 9 of 100 steps, the output limit 0 |
| tool calls | 121, 10 failed |
| memory | wired at most 11.0 GB, available at least 1.2 GB, swap +0.0 GB (at most 0.3 GB), model server 4.3 GB, worst pressure warn |

## Files

- changed by the agent: analysis/check_answers.py, analysis/check_report.py, analysis/clean.py, analysis/main.py, analysis/metrics.py, analysis/report.py, analysis/test_clean.py, analysis/test_metrics.py, analysis/test_metrics2.py, answers.json, report.md
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
