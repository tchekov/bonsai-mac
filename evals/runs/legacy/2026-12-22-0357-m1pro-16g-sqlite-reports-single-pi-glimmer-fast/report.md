# sqlite-reports · glimmer UD-IQ2_XXS · fast

**32 of 32 hidden tests passed after 33 min.** It was stopped: the context is nearly full (48.3K).

- run: `2026-12-22-0357-m1pro-16g-sqlite-reports-single-pi-glimmer-fast`, from suite `16g-single-session`
- model: Muse Glimmer 1.5 30B · UD-IQ2_XXS, profile `fast` (48K window, f16 KV cache, effort high)
- mode: one session (`single`), ends at a full context
- problem: `sqlite-reports` v1.0, from source @ `3f23894`
- versions: bonsai 0.7.1, pi 1.8.0, llama-server 13368 (7b923e60a), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| hidden report tests | pass | report tests: 32 passed, 0 failed |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 1, 1 failed |
| time | 20 min writing, 11 min reading prompts, 0 min running tools |
| start-up | 1m17s per session until the first answer |
| speed | 6.2 tokens/s while writing; by context: 6.7 at 0–16K, 6.1 at 32–40K, 6.1 at 40–48K |
| tokens | 7.2K written, 41.0K read and 284.8K from the cache |
| context | at most 48.3K of 48K |
| thinking | 98% of the text outside tool calls; the reasoning budget cut off 0 of 11 steps, the output limit 0 |
| tool calls | 24, 0 failed |
| memory | wired at most 12.5 GB, available at least 0.8 GB, swap +0.0 GB (at most 0.3 GB), model server 1.4 GB, worst pressure warn |
| power, whole Mac | peak 42 W, average 38 W, 21 Wh |

## Files

- changed by the agent: migrations/002_member_names.sql, reports/01_stations_by_district.sql, reports/02_open_rentals.sql, reports/03_revenue_by_month.sql, reports/04_top_members.sql, reports/05_duration_by_kind.sql, reports/06_station_balance.sql, reports/07_members_without_rentals.sql, reports/08_busiest_hours.sql, reports/09_daily_revenue.sql, reports/10_frequent_routes.sql, reports/11_bike_usage.sql, reports/12_retention.sql
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
