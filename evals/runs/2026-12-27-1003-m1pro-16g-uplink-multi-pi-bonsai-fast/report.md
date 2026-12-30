# uplink · bonsai PTQ1_0 · fast

**Level 0 of 8 in 16.0 h.** It reached its time limit of 16.0 h.

- measured: 13.508 bytes per reading

> ⚠ The final state doesn't work. Scored instead: the newest copy that does, from 5h51m into the run. `changes.patch` shows the final state.

- run: `2026-12-27-1003-m1pro-16g-uplink-multi-pi-bonsai-fast`, from suite `16g-jobs`
- model: Ternary Bonsai 2.5 27B · PTQ1_0, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `uplink` v2.0, from source @ `0841413`
- versions: bonsai 0.8.0, pi 1.11.0, llama-server prismml 12368 (cefef7c9d), Apple M1 Pro · 16 GB, macOS 26.7.3

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `▆▅█▅▅▄▆▅▅▆▆▇▄▆▆▆▃` | 24m26s | 56m28s | 1h29m |
| peak ctx | `█▄██▄▃▇▇▇▇▇▇███▇▁` | 31.3K | 42.2K | 45.3K |
| speed | `▃▂▅█▅▅▂▃▄▃▁▂▃▄▃▂█` | 11.3 t/s | 11.7 t/s | 12.4 t/s |
| wired | `▃▂▁▁▁▂▂▂▂▂█▆▄▄▄▄▃` | 10.3 GB | 10.5 GB | 10.9 GB |
| swap | `▁▁▁▁▁▁▁▁▁▁▁█▁▁▁▁▁` | +0.0 GB | +1.4 GB | +23.4 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired | swap |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | Sun 10:03 | T0 | context full | 1h01m | 25 (2✗) | 44.6K  90% | 11.6 | 10.4 GB |  |
| 02 | Sun 11:05 | T1 | done | 53m25s | 30 (3✗) | 37.8K  76% | 11.5 | 10.4 GB |  |
| 03 | Sun 11:58 | T2 | context full | 1h29m | 15 (4✗) | 45.1K  91% | 11.9 | 10.3 GB |  |
| 04 | Sun 13:28 | T2 | context full | 52m08s | 14 | 45.1K  91% | 12.4 | 10.3 GB |  |
| 05 | Sun 14:20 | T2 | continues | 46m22s | 23 | 37.3K  75% | 12.0 | 10.3 GB |  |
| 06 | Sun 15:06 | T2 | done | 38m37s | 26 | 35.2K  71% | 11.9 | 10.4 GB |  |
| 07 | Sun 15:45 | T2b | context full | 1h05m | 33 (4✗) | 44.2K  90% | 11.4 | 10.4 GB |  |
| 08 | Sun 16:51 | T2b | context full | 52m05s | 23 (2✗) | 43.7K  89% | 11.6 | 10.4 GB |  |
| 09 | Sun 17:43 | T2b | context full | 56m35s | 23 | 43.5K  88% | 11.8 | 10.4 GB |  |
| 10 | Sun 18:40 | T2b | context full | 58m46s | 24 (2✗) | 43.8K  89% | 11.6 | 10.3 GB |  |
| 11 | Sun 19:38 | T2b | context full | 58m14s | 32 (3✗) | 44.1K  89% | 11.3 | 10.9 GB |  |
| 12 | Sun 20:37 | T3 | context full | 1h16m | 22 (2✗) | 43.6K  88% | 11.5 | 10.8 GB | +23.4 |
| 13 | Sun 21:54 | T3 | context full | 41m43s | 16 | 44.7K  90% | 11.6 | 10.6 GB |  |
| 14 | Sun 22:35 | T3 | context full | 58m54s | 21 (2✗) | 45.1K  91% | 11.8 | 10.6 GB |  |
| 15 | Sun 23:34 | T3 | context full | 1h03m | 25 (8✗) | 45.3K  92% | 11.6 | 10.6 GB |  |
| 16 | Mon 00:38 | T3 | context full | 1h00m | 30 (2✗) | 43.1K  87% | 11.5 | 10.6 GB |  |
| 17 | Mon 01:39 | T4 | time limit | 24m26s | 14 (1✗) | 31.3K  63% | 12.4 | 10.5 GB |  |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 17; 3/10 tasks done |
| time | 11.4 h writing, 4.3 h reading prompts, 0 min running tools |
| start-up | 1m35s per session until the first answer |
| speed | 11.3 tokens/s while writing; by context: 13.4 at 0–16K, 12.4 at 16–24K, 11.6 at 24–32K, 10.9 at 32–40K, 10.3 at 40–48K |
| tokens | 461.7K written, 713.3K read and 8.9M from the cache |
| context | at most 45.3K of 48K; full in 13 sessions |
| thinking | 96% of the text outside tool calls; the reasoning budget cut off 102 of 363 steps, the output limit 0 |
| tool calls | 396, 35 failed |
| memory | wired at most 10.9 GB, available at least 1.0 GB, swap +23.4 GB (at most 23.6 GB), model server 4.3 GB, worst pressure warn |
| power, whole Mac | peak 48 W, average 40 W, 637 Wh |

## Files

- changed by the agent: codec/Makefile, codec/codec.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
