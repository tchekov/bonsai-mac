# sqlite-reports · qwen-35b UD-IQ2_XXS · fast

**4 of 32 hidden tests passed after 24 min.** It was interrupted.

- run: `2026-12-17-1945-m1pro-16g-sqlite-reports-multi-pi-qwen-35b-fast`, from suite `16g-variety`
- model: Qwen4 35B-A3B · UD-IQ2_XXS, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `sqlite-reports` v1.0, from source @ `3f23894`
- versions: bonsai 0.6.0, pi 1.8.0, llama-server 13368 (7b923e60a), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| hidden report tests | **fail** (exit 1) | report tests: 4 passed, 28 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `▅▃▃█` | 2m46s | 6m00s | 11m12s |
| peak ctx | `▅▁▅█` | 11.9K | 12.5K | 13.0K |
| speed | `█▁▃▅` | 17.8 t/s | 18.2 t/s | 18.7 t/s |
| wired | `▁█▁▄` | 12.1 GB | 12.2 GB | 12.3 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 19:45 | T0 | done | 6m57s | 8 | 12.5K  25% | 18.7 | 12.1 GB |
| 02 | 19:52 | T1 | done | 2m46s | 7 | 11.9K  24% | 17.8 | 12.3 GB |
| 03 | 19:55 | T2 | done | 3m04s | 9 (1✗) | 12.6K  25% | 18.0 | 12.1 GB |
| 04 | 19:58 | T3 | interrupted | 11m12s | 4 (1✗) | 13.0K  26% | 18.2 | 12.2 GB |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 4; 3/15 tasks done |
| time | 7 min writing, 9 min reading prompts, 0 min running tools |
| start-up | 47s per session until the first answer |
| speed | 17.9 tokens/s while writing |
| tokens | 7.9K written, 46.6K read and 210.4K from the cache |
| context | at most 13.0K of 48K; full in 0 sessions |
| thinking | 79% of the text outside tool calls; the reasoning budget cut off 0 of 26 steps, the output limit 0 |
| tool calls | 28, 2 failed |
| memory | wired at most 12.3 GB, available at least 0.9 GB, swap +0.0 GB (at most 0.4 GB), model server 1.9 GB, worst pressure warn |
| power, whole Mac | peak 34 W, average 21 W, 8.41 Wh |

## Files

- changed by the agent: reports/01_stations_by_district.sql, reports/02_open_rentals.sql, reports/03_revenue_by_month.sql
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
