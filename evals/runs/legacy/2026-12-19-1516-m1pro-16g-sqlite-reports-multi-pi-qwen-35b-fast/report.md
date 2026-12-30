# sqlite-reports · qwen-35b UD-IQ2_XXS · fast

**32 of 32 hidden tests passed after 1.3 h.** The agent said it was finished.

- run: `2026-12-19-1516-m1pro-16g-sqlite-reports-multi-pi-qwen-35b-fast`, from suite `16g-repeats`
- model: Qwen4 35B-A3B · UD-IQ2_XXS, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `sqlite-reports` v1.0, from source @ `3f23894`
- versions: bonsai 0.6.0, pi 1.8.0, llama-server 13368 (7b923e60a), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| hidden report tests | pass | report tests: 32 passed, 0 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `█▃▄▅▇▅▄▃▄▅▅▅▄▅▅▇` | 2m42s | 4m51s | 8m34s |
| peak ctx | `▄▁▁▃▅▃▃▁▂▇▅▅▄▅▄█` | 11.6K | 16.2K | 22.8K |
| speed | `▆▃▄▇▆▇▇▆▆▆▇▇█▅▁·` | 12.9 t/s | 18.3 t/s | 20.8 t/s |
| wired | `▁▁▁▁▄▁▁▂▁▁▂▁▁▅█▇` | 11.8 GB | 11.9 GB | 12.5 GB |
| swap | `▁▁▁▁▁▁▁▁▁▁▁▁▁▃█▁` | +0.0 GB | +0.1 GB | +1.0 GB |

The speeds leave out the time in which the Mac was swapping because other programs needed memory, and steps in which it slept. A session without a speed had no other time.

| # | started | task | result | time | tools | peak ctx | t/s | wired | swap |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 15:16 | T0 | done | 8m34s | 9 | 16.4K  33% | 18.3 | 11.8 GB |  |
| 02 | 15:25 | T1 | done | 2m56s | 5 | 11.6K  23% | 15.6 | 11.8 GB |  |
| 03 | 15:28 | T2 | done | 3m12s | 6 | 12.1K  24% | 16.4 | 11.8 GB |  |
| 04 | 15:31 | T3 | done | 5m24s | 8 | 15.3K  31% | 19.4 | 11.8 GB |  |
| 05 | 15:36 | T4 | done | 7m01s | 13 (1✗) | 18.1K  36% | 19.1 | 12.1 GB |  |
| 06 | 15:43 | T5 | done | 4m34s | 10 | 15.4K  31% | 20.0 | 11.8 GB |  |
| 07 | 15:48 | T6 | done | 4m04s | 9 | 14.9K  30% | 19.2 | 11.8 GB |  |
| 08 | 15:52 | T7 | done | 2m42s | 8 | 12.2K  24% | 18.3 | 11.8 GB |  |
| 09 | 15:55 | T8 | done | 3m32s | 7 | 13.3K  27% | 19.1 | 11.8 GB |  |
| 10 | 15:58 | T9 | done | 4m22s | 6 | 20.5K  41% | 18.4 | 11.8 GB |  |
| 11 | 16:03 | T10 | done | 4m57s | 10 | 17.8K  36% | 19.6 | 11.9 GB |  |
| 12 | 16:08 | T11 | done | 4m23s | 9 | 17.8K  36% | 19.7 | 11.8 GB |  |
| 13 | 16:12 | T12 | done | 4m16s | 10 | 15.9K  32% | 20.8 | 11.8 GB |  |
| 14 | 16:16 | T13 | done | 4m47s | 7 | 17.5K  35% | 17.9 | 12.2 GB | +0.2 |
| 15 | 16:21 | T14 | done | 5m09s | 8 | 16.8K  34% | 12.9 | 12.5 GB | +1.0 |
| 16 | 16:26 | T15 | done | 7m40s | 13 | 22.8K  46% |  | 12.4 GB |  |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 16; 16/16 tasks done |
| time | 37 min writing, 40 min reading prompts, 0 min running tools |
| start-up | 45s per session until the first answer |
| speed | 19.0 tokens/s while writing; by context: 19.0 at 0–16K, 18.7 at 16–24K; without 12 min in which the Mac was swapping, which cost about 2 min |
| tokens | 41.5K written, 217.2K read and 1.3M from the cache |
| context | at most 22.8K of 48K; full in 0 sessions |
| thinking | 82% of the text outside tool calls; the reasoning budget cut off 2 of 121 steps, the output limit 0 |
| tool calls | 138, 1 failed |
| memory | wired at most 12.5 GB, available at least 0.6 GB, swap +1.0 GB (at most 1.4 GB), model server 1.9 GB, worst pressure warn |
| power, whole Mac | peak 35 W, average 27 W, 34 Wh |

## Files

- changed by the agent: migrations/002_member_names.sql, reports/01_stations_by_district.sql, reports/02_open_rentals.sql, reports/03_revenue_by_month.sql, reports/04_top_members.sql, reports/05_duration_by_kind.sql, reports/06_station_balance.sql, reports/07_members_without_rentals.sql, reports/08_busiest_hours.sql, reports/09_daily_revenue.sql, reports/10_frequent_routes.sql, reports/11_bike_usage.sql, reports/12_retention.sql
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
