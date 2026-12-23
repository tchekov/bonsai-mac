# 2026-12-22-0357-m1pro-16g-sqlite-reports-single-pi-glimmer-fast

- problem: `sqlite-reports` (single-session)
- model: Muse Glimmer 1.5 30B · UD-IQ2_XXS (`glimmer`), profile `fast` (48K, f16 KV, variant high)
- harness: pi
- source: source @ `3f23894`
- status: **stopped** (the context is nearly full (48.3K)), 32m49s wall clock
- bonsai 0.7.1, pi 1.8.0, Apple M1 Pro · 16 GB

## Checks

| check | result | summary |
|---|---|---|
| hidden report tests | pass | report tests: 32 passed, 0 failed |

## Numbers

- sessions: 1 (1 failed); tasks done: n/a
- tool calls: 24 (0 errors)
- tokens processed: 41,046 in (+284,810 from cache), 7,233 out; peak context 48,269
- compactions: 0
- session start-up (until the first answer, mostly prefill of the agent's prompt): 1m17s in total, 1m17s per session
- generation speed: 6.3 tokens/s on average
- model time: 20 min generating (7,232 tokens at 6.2 t/s), 11 min reading prompts (34,573 tokens) over 10 requests; tools ran 0 min
- generation speed by context (t/s): 0–16K 6.7, 32–40K 6.1, 40–48K 6.1
- thinking: 98% of the generated text was reasoning; 0 of 11 steps hit the reasoning budget, 0 stopped at the output limit
- memory: wired peak 12.5 GB, available at least 0.8 GB, swap +0.0 GB (peak 0.3 GB in use), model server footprint 1.4 GB, worst pressure warn
- power (the whole Mac): peak 42 W, average 38 W, 21 Wh
- files changed: migrations/002_member_names.sql, reports/01_stations_by_district.sql, reports/02_open_rentals.sql, reports/03_revenue_by_month.sql, reports/04_top_members.sql, reports/05_duration_by_kind.sql, reports/06_station_balance.sql, reports/07_members_without_rentals.sql, reports/08_busiest_hours.sql, reports/09_daily_revenue.sql, reports/10_frequent_routes.sql, reports/11_bike_usage.sql, reports/12_retention.sql

Artifacts: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`.
Interpretation: `bonsai eval analyze` writes `analysis.md`.
