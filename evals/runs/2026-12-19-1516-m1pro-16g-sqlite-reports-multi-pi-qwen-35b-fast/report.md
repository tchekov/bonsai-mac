# 2026-12-19-1516-m1pro-16g-sqlite-reports-multi-pi-qwen-35b-fast

- problem: `sqlite-reports` (multi-session)
- model: Qwen4 35B-A3B · UD-IQ2_XXS (`qwen-35b`), profile `fast` (48K, f16 KV, variant high)
- harness: pi
- source: source @ `3f23894`
- status: **complete**, 1h17m wall clock
- bonsai 0.6.0, pi 1.8.0, Apple M1 Pro · 16 GB

## Checks

| check | result | summary |
|---|---|---|
| hidden report tests | pass | report tests: 32 passed, 0 failed |

## Numbers

- sessions: 16 (0 failed); tasks done: 16/16
- tool calls: 138 (1 errors)
- tokens processed: 217,248 in (+1,349,712 from cache), 41,488 out; peak context 22,797
- compactions: 0
- sessions ended at full context: 0
- session start-up (until the first answer, mostly prefill of the agent's prompt): 12m04s in total, 45s per session
- generation speed: 18.4 tokens/s on average
- model time: 37 min generating (41,488 tokens at 18.7 t/s), 40 min reading prompts (217,248 tokens) over 121 requests; tools ran 0 min
- generation speed by context (t/s): 0–16K 18.9, 16–24K 18.1
- thinking: 82% of the generated text was reasoning; 2 of 121 steps hit the reasoning budget, 0 stopped at the output limit
- memory: wired peak 12.5 GB, available at least 0.6 GB, swap +1.0 GB (peak 1.4 GB in use), model server footprint 1.9 GB, worst pressure warn
- power (the whole Mac): peak 35 W, average 27 W, 34 Wh
- files changed: migrations/002_member_names.sql, reports/01_stations_by_district.sql, reports/02_open_rentals.sql, reports/03_revenue_by_month.sql, reports/04_top_members.sql, reports/05_duration_by_kind.sql, reports/06_station_balance.sql, reports/07_members_without_rentals.sql, reports/08_busiest_hours.sql, reports/09_daily_revenue.sql, reports/10_frequent_routes.sql, reports/11_bike_usage.sql, reports/12_retention.sql

## Sessions

| # | started | task | result | time | tools | peak ctx | t/s | wired | swap | start-up |
|---|---|---|---|---|---|---|---|---|---|---|
| 01 | 15:16 | T0 | done | 8m34s | 9 | 16.4K  33% | 18.3 | 11.8 GB |  | 54s |
| 02 | 15:25 | T1 | done | 2m56s | 5 | 11.6K  23% | 15.6 | 11.8 GB |  | 50s |
| 03 | 15:28 | T2 | done | 3m12s | 6 | 12.1K  24% | 16.4 | 11.8 GB |  | 56s |
| 04 | 15:31 | T3 | done | 5m24s | 8 | 15.3K  31% | 19.4 | 11.8 GB |  | 49s |
| 05 | 15:36 | T4 | done | 7m01s | 13 (1✗) | 18.1K  36% | 19.1 | 12.1 GB |  | 51s |
| 06 | 15:43 | T5 | done | 4m34s | 10 | 15.4K  31% | 20.0 | 11.8 GB |  | 38s |
| 07 | 15:48 | T6 | done | 4m04s | 9 | 14.9K  30% | 19.2 | 11.8 GB |  | 40s |
| 08 | 15:52 | T7 | done | 2m42s | 8 | 12.2K  24% | 18.3 | 11.8 GB |  | 37s |
| 09 | 15:55 | T8 | done | 3m32s | 7 | 13.3K  27% | 19.1 | 11.8 GB |  | 39s |
| 10 | 15:58 | T9 | done | 4m22s | 6 | 20.5K  41% | 18.4 | 11.8 GB |  | 38s |
| 11 | 16:03 | T10 | done | 4m57s | 10 | 17.8K  36% | 19.6 | 11.9 GB |  | 40s |
| 12 | 16:08 | T11 | done | 4m23s | 9 | 17.8K  36% | 19.7 | 11.8 GB |  | 38s |
| 13 | 16:12 | T12 | done | 4m16s | 10 | 15.9K  32% | 20.8 | 11.8 GB |  | 40s |
| 14 | 16:16 | T13 | done | 4m47s | 7 | 17.5K  35% | 17.9 | 12.2 GB | +0.2 | 41s |
| 15 | 16:21 | T14 | done | 5m09s | 8 | 16.8K  34% | 15.3 | 12.5 GB | +1.0 | 59s |
| 16 | 16:26 | T15 | done | 7m40s | 13 | 22.8K  46% | 16.8 | 12.4 GB |  | 47s |

Artifacts: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`.
Interpretation: `bonsai eval analyze` writes `analysis.md`.
