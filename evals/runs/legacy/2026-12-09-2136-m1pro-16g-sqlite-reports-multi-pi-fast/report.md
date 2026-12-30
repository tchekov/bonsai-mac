# sqlite-reports · bonsai Q2_0 · fast

**32 of 32 hidden tests passed after 2.8 h.** The agent said it was finished.

- run: `2026-12-09-2136-m1pro-16g-sqlite-reports-multi-pi-fast`, from suite `16g-breadth`
- model: Ternary Bonsai 2.5 27B · Q2_0, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `sqlite-reports` v1.0, from source @ `3f23894`
- versions: bonsai 0.5.1, pi 1.8.0, Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| hidden report tests | pass | report tests: 32 passed, 0 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `▇▂▂█▃▄▃▂▃▅▄▅▄▄▅` | 4m41s | 11m09s | 25m48s |
| peak ctx | `▄▁▂▆▃▃▁▂▃▆▄▄▄▄█` | 11.5K | 18.5K | 29.6K |
| speed | `▅▇▇▃▆▅█▆▅▂▄▄▄▃▁` | 8.1 t/s | 8.4 t/s | 8.7 t/s |
| wired | `▅▃▃▃▂▁▂▁▁█▆▆▇▅▃` | 12.1 GB | 12.3 GB | 12.7 GB |
| swap | `█▁▁▅▁▁▁▁▁▄▁▁▃▃▁` | +0.0 GB | +0.0 GB | +0.3 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired | swap |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | Wed 21:36 | T0 | done | 20m35s | 11 (1✗) | 19.0K  38% | 8.4 | 12.4 GB | +0.3 |
| 02 | Wed 21:56 | T1 | done | 4m41s | 12 | 12.6K  25% | 8.6 | 12.3 GB |  |
| 03 | Wed 22:01 | T2 | done | 4m59s | 10 | 13.1K  26% | 8.6 | 12.3 GB |  |
| 04 | Wed 22:06 | T3 | done | 25m48s | 27 (2✗) | 25.0K  50% | 8.2 | 12.3 GB | +0.2 |
| 05 | Wed 22:32 | T4 | done | 8m27s | 8 (1✗) | 15.6K  31% | 8.5 | 12.2 GB |  |
| 06 | Wed 22:40 | T5 | done | 9m47s | 12 | 16.4K  33% | 8.4 | 12.2 GB |  |
| 07 | Wed 22:50 | T6 | done | 6m05s | 11 | 11.5K  23% | 8.7 | 12.2 GB |  |
| 08 | Wed 22:56 | T7 | done | 4m56s | 8 | 14.4K  29% | 8.5 | 12.1 GB |  |
| 09 | Wed 23:01 | T8 | done | 8m03s | 8 (1✗) | 16.9K  34% | 8.4 | 12.1 GB |  |
| 10 | Wed 23:09 | T9 | done | 13m42s | 13 (3✗) | 24.5K  49% | 8.1 | 12.7 GB | +0.1 |
| 11 | Wed 23:23 | T10 | done | 9m29s | 10 | 18.3K  37% | 8.3 | 12.6 GB |  |
| 12 | Wed 23:32 | T11 | done | 12m55s | 13 | 20.5K  41% | 8.3 | 12.5 GB |  |
| 13 | Wed 23:45 | T12 | done | 11m37s | 13 | 19.9K  40% | 8.3 | 12.6 GB |  |
| 14 | Wed 23:57 | T13 | done | 11m01s | 15 | 20.3K  41% | 8.2 | 12.4 GB |  |
| 15 | Thu 00:08 | T14 | done | 15m06s | 12 (1✗) | 29.6K  60% | 8.1 | 12.3 GB |  |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 15; 15/15 tasks done |
| time | 2.0 h writing, 49 min reading prompts, 0 min running tools |
| start-up | 26s per session until the first answer |
| speed | 8.3 tokens/s while writing; by context: 8.4 at 0–16K, 8.2 at 16–24K, 7.8 at 24–32K |
| tokens | 58.5K written, 168.7K read and 2.1M from the cache |
| context | at most 29.6K of 48K; full in 0 sessions |
| thinking | 85% of the text outside tool calls; the reasoning budget cut off 2 of 153 steps, the output limit 0 |
| tool calls | 183, 9 failed |
| memory | wired at most 12.7 GB, available at least 0.6 GB, swap +0.3 GB (at most 0.5 GB), model server 4.1 GB, worst pressure warn |

## Files

- changed by the agent: migrations/002_member_names.sql, reports/01_stations_by_district.sql, reports/02_open_rentals.sql, reports/03_revenue_by_month.sql, reports/04_top_members.sql, reports/05_duration_by_kind.sql, reports/06_station_balance.sql, reports/07_members_without_rentals.sql, reports/08_busiest_hours.sql, reports/09_daily_revenue.sql, reports/10_frequent_routes.sql, reports/11_bike_usage.sql, reports/12_retention.sql
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
