# 2026-12-21-0654-m1pro-16g-sqlite-reports-single-pi-bonsai-long

- problem: `sqlite-reports` (single-session)
- model: Ternary Bonsai 2.5 27B · PTQ1_0 (`bonsai`), profile `long` (128K, q4_0 KV, variant high)
- harness: pi
- source: source @ `3f23894`
- status: **complete**, 2h08m wall clock
- bonsai 0.7.1, pi 1.8.0, Apple M1 Pro · 16 GB

## Checks

| check | result | summary |
|---|---|---|
| hidden report tests | pass | report tests: 32 passed, 0 failed |

## Numbers

- sessions: 1 (0 failed); tasks done: n/a
- tool calls: 40 (4 errors)
- tokens processed: 61,259 in (+1,858,949 from cache), 26,623 out; peak context 85,133
- compactions: 0
- session start-up (until the first answer, mostly prefill of the agent's prompt): 1m19s in total, 1m19s per session
- generation speed: 4.9 tokens/s on average
- model time: 1.7 h generating (26,623 tokens at 4.3 t/s), 26 min reading prompts (61,259 tokens) over 31 requests; tools ran 0 min
- generation speed by context (t/s): 0–16K 12.9, 40–48K 5.4, 48–64K 5.0, 64–96K 3.9
- thinking: 93% of the generated text was reasoning; 4 of 31 steps hit the reasoning budget, 0 stopped at the output limit
- memory: wired peak 10.9 GB, available at least 1.3 GB, swap +0.0 GB (peak 0.1 GB in use), model server footprint 3.6 GB, worst pressure normal
- power (the whole Mac): peak 38 W, average 29 W, 62 Wh
- files changed: migrations/002_member_names.sql, reports/01_stations_by_district.sql, reports/02_open_rentals.sql, reports/03_revenue_by_month.sql, reports/04_top_members.sql, reports/05_duration_by_kind.sql, reports/06_station_balance.sql, reports/07_members_without_rentals.sql, reports/08_busiest_hours.sql, reports/09_daily_revenue.sql, reports/10_frequent_routes.sql, reports/11_bike_usage.sql, reports/12_retention.sql

Artifacts: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`.
Interpretation: `bonsai eval analyze` writes `analysis.md`.
