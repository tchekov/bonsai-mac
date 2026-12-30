# sqlite-reports · qwen-35b UD-IQ2_XXS · fast

**32 of 32 hidden tests passed after 1.7 h.** The agent said it was finished.

- run: `2026-12-20-0805-m1pro-16g-sqlite-reports-multi-pi-qwen-35b-fast`, from suite `16g-repeats`
- model: Qwen4 35B-A3B · UD-IQ2_XXS, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `sqlite-reports` v1.0, from source @ `3f23894`
- versions: bonsai 0.7.0, pi 1.8.0, llama-server 13368 (7b923e60a), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| hidden report tests | pass | report tests: 32 passed, 0 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `█▃▃▃▃▆▃▅▆▄▃▆▄▃▄` | 3m14s | 6m41s | 14m15s |
| peak ctx | `▅▁▂▂▂▆▂▅▆▄▄█▅▄▄` | 12.7K | 17.7K | 24.6K |
| speed | `▁▄▆▆██▄▆▆▄▄▄▆▃▁` | 13.0 t/s | 15.7 t/s | 18.0 t/s |
| wired | `▁▁▁█▂▂▂▅▃▂▃▂▂▂▂` | 11.8 GB | 12.0 GB | 12.5 GB |
| swap | `▂▁▁█▁▁▁▁▁▁▁▁▁▁▁` | +0.0 GB | +0.0 GB | +0.1 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 08:05 | T0 | done | 14m15s | 10 | 19.0K  38% | 13.2 | 11.9 GB |
| 02 | 08:19 | T1 | done | 3m19s | 9 | 12.7K  25% | 15.2 | 11.9 GB |
| 03 | 08:22 | T2 | done | 4m22s | 12 | 14.2K  28% | 16.3 | 11.8 GB |
| 04 | 08:27 | T3 | done | 4m31s | 9 | 14.0K  28% | 16.4 | 12.5 GB |
| 05 | 08:31 | T4 | done | 3m14s | 7 | 13.6K  27% | 17.8 | 11.9 GB |
| 06 | 08:34 | T5 | done | 10m06s | 17 | 21.9K  44% | 18.0 | 11.9 GB |
| 07 | 08:44 | T6 | done | 3m54s | 9 | 14.8K  30% | 15.2 | 11.9 GB |
| 08 | 08:48 | T7 | done | 7m16s | 15 (2✗) | 19.0K  38% | 16.4 | 12.2 GB |
| 09 | 08:56 | T8 | done | 10m00s | 16 | 21.7K  44% | 16.5 | 12.0 GB |
| 10 | 09:06 | T9 | done | 5m49s | 7 | 17.4K  35% | 15.2 | 11.9 GB |
| 11 | 09:11 | T10 | done | 4m49s | 8 | 17.4K  35% | 15.2 | 12.0 GB |
| 12 | 09:16 | T11 | done | 11m02s | 16 (1✗) | 24.6K  50% | 15.3 | 12.0 GB |
| 13 | 09:27 | T12 | done | 5m34s | 10 (1✗) | 19.0K  38% | 16.7 | 11.9 GB |
| 14 | 09:33 | T13 | done | 5m02s | 7 | 18.1K  36% | 14.5 | 12.0 GB |
| 15 | 09:38 | T14 | done | 6m55s | 14 | 18.4K  37% | 13.0 | 11.9 GB |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 15; 15/15 tasks done |
| time | 1.0 h writing, 40 min reading prompts, 0 min running tools |
| start-up | 50s per session until the first answer |
| speed | 15.6 tokens/s while writing; by context: 15.3 at 0–16K, 15.9 at 16–24K, 14.6 at 24–32K |
| tokens | 56.5K written, 212.5K read and 1.9M from the cache |
| context | at most 24.6K of 48K; full in 0 sessions |
| thinking | 86% of the text outside tool calls; the reasoning budget cut off 3 of 145 steps, the output limit 0 |
| tool calls | 166, 4 failed |
| memory | wired at most 12.5 GB, available at least 0.7 GB, swap +0.1 GB (at most 0.3 GB), model server 1.9 GB, worst pressure warn |
| power, whole Mac | peak 41 W, average 32 W, 53 Wh |

## Files

- changed by the agent: migrations/002_member_names.sql, reports/01_stations_by_district.sql, reports/02_open_rentals.sql, reports/03_revenue_by_month.sql, reports/04_top_members.sql, reports/05_duration_by_kind.sql, reports/06_station_balance.sql, reports/07_members_without_rentals.sql, reports/08_busiest_hours.sql, reports/09_daily_revenue.sql, reports/10_frequent_routes.sql, reports/11_bike_usage.sql, reports/12_retention.sql
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
