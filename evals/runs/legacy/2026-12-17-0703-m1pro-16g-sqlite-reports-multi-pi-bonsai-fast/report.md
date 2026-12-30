# sqlite-reports · bonsai PTQ1_0 · fast

**30 of 32 hidden tests passed after 2.6 h.** The agent said it was finished.

- run: `2026-12-17-0703-m1pro-16g-sqlite-reports-multi-pi-bonsai-fast`, from suite `16g-variety`
- model: Ternary Bonsai 2.5 27B · PTQ1_0, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `sqlite-reports` v1.0, from source @ `3f23894`
- versions: bonsai 0.6.0, pi 1.8.0, llama-server prismml 12368 (cefef7c9d), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| hidden report tests | **fail** (exit 1) | report tests: 30 passed, 2 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `█▃▃▇▆▅▄▃▅▇▆▇▆▆▅` | 3m44s | 10m29s | 16m57s |
| peak ctx | `▄▁▂▅▄▃▃▂▄█▅▆▅▅▅` | 11.2K | 20.5K | 32.9K |
| speed | `▆█▆▃▃▄▆▆▄▁▄▃▃▃▃` | 12.2 t/s | 12.9 t/s | 13.6 t/s |
| wired | `▆▄▄▂▁▁▁▄▄▄█▅▅▁▁` | 10.8 GB | 10.9 GB | 11.0 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 07:03 | T0 | done | 16m57s | 10 (1✗) | 19.4K  39% | 13.3 | 10.9 GB |
| 02 | 07:20 | T1 | done | 3m44s | 11 | 11.2K  22% | 13.6 | 10.9 GB |
| 03 | 07:24 | T2 | done | 5m01s | 9 (1✗) | 14.6K  29% | 13.3 | 10.9 GB |
| 04 | 07:29 | T3 | done | 15m06s | 19 | 23.1K  46% | 12.6 | 10.8 GB |
| 05 | 07:44 | T4 | done | 13m17s | 16 (2✗) | 21.7K  44% | 12.6 | 10.8 GB |
| 06 | 07:57 | T5 | done | 9m59s | 14 | 18.9K  38% | 12.9 | 10.8 GB |
| 07 | 08:07 | T6 | done | 7m03s | 11 | 16.9K  34% | 13.1 | 10.8 GB |
| 08 | 08:14 | T7 | done | 4m44s | 8 | 14.9K  30% | 13.2 | 10.9 GB |
| 09 | 08:19 | T8 | done | 9m09s | 12 (1✗) | 19.4K  39% | 12.9 | 10.9 GB |
| 10 | 08:28 | T9 | done | 14m26s | 13 (2✗) | 32.9K  67% | 12.2 | 10.9 GB |
| 11 | 08:43 | T10 | done | 11m18s | 12 | 22.1K  44% | 12.7 | 11.0 GB |
| 12 | 08:54 | T11 | done | 13m42s | 16 | 25.6K  51% | 12.5 | 10.9 GB |
| 13 | 09:08 | T12 | done | 11m02s | 13 | 22.5K  45% | 12.6 | 10.9 GB |
| 14 | 09:19 | T13 | done | 10m59s | 14 | 22.5K  45% | 12.5 | 10.8 GB |
| 15 | 09:30 | T14 | done | 10m44s | 14 (1✗) | 22.3K  45% | 12.6 | 10.8 GB |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 15; 15/15 tasks done |
| time | 1.6 h writing, 1.0 h reading prompts, 0 min running tools |
| start-up | 20s per session until the first answer |
| speed | 12.7 tokens/s while writing; by context: 13.2 at 0–16K, 12.5 at 16–24K, 11.7 at 24–32K, 11.1 at 32–40K |
| tokens | 71.9K written, 182.6K read and 2.3M from the cache |
| context | at most 32.9K of 48K; full in 0 sessions |
| thinking | 87% of the text outside tool calls; the reasoning budget cut off 2 of 151 steps, the output limit 0 |
| tool calls | 192, 8 failed |
| memory | wired at most 11.0 GB, available at least 1.3 GB, swap +0.0 GB (at most 0.2 GB), model server 4.3 GB, worst pressure normal |

## Files

- changed by the agent: migrations/002_member_names.sql, reports/01_stations_by_district.sql, reports/02_open_rentals.sql, reports/03_revenue_by_month.sql, reports/04_top_members.sql, reports/05_duration_by_kind.sql, reports/06_station_balance.sql, reports/07_members_without_rentals.sql, reports/08_busiest_hours.sql, reports/09_daily_revenue.sql, reports/10_frequent_routes.sql, reports/11_bike_usage.sql, reports/12_retention.sql
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
