# uplink · glimmer UD-IQ2_XXS · fast

**Level 5 of 8 in 8.3 h.** The agent said it was finished.

- measured: 2.270 bytes per reading
- after the first 3 hours: level 2

- run: `2026-12-28-0210-m1pro-16g-uplink-multi-pi-glimmer-fast`, from suite `16g-jobs`
- model: Muse Glimmer 1.5 30B · UD-IQ2_XXS, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `uplink` v2.0, from source @ `0841413`
- versions: bonsai 0.8.0, pi 1.11.0, llama-server 13368 (7b923e60a), Apple M1 Pro · 16 GB, macOS 26.7.3

## Levels

| level | first reached |
| ---: | ---: |
| 1 | 1h45m |
| 2 | 2h24m |
| 3 | 5h54m |
| 4 | 6h27m |
| 5 | 7h51m |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `▅▅▄▄▄▄▃▅▄▅▅▅▄█▃▃▄▅▇▃▃` | 11m49s | 23m47s | 49m50s |
| peak ctx | `▆▄▂▂▂▄▃▄▃▄▄▄▅█▃▃▃▆█▁▂` | 16.8K | 23.9K | 34.9K |
| speed | `▁▅▃▇▃▂▃▃▅▇▄█▂▄▂▁▁▂▂▅▄` | 6.6 t/s | 7.0 t/s | 7.6 t/s |
| wired | `▂▄▄▂▃▃▂▄▂▂▄▂▄▃▄▂▂█▃▃▁` | 12.0 GB | 12.1 GB | 12.4 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 02:10 | T0 | done | 29m22s | 15 | 28.5K  57% | 6.7 | 12.1 GB |
| 02 | 02:39 | T1 | done | 29m20s | 19 | 24.0K  48% | 7.2 | 12.2 GB |
| 03 | 03:09 | T2 | done | 24m44s | 12 (1✗) | 20.6K  41% | 6.8 | 12.2 GB |
| 04 | 03:33 | T3 | done | 20m52s | 6 | 19.7K  40% | 7.4 | 12.1 GB |
| 05 | 03:54 | T4 | done | 19m14s | 14 (2✗) | 20.3K  41% | 6.9 | 12.1 GB |
| 06 | 04:13 | T5 | done | 21m18s | 12 (1✗) | 23.4K  47% | 6.8 | 12.1 GB |
| 07 | 04:35 | T6 | done | 14m03s | 12 (1✗) | 21.0K  42% | 6.9 | 12.1 GB |
| 08 | 04:49 | T7 | done | 26m31s | 17 (1✗) | 23.6K  47% | 6.9 | 12.2 GB |
| 09 | 05:15 | T8 | done | 17m57s | 14 (1✗) | 21.8K  44% | 7.1 | 12.1 GB |
| 10 | 05:33 | T9 | continues | 27m17s | 5 | 24.5K  49% | 7.4 | 12.1 GB |
| 11 | 06:01 | T9 | continues | 27m09s | 4 (1✗) | 24.7K  50% | 7.0 | 12.2 GB |
| 12 | 06:28 | T9 | continues | 26m03s | 5 | 24.7K  50% | 7.6 | 12.1 GB |
| 13 | 06:54 | T9 | continues | 20m03s | 16 (2✗) | 26.1K  53% | 6.8 | 12.2 GB |
| 14 | 07:14 | T9 | done | 49m50s | 17 (1✗) | 34.7K  70% | 7.1 | 12.1 GB |
| 15 | 08:04 | T9b | done | 17m27s | 10 | 22.4K  45% | 6.8 | 12.2 GB |
| 16 | 08:21 | T9c | done | 16m28s | 11 (1✗) | 20.8K  42% | 6.6 | 12.1 GB |
| 17 | 08:38 | T9d | done | 17m50s | 12 | 20.9K  42% | 6.7 | 12.1 GB |
| 18 | 08:55 | T10 | done | 25m52s | 22 | 29.1K  59% | 6.7 | 12.4 GB |
| 19 | 09:21 | T11 | done | 39m30s | 15 | 34.9K  70% | 6.7 | 12.1 GB |
| 20 | 10:01 | T12 | done | 16m49s | 8 | 16.8K  34% | 7.2 | 12.1 GB |
| 21 | 10:18 | T13 | done | 11m49s | 13 (1✗) | 18.4K  37% | 7.0 | 12.0 GB |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 21; 17/17 tasks done |
| time | 6.5 h writing, 1.8 h reading prompts, 0 min running tools |
| start-up | 2m25s per session until the first answer |
| speed | 6.4 tokens/s while writing; by context: 6.5 at 0–16K, 6.4 at 16–24K, 6.3 at 24–32K, 6.2 at 32–40K |
| tokens | 150.9K written, 345.9K read and 4.1M from the cache |
| context | at most 34.9K of 48K; full in 0 sessions |
| thinking | 95% of the text outside tool calls; the reasoning budget cut off 0 of 252 steps, the output limit 0 |
| tool calls | 259, 13 failed |
| memory | wired at most 12.4 GB, available at least 0.8 GB, swap +0.0 GB (at most 0.5 GB), model server 1.4 GB, worst pressure warn |
| power, whole Mac | peak 43 W, average 38 W, 316 Wh |

## Files

- changed by the agent: codec/Makefile, codec/codec.c, tests/gen_edge.py
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
