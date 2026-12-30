# sqlite-reports · qwen-35b UD-IQ2_XXS · fast

**32 of 32 hidden tests passed after 1.1 h.** The agent said it was finished.

- run: `2026-12-17-2036-m1pro-16g-sqlite-reports-multi-pi-qwen-35b-fast`, from suite `16g-variety`
- model: Qwen4 35B-A3B · UD-IQ2_XXS, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `sqlite-reports` v1.0, from source @ `3f23894`
- versions: bonsai 0.6.0, pi 1.8.0, llama-server 13368 (7b923e60a), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| hidden report tests | pass | report tests: 32 passed, 0 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `█▃▄▅▄▄▄▄▄▄▄▅▄▅▄` | 2m57s | 4m29s | 9m09s |
| peak ctx | `▆▁▃▄▃▄▁▄▄▅▆█▃▇▄` | 12.0K | 14.8K | 18.1K |
| speed | `▇▅▇▃▃▂▁▅▆▁█▆█▆▅` | 14.4 t/s | 16.8 t/s | 18.8 t/s |
| wired | `▂▂▂▆▁▂▂▁▁█▆▂▂▂▃` | 12.0 GB | 12.2 GB | 12.6 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 20:37 | T0 | done | 9m09s | 8 | 15.9K  32% | 17.9 | 12.1 GB |
| 02 | 20:46 | T1 | done | 2m57s | 8 | 12.0K  24% | 16.9 | 12.1 GB |
| 03 | 20:49 | T2 | done | 3m52s | 16 (1✗) | 14.1K  28% | 18.2 | 12.1 GB |
| 04 | 20:53 | T3 | done | 5m15s | 10 (1✗) | 14.9K  30% | 15.4 | 12.4 GB |
| 05 | 20:58 | T4 | done | 4m08s | 7 | 13.6K  27% | 15.6 | 12.0 GB |
| 06 | 21:02 | T5 | done | 4m34s | 8 | 14.4K  29% | 15.1 | 12.1 GB |
| 07 | 21:07 | T6 | done | 3m47s | 6 | 12.0K  24% | 14.4 | 12.1 GB |
| 08 | 21:10 | T7 | done | 4m00s | 10 | 14.7K  29% | 16.7 | 12.0 GB |
| 09 | 21:14 | T8 | done | 3m55s | 8 | 14.7K  29% | 17.8 | 12.0 GB |
| 10 | 21:18 | T9 | done | 4m19s | 6 | 15.4K  31% | 14.5 | 12.6 GB |
| 11 | 21:23 | T10 | done | 4m05s | 8 | 16.3K  33% | 18.8 | 12.4 GB |
| 12 | 21:27 | T11 | done | 5m15s | 10 | 18.1K  36% | 17.4 | 12.1 GB |
| 13 | 21:32 | T12 | done | 3m33s | 8 | 13.7K  27% | 18.8 | 12.1 GB |
| 14 | 21:35 | T13 | done | 4m47s | 10 (1✗) | 17.2K  34% | 17.8 | 12.1 GB |
| 15 | 21:40 | T14 | done | 3m42s | 8 | 14.3K  29% | 17.1 | 12.2 GB |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 15; 15/15 tasks done |
| time | 28 min writing, 39 min reading prompts, 0 min running tools |
| start-up | 52s per session until the first answer |
| speed | 16.7 tokens/s while writing; by context: 16.6 at 0–16K, 17.5 at 16–24K |
| tokens | 27.8K written, 193.9K read and 1.1M from the cache |
| context | at most 18.1K of 48K; full in 0 sessions |
| thinking | 74% of the text outside tool calls; the reasoning budget cut off 0 of 109 steps, the output limit 0 |
| tool calls | 131, 3 failed |
| memory | wired at most 12.6 GB, available at least 0.6 GB, swap +0.0 GB (at most 0.2 GB), model server 1.9 GB, worst pressure warn |
| power, whole Mac | peak 34 W, average 24 W, 27 Wh |

## Files

- changed by the agent: migrations/002_member_names.sql, reports/01_stations_by_district.sql, reports/02_open_rentals.sql, reports/03_revenue_by_month.sql, reports/04_top_members.sql, reports/05_duration_by_kind.sql, reports/06_station_balance.sql, reports/07_members_without_rentals.sql, reports/08_busiest_hours.sql, reports/09_daily_revenue.sql, reports/10_frequent_routes.sql, reports/11_bike_usage.sql, reports/12_retention.sql
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
