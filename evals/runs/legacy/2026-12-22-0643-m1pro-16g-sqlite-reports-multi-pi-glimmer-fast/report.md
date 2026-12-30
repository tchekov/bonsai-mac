# sqlite-reports · glimmer UD-IQ2_XXS · fast

**32 of 32 hidden tests passed after 2.6 h.** The agent said it was finished.

- run: `2026-12-22-0643-m1pro-16g-sqlite-reports-multi-pi-glimmer-fast`, from suite `16g-variety`
- model: Muse Glimmer 1.5 30B · UD-IQ2_XXS, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `sqlite-reports` v1.0, from source @ `3f23894`
- versions: bonsai 0.7.1, pi 1.8.0, llama-server 13368 (7b923e60a), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| hidden report tests | pass | report tests: 32 passed, 0 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `█▃▃▃▃▃▃▃▃▃▃▄▄▃▃` | 6m16s | 10m15s | 27m58s |
| peak ctx | `█▁▁▂▂▂▂▃▃▆▅▆▅▃▅` | 13.4K | 16.8K | 22.7K |
| speed | `▁█▅▅▄▃▆▆▄▄▃▃▃▄▁` | 6.6 t/s | 6.8 t/s | 7.1 t/s |
| wired | `▁▁▂▃▁▁▁▁▁▁▁█▇▇▂` | 12.3 GB | 12.4 GB | 12.8 GB |
| swap | `▁▁▁▁▁▁▁▁▁▁▁█▁▁▁` | +0.0 GB | +0.0 GB | +0.1 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired | swap |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 06:43 | T0 | done | 27m58s | 15 | 22.7K  46% | 6.6 | 12.4 GB |  |
| 02 | 07:11 | T1 | done | 6m16s | 10 | 13.4K  27% | 7.1 | 12.3 GB |  |
| 03 | 07:17 | T2 | done | 6m39s | 10 | 13.9K  28% | 6.9 | 12.4 GB |  |
| 04 | 07:24 | T3 | done | 8m30s | 12 | 14.3K  29% | 6.9 | 12.5 GB |  |
| 05 | 07:32 | T4 | done | 7m51s | 11 (1✗) | 14.9K  30% | 6.8 | 12.3 GB |  |
| 06 | 07:40 | T5 | done | 9m37s | 11 | 15.2K  30% | 6.8 | 12.4 GB |  |
| 07 | 07:50 | T6 | done | 8m03s | 10 | 14.8K  30% | 7.0 | 12.3 GB |  |
| 08 | 07:58 | T7 | done | 7m12s | 10 | 15.4K  31% | 7.0 | 12.3 GB |  |
| 09 | 08:05 | T8 | done | 8m45s | 12 | 16.1K  32% | 6.8 | 12.3 GB |  |
| 10 | 08:14 | T9 | done | 9m34s | 10 | 19.8K  40% | 6.8 | 12.3 GB |  |
| 11 | 08:23 | T10 | done | 9m46s | 14 | 18.1K  36% | 6.7 | 12.4 GB |  |
| 12 | 08:33 | T11 | done | 13m01s | 14 | 19.6K  39% | 6.8 | 12.8 GB | +0.1 |
| 13 | 08:46 | T12 | done | 13m03s | 12 | 19.1K  38% | 6.8 | 12.7 GB |  |
| 14 | 08:59 | T13 | done | 8m36s | 11 (1✗) | 16.6K  33% | 6.8 | 12.7 GB |  |
| 15 | 09:08 | T14 | done | 8m56s | 10 | 18.1K  36% | 6.7 | 12.4 GB |  |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 15; 15/15 tasks done |
| time | 1.5 h writing, 1.1 h reading prompts, 0 min running tools |
| start-up | 1m46s per session until the first answer |
| speed | 6.5 tokens/s while writing; by context: 6.6 at 0–16K, 6.4 at 16–24K |
| tokens | 34.3K written, 218.0K read and 1.6M from the cache |
| context | at most 22.7K of 48K; full in 0 sessions |
| thinking | 84% of the text outside tool calls; the reasoning budget cut off 0 of 128 steps, the output limit 0 |
| tool calls | 172, 2 failed |
| memory | wired at most 12.8 GB, available at least 0.6 GB, swap +0.1 GB (at most 0.4 GB), model server 1.4 GB, worst pressure warn |
| power, whole Mac | peak 43 W, average 38 W, 97 Wh |

## Files

- changed by the agent: migrations/002_member_names.sql, reports/01_stations_by_district.sql, reports/02_open_rentals.sql, reports/03_revenue_by_month.sql, reports/04_top_members.sql, reports/05_duration_by_kind.sql, reports/06_station_balance.sql, reports/07_members_without_rentals.sql, reports/08_busiest_hours.sql, reports/09_daily_revenue.sql, reports/10_frequent_routes.sql, reports/11_bike_usage.sql, reports/12_retention.sql
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
