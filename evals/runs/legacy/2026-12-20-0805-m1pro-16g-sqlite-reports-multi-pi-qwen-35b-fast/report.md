# 2026-12-20-0805-m1pro-16g-sqlite-reports-multi-pi-qwen-35b-fast

- problem: `sqlite-reports` (multi-session)
- model: Qwen4 35B-A3B · UD-IQ2_XXS (`qwen-35b`), profile `fast` (48K, f16 KV, variant high)
- harness: pi
- source: source @ `3f23894`
- status: **complete**, 1h40m wall clock
- bonsai 0.7.0, pi 1.8.0, Apple M1 Pro · 16 GB

## Checks

| check | result | summary |
|---|---|---|
| hidden report tests | pass | report tests: 32 passed, 0 failed |

## Numbers

- sessions: 15 (0 failed); tasks done: 15/15
- tool calls: 166 (4 errors)
- tokens processed: 212,456 in (+1,913,654 from cache), 56,464 out; peak context 24,609
- compactions: 0
- sessions ended at full context: 0
- session start-up (until the first answer, mostly prefill of the agent's prompt): 12m30s in total, 50s per session
- generation speed: 15.7 tokens/s on average
- model time: 1.0 h generating (56,464 tokens at 15.6 t/s), 40 min reading prompts (212,456 tokens) over 145 requests; tools ran 0 min
- generation speed by context (t/s): 0–16K 15.3, 16–24K 15.9, 24–32K 14.6
- thinking: 86% of the generated text was reasoning; 3 of 145 steps hit the reasoning budget, 0 stopped at the output limit
- memory: wired peak 12.5 GB, available at least 0.7 GB, swap +0.1 GB (peak 0.3 GB in use), model server footprint 1.9 GB, worst pressure warn
- power (the whole Mac): peak 41 W, average 32 W, 53 Wh
- files changed: migrations/002_member_names.sql, reports/01_stations_by_district.sql, reports/02_open_rentals.sql, reports/03_revenue_by_month.sql, reports/04_top_members.sql, reports/05_duration_by_kind.sql, reports/06_station_balance.sql, reports/07_members_without_rentals.sql, reports/08_busiest_hours.sql, reports/09_daily_revenue.sql, reports/10_frequent_routes.sql, reports/11_bike_usage.sql, reports/12_retention.sql

## Sessions

| # | started | task | result | time | tools | peak ctx | t/s | wired | swap | start-up |
|---|---|---|---|---|---|---|---|---|---|---|
| 01 | 08:05 | T0 | done | 14m15s | 10 | 19.0K  38% | 13.2 | 11.9 GB |  | 1m01s |
| 02 | 08:19 | T1 | done | 3m19s | 9 | 12.7K  25% | 15.2 | 11.9 GB |  | 51s |
| 03 | 08:22 | T2 | done | 4m22s | 12 | 14.2K  28% | 16.3 | 11.8 GB |  | 50s |
| 04 | 08:27 | T3 | done | 4m31s | 9 | 14.0K  28% | 16.4 | 12.5 GB |  | 49s |
| 05 | 08:31 | T4 | done | 3m14s | 7 | 13.6K  27% | 17.8 | 11.9 GB |  | 46s |
| 06 | 08:34 | T5 | done | 10m06s | 17 | 21.9K  44% | 18.0 | 11.9 GB |  | 44s |
| 07 | 08:44 | T6 | done | 3m54s | 9 | 14.8K  30% | 15.2 | 11.9 GB |  | 48s |
| 08 | 08:48 | T7 | done | 7m16s | 15 (2✗) | 19.0K  38% | 16.4 | 12.2 GB |  | 42s |
| 09 | 08:56 | T8 | done | 10m00s | 16 | 21.7K  44% | 16.5 | 12.0 GB |  | 57s |
| 10 | 09:06 | T9 | done | 5m49s | 7 | 17.4K  35% | 15.2 | 11.9 GB |  | 48s |
| 11 | 09:11 | T10 | done | 4m49s | 8 | 17.4K  35% | 15.2 | 12.0 GB |  | 48s |
| 12 | 09:16 | T11 | done | 11m02s | 16 (1✗) | 24.6K  50% | 15.3 | 12.0 GB |  | 52s |
| 13 | 09:27 | T12 | done | 5m34s | 10 (1✗) | 19.0K  38% | 16.7 | 11.9 GB |  | 52s |
| 14 | 09:33 | T13 | done | 5m02s | 7 | 18.1K  36% | 14.5 | 12.0 GB |  | 50s |
| 15 | 09:38 | T14 | done | 6m55s | 14 | 18.4K  37% | 13.0 | 11.9 GB |  | 47s |

Artifacts: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`.
Interpretation: `bonsai eval analyze` writes `analysis.md`.
