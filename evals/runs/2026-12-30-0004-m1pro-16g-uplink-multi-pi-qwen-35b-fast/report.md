# uplink · qwen-35b UD-IQ2_XXS · fast

**Not checked yet after 9.1 h.** It was interrupted, and its suite continues it. The checks run once it has ended.

- run: `2026-12-30-0004-m1pro-16g-uplink-multi-pi-qwen-35b-fast`, from suite `16g-jobs-second-try`
- model: Qwen4 35B-A3B · UD-IQ2_XXS, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `uplink` v2.0, from source @ `0841413`
- versions: bonsai 0.8.0, pi 1.11.0, llama-server 13368 (7b923e60a), Apple M1 Pro · 16 GB, macOS 26.7.3

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `▄▂▄▄▂▄█▃▅▄▃▄▆▄▁▄▅▅▄▆▃` | 2m27s | 25m59s | 1h00m |
| peak ctx | `▆▂▆▇▄▇▇▅▄▆▃▆█▇▁▇▆▆▆█▄` | 9.8K | 32.4K | 44.9K |
| speed | `▄▃█▇▃▆▄▄▂▆▆▅▄▄▁▆▆▆▅▅▄` | 17.9 t/s | 19.8 t/s | 21.5 t/s |
| wired | `▅▂▁▂▁▂▂▂▂▂▂▁▁▁▁▁▂▁▂▂█` | 11.5 GB | 11.6 GB | 12.0 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 00:04 | T0 | done | 25m13s | 23 (4✗) | 37.1K  75% | 19.6 | 11.8 GB |
| 02 | 00:30 | T1 | done | 5m27s | 8 | 13.6K  27% | 19.0 | 11.6 GB |
| 03 | 00:35 | T2 | continues | 28m30s | 12 | 35.6K  72% | 21.5 | 11.5 GB |
| 04 | 01:04 | T2 | blocked | 24m19s | 15 | 38.0K  77% | 20.9 | 11.6 GB |
| 05 | 01:28 | T3 | continues | 11m00s | 7 | 23.3K  47% | 19.1 | 11.5 GB |
| 06 | 01:39 | T3 | continues | 21m52s | 10 | 38.8K  78% | 20.5 | 11.5 GB |
| 07 | 02:01 | T3 | hung | 1h00m | 24 (2✗) | 40.3K  81% | 19.5 | 11.6 GB |
| 08 | 03:01 | T3 | continues | 16m39s | 19 (1✗) | 31.1K  63% | 19.2 | 11.5 GB |
| 09 | 03:18 | T3 | hung | 35m03s | 13 (2✗) | 22.4K  45% | 18.7 | 11.5 GB |
| 10 | 03:53 | T3 | continues | 24m13s | 14 | 35.7K  72% | 20.6 | 11.6 GB |
| 11 | 04:17 | T3b | hung | 15m46s | 7 | 19.1K  38% | 20.4 | 11.6 GB |
| 12 | 04:33 | T3b | continues | 24m46s | 24 (4✗) | 36.9K  75% | 19.8 | 11.5 GB |
| 13 | 04:58 | T3b | context full | 40m15s | 38 (7✗) | 44.1K  89% | 19.6 | 11.5 GB |
| 14 | 05:38 | T3b | continues | 24m55s | 17 (1✗) | 38.4K  78% | 19.4 | 11.5 GB |
| 15 | 06:03 | T3b | done | 2m27s | 5 | 9.8K  19% | 17.9 | 11.5 GB |
| 16 | 06:05 | T4 | continues | 29m31s | 19 | 41.0K  83% | 20.2 | 11.5 GB |
| 17 | 06:35 | T4 | continues | 36m25s | 17 (1✗) | 35.2K  71% | 20.6 | 11.6 GB |
| 18 | 07:11 | T4 | continues | 31m46s | 15 (1✗) | 37.0K  75% | 20.5 | 11.5 GB |
| 19 | 07:43 | T4 | continues | 30m01s | 25 (3✗) | 35.6K  72% | 20.1 | 11.5 GB |
| 20 | 08:13 | T4 | context full | 44m00s | 26 (7✗) | 44.9K  91% | 19.8 | 11.6 GB |
| 21 | 08:57 | T4 | interrupted | 13m17s | 10 | 23.1K  46% | 19.4 | 12.0 GB |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 21; 3/15 tasks done |
| time | 6.0 h writing, 1.8 h reading prompts, 0 min running tools |
| start-up | 1m10s per session until the first answer |
| speed | 20.6 tokens/s while writing; by context: 20.7 at 0–16K, 20.8 at 16–24K, 20.6 at 24–32K, 20.4 at 32–40K, 19.3 at 40–48K |
| tokens | 445.5K written, 680.3K read and 6.3M from the cache |
| context | at most 44.9K of 48K; full in 2 sessions |
| thinking | 93% of the text outside tool calls; the reasoning budget cut off 116 of 340 steps, the output limit 3 |
| tool calls | 348, 33 failed |
| memory | wired at most 12.0 GB, available at least 0.9 GB, swap +0.0 GB (at most 0.2 GB), model server 2.0 GB, worst pressure warn |
| power, whole Mac | peak 36 W, average 26 W, 236 Wh |

## Files

- changed by the agent: codec/Makefile, codec/codec.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
