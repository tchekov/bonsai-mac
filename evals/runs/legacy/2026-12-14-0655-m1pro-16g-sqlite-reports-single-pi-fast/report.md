# sqlite-reports · bonsai Q2_0 · fast

**32 of 32 hidden tests passed after 51 min.** It was stopped: the context is nearly full (43.5K).

- run: `2026-12-14-0655-m1pro-16g-sqlite-reports-single-pi-fast`
- model: Ternary Bonsai 2.5 27B · Q2_0, profile `fast` (48K window, f16 KV cache, effort high)
- mode: one session (`single`), ends at a full context
- problem: `sqlite-reports` v1.0, from source @ `3f23894`
- versions: bonsai 0.6.0, pi 1.8.0, Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| hidden report tests | pass | report tests: 32 passed, 0 failed |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 1, 1 failed |
| time | 42 min writing, 9 min reading prompts, 0 min running tools |
| start-up | 1m01s per session until the first answer |
| speed | 7.8 tokens/s while writing; by context: 8.5 at 0–16K, 8.2 at 16–24K, 7.6 at 24–32K, 7.4 at 32–40K, 7.2 at 40–48K |
| tokens | 19.6K written, 26.9K read and 434.4K from the cache |
| context | at most 43.5K of 48K |
| thinking | 96% of the text outside tool calls; the reasoning budget cut off 3 of 22 steps, the output limit 0 |
| tool calls | 37, 0 failed |
| memory | wired at most 12.7 GB, available at least 0.6 GB, swap +0.0 GB (at most 0.8 GB), model server 4.3 GB, worst pressure warn |

## Files

- changed by the agent: migrations/002_member_names.sql, reports/01_stations_by_district.sql, reports/02_open_rentals.sql, reports/03_revenue_by_month.sql, reports/04_top_members.sql, reports/05_duration_by_kind.sql, reports/06_station_balance.sql, reports/07_members_without_rentals.sql, reports/08_busiest_hours.sql, reports/09_daily_revenue.sql, reports/10_frequent_routes.sql, reports/11_bike_usage.sql, reports/12_retention.sql
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
