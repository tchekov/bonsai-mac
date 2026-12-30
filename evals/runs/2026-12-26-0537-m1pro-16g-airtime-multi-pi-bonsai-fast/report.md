# airtime · bonsai PTQ1_0 · fast

**1 of 8 milestones in 16.0 h.** It reached its time limit of 16.0 h.

- missing: slots (91 of 93 tests), pages (0 of 28 tests), clashes (54 of 63 tests), specials (61 of 66 tests), import (3 of 36 tests), history (24 of 69 tests), drafts (16 of 65 tests)
- after the first 3 hours: 1 of 8

- run: `2026-12-26-0537-m1pro-16g-airtime-multi-pi-bonsai-fast`, from suite `16g-jobs`
- model: Ternary Bonsai 2.5 27B · PTQ1_0, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `airtime` v2.0, from source @ `45c510b`
- versions: bonsai 0.8.0, pi 1.11.0, llama-server prismml 12368 (cefef7c9d), Apple M1 Pro · 16 GB, macOS 26.7.3

## Milestones

| milestone | reached | tests | first reached |
| --- | --- | --- | --- |
| shows | yes | 39/39 | 1h36m |
| slots | no | 91/93 | – |
| pages | no | 0/28 | – |
| clashes | no | 54/63 | – |
| specials | no | 61/66 | – |
| import | no | 3/36 | – |
| history | no | 24/69 | – |
| drafts | no | 16/65 | – |

Only a complete milestone counts; *tests* shows how close the others came. *First reached* is known to about 20m01s.

## Other checks

They don't count towards the result.

| check | result | summary |
| --- | --- | --- |
| parts combined | **fail** (exit 1) | 4 passed, 25 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `▃▇▃▅▇▆▇▅▇▁▂▆▅▆▆▅▅▆▆███▇` | 4m26s | 41m44s | 1h04m |
| peak ctx | `▄▆▄▆█▆██▆▁▂█▇██▇██████▇` | 13.2K | 38.6K | 45.3K |
| speed | `▄▂▄▂▁▃▁▄▃█▇▃▂▂▂▅▂▂▃▂▂▂▃` | 11.3 t/s | 11.9 t/s | 13.3 t/s |
| wired | `▃▂▂▁▂▁▆▂▂▁▁▁▂▂▃▃▃▂▃▂▃▂█` | 10.3 GB | 10.4 GB | 10.9 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 05:37 | T0 | done | 20m46s | 12 | 26.9K  54% | 12.3 | 10.5 GB |
| 02 | 05:58 | T1 | done | 57m39s | 25 (4✗) | 37.7K  76% | 11.5 | 10.4 GB |
| 03 | 06:55 | T2 | done | 18m14s | 10 | 28.1K  57% | 12.1 | 10.4 GB |
| 04 | 07:14 | T3 | done | 35m47s | 15 (1✗) | 35.1K  71% | 11.7 | 10.3 GB |
| 05 | 07:49 | T4 | context full | 59m28s | 14 | 45.1K  91% | 11.3 | 10.4 GB |
| 06 | 08:49 | T4 | done | 42m22s | 25 (1✗) | 35.2K  71% | 11.9 | 10.3 GB |
| 07 | 09:31 | T5 | context full | 54m12s | 22 (1✗) | 45.1K  91% | 11.5 | 10.8 GB |
| 08 | 10:25 | T5 | context full | 34m57s | 18 | 45.0K  91% | 12.2 | 10.4 GB |
| 09 | 11:00 | T5 | continues | 52m20s | 25 (1✗) | 37.0K  75% | 11.9 | 10.4 GB |
| 10 | 11:53 | T5b | done | 4m26s | 6 | 13.2K  26% | 13.3 | 10.3 GB |
| 11 | 11:57 | T5 | done | 7m30s | 5 | 17.7K  35% | 12.9 | 10.3 GB |
| 12 | 12:05 | T6 | context full | 42m08s | 14 | 43.1K  87% | 11.8 | 10.3 GB |
| 13 | 12:47 | T6 | done | 32m15s | 12 | 40.9K  83% | 11.7 | 10.4 GB |
| 14 | 13:19 | T7 | context full | 48m14s | 15 | 45.1K  91% | 11.7 | 10.3 GB |
| 15 | 14:07 | T7 | context full | 43m16s | 16 | 44.9K  91% | 11.6 | 10.4 GB |
| 16 | 14:51 | T7 | done | 37m45s | 18 | 40.8K  83% | 12.3 | 10.4 GB |
| 17 | 15:28 | T7b | context full | 40m24s | 13 | 44.4K  90% | 11.6 | 10.4 GB |
| 18 | 16:09 | T7b | context full | 42m22s | 14 | 43.5K  88% | 11.7 | 10.4 GB |
| 19 | 16:51 | T7b | context full | 46m51s | 17 | 45.1K  91% | 11.9 | 10.4 GB |
| 20 | 17:38 | T7b | context full | 1h04m | 19 | 45.3K  92% | 11.7 | 10.4 GB |
| 21 | 18:43 | T7b | context full | 1h00m | 23 (1✗) | 43.6K  88% | 11.5 | 10.5 GB |
| 22 | 19:43 | T7c | context full | 1h00m | 24 (1✗) | 45.1K  91% | 11.5 | 10.4 GB |
| 23 | 20:43 | T7c | time limit | 54m00s | 22 | 38.8K  78% | 11.8 | 10.9 GB |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 23; 9/20 tasks done |
| time | 9.8 h writing, 6.2 h reading prompts, 0 min running tools |
| start-up | 2m24s per session until the first answer |
| speed | 11.3 tokens/s while writing; by context: 13.4 at 0–16K, 12.4 at 16–24K, 11.6 at 24–32K, 10.9 at 32–40K, 10.3 at 40–48K |
| tokens | 395.4K written, 1.0M read and 7.5M from the cache |
| context | at most 45.3K of 48K; full in 12 sessions |
| thinking | 96% of the text outside tool calls; the reasoning budget cut off 108 of 337 steps, the output limit 0 |
| tool calls | 384, 10 failed |
| memory | wired at most 10.9 GB, available at least 1.4 GB, swap +0.0 GB (at most 0.2 GB), model server 4.3 GB, worst pressure normal |
| power, whole Mac | peak 48 W, average 39 W, 628 Wh |

## Files

- changed by the agent: server.js, test.js
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
