# sqlite-reports · qwen-35b UD-IQ2_XXS · fast

**10 of 32 hidden tests passed after 17 min.** It was interrupted.

- run: `2026-12-17-1703-m1pro-16g-sqlite-reports-multi-pi-qwen-35b-fast`, from suite `16g-variety`
- model: Qwen4 35B-A3B · UD-IQ2_XXS, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `sqlite-reports` v1.0, from source @ `3f23894`
- versions: bonsai 0.6.0, pi 1.8.0, llama-server 13368 (7b923e60a), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| hidden report tests | **fail** (exit 1) | report tests: 10 passed, 22 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `█▄▄▂` | 1m03s | 4m11s | 8m26s |
| peak ctx | `█▆▆▁` | 4.0K | 11.0K | 15.5K |
| speed | `▄▂▁█` | 15.3 t/s | 16.4 t/s | 18.0 t/s |
| wired | `▁▁█▃` | 12.0 GB | 12.1 GB | 12.4 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 17:03 | T0 | done | 8m26s | 13 (2✗) | 15.5K  31% | 16.6 | 12.0 GB |
| 02 | 17:12 | T1 | done | 4m09s | 12 | 12.7K  25% | 15.8 | 12.0 GB |
| 03 | 17:16 | T2 | done | 3m08s | 7 | 11.7K  23% | 15.3 | 12.4 GB |
| 04 | 17:19 | T3 | interrupted | 1m03s | 1 | 4.0K   8% | 18.0 | 12.1 GB |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 4; 3/15 tasks done |
| time | 9 min writing, 8 min reading prompts, 0 min running tools |
| start-up | 53s per session until the first answer |
| speed | 16.2 tokens/s while writing |
| tokens | 8.6K written, 35.3K read and 279.9K from the cache |
| context | at most 15.5K of 48K; full in 0 sessions |
| thinking | 82% of the text outside tool calls; the reasoning budget cut off 0 of 30 steps, the output limit 0 |
| tool calls | 33, 2 failed |
| memory | wired at most 12.4 GB, available at least 0.7 GB, swap +0.0 GB (at most 0.2 GB), model server 1.9 GB, worst pressure warn |

## Files

- changed by the agent: migrations/002_member_names.sql, reports/01_stations_by_district.sql
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
