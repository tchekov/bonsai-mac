# sqlite-reports · bonsai Q2_0 · fast

**30 of 32 hidden tests passed after 2.1 h.** The agent said it was finished.

- run: `2026-12-12-0617-m1pro-16g-sqlite-reports-multi-pi-fast`, from suite `16g-all`
- model: Ternary Bonsai 2.5 27B · Q2_0, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `sqlite-reports` v1.0, from source @ `3f23894`
- versions: bonsai 0.5.1, pi 1.8.0, Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| hidden report tests | **fail** (exit 1) | report tests: 30 passed, 2 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `█▃▃▆▅▄▄▃▄▄▆▅▅▄▃` | 4m17s | 8m23s | 17m36s |
| peak ctx | `▇▁▁▅▄▂▄▄▅▅██▇▇▅` | 12.1K | 15.9K | 19.0K |
| speed | `▅█▇▄▅█▅▅▄▄▁▃▂▂▄` | 8.3 t/s | 8.4 t/s | 8.6 t/s |
| wired | `▅▂▂▂▁▆▅▂▆▂▃▅█▂▂` | 12.5 GB | 12.6 GB | 12.7 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 06:17 | T0 | done | 17m36s | 11 | 17.5K  35% | 8.5 | 12.6 GB |
| 02 | 06:35 | T1 | done | 4m17s | 11 | 12.1K  24% | 8.6 | 12.5 GB |
| 03 | 06:39 | T2 | done | 4m38s | 9 | 12.6K  25% | 8.6 | 12.5 GB |
| 04 | 06:44 | T3 | done | 11m34s | 10 | 16.1K  32% | 8.4 | 12.5 GB |
| 05 | 06:55 | T4 | done | 8m50s | 8 | 15.1K  30% | 8.5 | 12.5 GB |
| 06 | 07:04 | T5 | done | 6m49s | 10 | 12.7K  25% | 8.6 | 12.6 GB |
| 07 | 07:11 | T6 | done | 7m09s | 10 | 15.0K  30% | 8.5 | 12.6 GB |
| 08 | 07:18 | T7 | done | 6m12s | 9 | 14.8K  30% | 8.5 | 12.5 GB |
| 09 | 07:24 | T8 | done | 7m23s | 10 | 16.0K  32% | 8.4 | 12.6 GB |
| 10 | 07:32 | T9 | done | 6m47s | 10 | 16.0K  32% | 8.4 | 12.5 GB |
| 11 | 07:38 | T10 | done | 11m50s | 12 (2✗) | 19.0K  38% | 8.3 | 12.6 GB |
| 12 | 07:50 | T11 | done | 8m53s | 9 | 18.8K  38% | 8.4 | 12.6 GB |
| 13 | 07:59 | T12 | done | 9m23s | 11 | 18.2K  37% | 8.3 | 12.7 GB |
| 14 | 08:08 | T13 | done | 8m35s | 12 (1✗) | 18.5K  37% | 8.3 | 12.5 GB |
| 15 | 08:17 | T14 | done | 5m55s | 7 | 16.0K  32% | 8.4 | 12.5 GB |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 15; 15/15 tasks done |
| time | 1.4 h writing, 42 min reading prompts, 0 min running tools |
| start-up | 28s per session until the first answer |
| speed | 8.4 tokens/s while writing; by context: 8.4 at 0–16K, 8.3 at 16–24K |
| tokens | 42.3K written, 146.6K read and 1.3M from the cache |
| context | at most 19.0K of 48K; full in 0 sessions |
| thinking | 82% of the text outside tool calls; the reasoning budget cut off 2 of 114 steps, the output limit 0 |
| tool calls | 149, 3 failed |
| memory | wired at most 12.7 GB, available at least 0.6 GB, swap +0.0 GB (at most 1.4 GB), model server 4.1 GB, worst pressure warn |

## Files

- changed by the agent: migrations/002_member_names.sql, reports/01_stations_by_district.sql, reports/02_open_rentals.sql, reports/03_revenue_by_month.sql, reports/04_top_members.sql, reports/05_duration_by_kind.sql, reports/06_station_balance.sql, reports/07_members_without_rentals.sql, reports/08_busiest_hours.sql, reports/09_daily_revenue.sql, reports/10_frequent_routes.sql, reports/11_bike_usage.sql, reports/12_retention.sql
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
