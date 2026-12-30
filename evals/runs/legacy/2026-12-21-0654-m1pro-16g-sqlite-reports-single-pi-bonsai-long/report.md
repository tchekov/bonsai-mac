# sqlite-reports · bonsai PTQ1_0 · long

**32 of 32 hidden tests passed after 2.1 h.** The agent said it was finished.

- run: `2026-12-21-0654-m1pro-16g-sqlite-reports-single-pi-bonsai-long`, from suite `16g-repeats`
- model: Ternary Bonsai 2.5 27B · PTQ1_0, profile `long` (128K window, q4_0 KV cache, effort high)
- mode: one session (`single`), ends at a full context
- problem: `sqlite-reports` v1.0, from source @ `3f23894`
- versions: bonsai 0.7.1, pi 1.8.0, llama-server prismml 12368 (cefef7c9d), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| hidden report tests | pass | report tests: 32 passed, 0 failed |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 1 |
| time | 1.7 h writing, 26 min reading prompts, 0 min running tools |
| start-up | 1m19s per session until the first answer |
| speed | 4.3 tokens/s while writing; by context: 12.9 at 0–16K, 5.4 at 40–48K, 5.0 at 48–64K, 3.9 at 64–96K |
| tokens | 26.6K written, 61.3K read and 1.9M from the cache |
| context | at most 85.1K of 128K |
| thinking | 93% of the text outside tool calls; the reasoning budget cut off 4 of 31 steps, the output limit 0 |
| tool calls | 40, 4 failed |
| memory | wired at most 10.9 GB, available at least 1.3 GB, swap +0.0 GB (at most 0.1 GB), model server 3.6 GB, worst pressure normal |
| power, whole Mac | peak 38 W, average 29 W, 62 Wh |

## Files

- changed by the agent: migrations/002_member_names.sql, reports/01_stations_by_district.sql, reports/02_open_rentals.sql, reports/03_revenue_by_month.sql, reports/04_top_members.sql, reports/05_duration_by_kind.sql, reports/06_station_balance.sql, reports/07_members_without_rentals.sql, reports/08_busiest_hours.sql, reports/09_daily_revenue.sql, reports/10_frequent_routes.sql, reports/11_bike_usage.sql, reports/12_retention.sql
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
