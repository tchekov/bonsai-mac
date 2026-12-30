# sales-report · bonsai Q2_0 · fast

**25 of 25 hidden tests passed after 1.7 h.** The agent said it was finished.

- run: `2026-12-10-0646-m1pro-16g-sales-report-multi-pi-fast`, from suite `16g-breadth`
- model: Ternary Bonsai 2.5 27B · Q2_0, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `sales-report` v1.0, from source @ `b0abe71`
- versions: bonsai 0.5.1, pi 1.8.0, Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| hidden report checks | pass | report checks: 25 passed, 0 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `▆▅▅▅▅██` | 10m04s | 14m13s | 20m00s |
| peak ctx | `▁▁▁▃▃██` | 14.5K | 17.7K | 23.5K |
| speed | `███▅▅▁▁` | 8.3 t/s | 8.4 t/s | 8.6 t/s |
| wired | `▂▁▃▃▁▂█` | 12.2 GB | 12.2 GB | 12.3 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 06:46 | T0 | done | 15m09s | 8 | 14.5K  29% | 8.6 | 12.2 GB |
| 02 | 07:01 | T1 | done | 10m04s | 11 | 14.5K  29% | 8.6 | 12.2 GB |
| 03 | 07:11 | T2 | done | 10m51s | 11 | 14.9K  30% | 8.6 | 12.2 GB |
| 04 | 07:22 | T3 | done | 12m21s | 11 | 16.5K  33% | 8.4 | 12.2 GB |
| 05 | 07:35 | T4 | done | 11m57s | 9 (1✗) | 16.8K  34% | 8.4 | 12.2 GB |
| 06 | 07:47 | T5 | done | 19m11s | 17 (1✗) | 23.3K  47% | 8.3 | 12.2 GB |
| 07 | 08:06 | T6 | done | 20m00s | 13 | 23.5K  47% | 8.3 | 12.3 GB |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 7; 7/7 tasks done |
| time | 1.4 h writing, 18 min reading prompts, 0 min running tools |
| start-up | 32s per session until the first answer |
| speed | 8.3 tokens/s while writing; by context: 8.4 at 0–16K, 8.1 at 16–24K |
| tokens | 40.6K written, 63.6K read and 875.4K from the cache |
| context | at most 23.5K of 48K; full in 0 sessions |
| thinking | 88% of the text outside tool calls; the reasoning budget cut off 3 of 71 steps, the output limit 0 |
| tool calls | 80, 2 failed |
| memory | wired at most 12.3 GB, available at least 0.7 GB, swap +0.0 GB (at most 0.5 GB), model server 4.2 GB, worst pressure warn |

## Files

- changed by the agent: analysis/analyze.py, answers.json, report.md
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
