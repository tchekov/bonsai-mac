# sqlite-reports · qwen-35b UD-IQ2_XXS · fast

**32 of 32 hidden tests passed after 12 min.** The agent said it was finished.

- run: `2026-12-17-0533-m1pro-16g-sqlite-reports-single-pi-qwen-35b-fast`, from suite `16g-single-session`
- model: Qwen4 35B-A3B · UD-IQ2_XXS, profile `fast` (48K window, f16 KV cache, effort high)
- mode: one session (`single`), ends at a full context
- problem: `sqlite-reports` v1.0, from source @ `3f23894`
- versions: bonsai 0.6.0, pi 1.8.0, llama-server 13368 (7b923e60a), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| hidden report tests | pass | report tests: 32 passed, 0 failed |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 1 |
| time | 9 min writing, 3 min reading prompts, 0 min running tools |
| start-up | 49s per session until the first answer |
| speed | 17.8 tokens/s while writing; by context: 18.0 at 0–16K, 17.4 at 16–24K |
| tokens | 9.7K written, 12.8K read and 95.0K from the cache |
| context | at most 18.1K of 48K |
| thinking | 89% of the text outside tool calls; the reasoning budget cut off 2 of 10 steps, the output limit 0 |
| tool calls | 21, 0 failed |
| memory | wired at most 12.0 GB, available at least 0.8 GB, swap +0.0 GB (at most 0.2 GB), model server 1.9 GB, worst pressure warn |

## Files

- changed by the agent: migrations/002_member_names.sql, reports/01_stations_by_district.sql, reports/02_open_rentals.sql, reports/03_revenue_by_month.sql, reports/04_top_members.sql, reports/05_duration_by_kind.sql, reports/06_station_balance.sql, reports/07_members_without_rentals.sql, reports/08_busiest_hours.sql, reports/09_daily_revenue.sql, reports/10_frequent_routes.sql, reports/11_bike_usage.sql, reports/12_retention.sql
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
