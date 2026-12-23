# 2026-12-22-0643-m1pro-16g-sqlite-reports-multi-pi-glimmer-fast

- problem: `sqlite-reports` (multi-session)
- model: Muse Glimmer 1.5 30B · UD-IQ2_XXS (`glimmer`), profile `fast` (48K, f16 KV, variant high)
- harness: pi
- source: source @ `3f23894`
- status: **complete**, 2h33m wall clock
- bonsai 0.7.1, pi 1.8.0, Apple M1 Pro · 16 GB

## Checks

| check | result | summary |
|---|---|---|
| hidden report tests | pass | report tests: 32 passed, 0 failed |

## Numbers

- sessions: 15 (0 failed); tasks done: 15/15
- tool calls: 172 (2 errors)
- tokens processed: 217,968 in (+1,553,569 from cache), 34,349 out; peak context 22,689
- compactions: 0
- sessions ended at full context: 0
- session start-up (until the first answer, mostly prefill of the agent's prompt): 26m36s in total, 1m46s per session
- generation speed: 6.8 tokens/s on average
- model time: 1.5 h generating (34,349 tokens at 6.5 t/s), 1.1 h reading prompts (217,968 tokens) over 128 requests; tools ran 0 min
- generation speed by context (t/s): 0–16K 6.6, 16–24K 6.4
- thinking: 84% of the generated text was reasoning; 0 of 128 steps hit the reasoning budget, 0 stopped at the output limit
- memory: wired peak 12.8 GB, available at least 0.6 GB, swap +0.1 GB (peak 0.4 GB in use), model server footprint 1.4 GB, worst pressure warn
- power (the whole Mac): peak 43 W, average 38 W, 97 Wh
- files changed: migrations/002_member_names.sql, reports/01_stations_by_district.sql, reports/02_open_rentals.sql, reports/03_revenue_by_month.sql, reports/04_top_members.sql, reports/05_duration_by_kind.sql, reports/06_station_balance.sql, reports/07_members_without_rentals.sql, reports/08_busiest_hours.sql, reports/09_daily_revenue.sql, reports/10_frequent_routes.sql, reports/11_bike_usage.sql, reports/12_retention.sql

## Sessions

| # | started | task | result | time | tools | peak ctx | t/s | wired | swap | start-up |
|---|---|---|---|---|---|---|---|---|---|---|
| 01 | 06:43 | T0 | done | 27m58s | 15 | 22.7K  46% | 6.6 | 12.4 GB |  | 1m50s |
| 02 | 07:11 | T1 | done | 6m16s | 10 | 13.4K  27% | 7.1 | 12.3 GB |  | 1m47s |
| 03 | 07:17 | T2 | done | 6m39s | 10 | 13.9K  28% | 6.9 | 12.4 GB |  | 1m45s |
| 04 | 07:24 | T3 | done | 8m30s | 12 | 14.3K  29% | 6.9 | 12.5 GB |  | 1m42s |
| 05 | 07:32 | T4 | done | 7m51s | 11 (1✗) | 14.9K  30% | 6.8 | 12.3 GB |  | 1m45s |
| 06 | 07:40 | T5 | done | 9m37s | 11 | 15.2K  30% | 6.8 | 12.4 GB |  | 1m52s |
| 07 | 07:50 | T6 | done | 8m03s | 10 | 14.8K  30% | 7.0 | 12.3 GB |  | 1m41s |
| 08 | 07:58 | T7 | done | 7m12s | 10 | 15.4K  31% | 7.0 | 12.3 GB |  | 1m45s |
| 09 | 08:05 | T8 | done | 8m45s | 12 | 16.1K  32% | 6.8 | 12.3 GB |  | 1m52s |
| 10 | 08:14 | T9 | done | 9m34s | 10 | 19.8K  40% | 6.8 | 12.3 GB |  | 1m49s |
| 11 | 08:23 | T10 | done | 9m46s | 14 | 18.1K  36% | 6.7 | 12.4 GB |  | 1m45s |
| 12 | 08:33 | T11 | done | 13m01s | 14 | 19.6K  39% | 6.8 | 12.8 GB | +0.1 | 1m50s |
| 13 | 08:46 | T12 | done | 13m03s | 12 | 19.1K  38% | 6.8 | 12.7 GB |  | 1m42s |
| 14 | 08:59 | T13 | done | 8m36s | 11 (1✗) | 16.6K  33% | 6.8 | 12.7 GB |  | 1m43s |
| 15 | 09:08 | T14 | done | 8m56s | 10 | 18.1K  36% | 6.7 | 12.4 GB |  | 1m42s |

Artifacts: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`.
Interpretation: `bonsai eval analyze` writes `analysis.md`.
