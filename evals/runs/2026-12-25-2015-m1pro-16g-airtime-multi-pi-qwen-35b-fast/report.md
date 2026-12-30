# airtime · qwen-35b UD-IQ2_XXS · fast

**3 of 8 milestones in 9.3 h.** The agent said it was finished.

- missing: clashes (62 of 63 tests), specials (61 of 66 tests), import (27 of 36 tests), history (61 of 68 tests), drafts (51 of 60 tests)
- after the first 3 hours: 2 of 8

- run: `2026-12-25-2015-m1pro-16g-airtime-multi-pi-qwen-35b-fast`, from suite `16g-jobs`
- model: Qwen4 35B-A3B · UD-IQ2_XXS, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `airtime` v2.0, from source @ `45c510b`
- versions: bonsai 0.8.0, pi 1.11.0, llama-server 13368 (7b923e60a), Apple M1 Pro · 16 GB, macOS 26.7.3

## Milestones

| milestone | reached | tests | first reached |
| --- | --- | --- | --- |
| shows | yes | 39/39 | 57m00s |
| slots | yes | 93/93 | 2h00m |
| pages | yes | 28/28 | 9h06m |
| clashes | no | 62/63 | – |
| specials | no | 61/66 | – |
| import | no | 27/36 | – |
| history | no | 61/68 | – |
| drafts | no | 51/60 | – |

Only a complete milestone counts; *tests* shows how close the others came. *First reached* is known to about 11m39s.

## Other checks

They don't count towards the result.

| check | result | summary |
| --- | --- | --- |
| parts combined | **fail** (exit 1) | 16 passed, 12 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `▄▂▃▄▄▄▃▆▅██▃▇▇▄▆▄▄▆▇▆▇▅▇▂▆▂▄▄▅` | 4m56s | 18m37s | 33m32s |
| peak ctx | `▃▂▃▅▄▄▂▆▅▆█▄▇█▅▅▄▅▆▆▆█▆█▁█▂▄▅▆` | 16.0K | 32.7K | 45.1K |
| speed | `▆▇▃▂▆▅█▂▁▂▅▄▂▅▃▄▄▇▄▄▁▅▅▄▆▄▇▃▆▄` | 18.3 t/s | 19.5 t/s | 20.9 t/s |
| wired | `▇▄▄▄▄▂▁▅▇▄▂▁█▃▄▆▄▁▄▇▁▇▆▆▅▃▄▄▄▄` | 11.4 GB | 11.5 GB | 11.6 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | Fri 20:15 | T0 | done | 13m29s | 7 | 25.2K  51% | 20.1 | 11.5 GB |
| 02 | Fri 20:28 | T1 | done | 6m14s | 11 | 22.1K  44% | 20.4 | 11.5 GB |
| 03 | Fri 20:35 | T2 | done | 11m07s | 14 (1✗) | 25.4K  51% | 19.2 | 11.4 GB |
| 04 | Fri 20:46 | T3 | done | 15m10s | 18 | 33.2K  67% | 18.8 | 11.4 GB |
| 05 | Fri 21:01 | T4 | done | 12m05s | 17 | 28.9K  58% | 20.0 | 11.4 GB |
| 06 | Fri 21:13 | T5 | done | 12m15s | 14 | 26.7K  54% | 19.7 | 11.4 GB |
| 07 | Fri 21:25 | T6 | done | 7m36s | 11 | 22.1K  44% | 20.9 | 11.4 GB |
| 08 | Fri 21:33 | T7 | done | 24m34s | 30 | 34.7K  70% | 18.8 | 11.5 GB |
| 09 | Fri 21:57 | T8 | done | 20m12s | 22 | 34.5K  70% | 18.3 | 11.5 GB |
| 10 | Fri 22:18 | T9 | done | 31m39s | 32 | 36.0K  73% | 18.7 | 11.5 GB |
| 11 | Fri 22:49 | T10 | context full | 33m32s | 26 | 43.9K  89% | 19.7 | 11.4 GB |
| 12 | Fri 23:23 | T10 | done | 11m03s | 15 | 27.4K  55% | 19.2 | 11.4 GB |
| 13 | Fri 23:34 | T11 | done | 28m26s | 28 (1✗) | 39.3K  79% | 18.8 | 11.6 GB |
| 14 | Sat 00:02 | T12 | context full | 31m08s | 36 (2✗) | 43.6K  88% | 19.7 | 11.4 GB |
| 15 | Sat 00:34 | T12 | done | 13m10s | 20 | 31.7K  64% | 19.1 | 11.4 GB |
| 16 | Sat 00:47 | T13 | done | 22m16s | 28 (1✗) | 34.5K  70% | 19.6 | 11.5 GB |
| 17 | Sat 01:09 | T14 | done | 13m04s | 13 (1✗) | 27.4K  55% | 19.6 | 11.4 GB |
| 18 | Sat 01:22 | T15 | done | 15m57s | 15 | 33.0K  67% | 20.4 | 11.4 GB |
| 19 | Sat 01:38 | T16 | continues | 22m43s | 18 (1✗) | 36.6K  74% | 19.5 | 11.5 GB |
| 20 | Sat 02:01 | T16 | done | 29m00s | 39 (1✗) | 38.2K  77% | 19.4 | 11.5 GB |
| 21 | Sat 02:30 | T17 | done | 21m58s | 21 | 35.1K  71% | 18.5 | 11.4 GB |
| 22 | Sat 02:52 | T18 | context full | 30m34s | 21 | 45.1K  91% | 19.6 | 11.6 GB |
| 23 | Sat 03:22 | T18 | continues | 20m00s | 18 | 36.5K  74% | 19.7 | 11.5 GB |
| 24 | Sat 03:42 | T18 | context full | 29m13s | 35 | 43.4K  88% | 19.4 | 11.5 GB |
| 25 | Sat 04:12 | T18 | done | 5m58s | 11 | 16.0K  32% | 20.0 | 11.5 GB |
| 26 | Sat 04:18 | T19 | context full | 25m34s | 24 | 43.2K  87% | 19.6 | 11.4 GB |
| 27 | Sat 04:43 | T19 | done | 4m56s | 9 | 18.1K  36% | 20.4 | 11.4 GB |
| 28 | Sat 04:48 | T20 | done | 13m29s | 16 | 30.4K  61% | 19.0 | 11.4 GB |
| 29 | Sat 05:02 | T21 | done | 13m17s | 24 | 33.5K  68% | 20.0 | 11.4 GB |
| 30 | Sat 05:15 | T22 | done | 18m36s | 18 | 34.7K  70% | 19.5 | 11.4 GB |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 30; 23/23 tasks done |
| time | 6.4 h writing, 2.7 h reading prompts, 0 min running tools |
| start-up | 1m15s per session until the first answer |
| speed | 19.9 tokens/s while writing; by context: 20.4 at 0–16K, 20.3 at 16–24K, 19.6 at 24–32K, 19.7 at 32–40K, 19.7 at 40–48K |
| tokens | 457.2K written, 1.0M read and 13.0M from the cache |
| context | at most 45.1K of 48K; full in 5 sessions |
| thinking | 95% of the text outside tool calls; the reasoning budget cut off 72 of 568 steps, the output limit 0 |
| tool calls | 611, 8 failed |
| memory | wired at most 11.6 GB, available at least 1.0 GB, swap +0.0 GB (at most 0.2 GB), model server 2.0 GB, worst pressure warn |
| power, whole Mac | peak 37 W, average 27 W, 253 Wh |

## Files

- changed by the agent: lib/clash.js, lib/dates.js, lib/drafts.js, lib/import.js, lib/pages.js, lib/schedule.js, lib/store.js, lib/validate.js, package.json, server.js, test/clash.test.js, test/dates.test.js, test/day-specials.test.js, test/day.test.js, test/drafts-compare.test.js, test/drafts-publish.test.js, test/drafts-scoped.test.js, test/drafts.test.js, test/history.test.js, test/import-parse.test.js, test/import.test.js, test/pages-day.test.js, test/pages-shows.test.js, test/schedule.test.js, test/server.test.js, test/shows.test.js, test/slots.test.js, test/specials.test.js, test/undo-conflict.test.js, test/undo.test.js, test/validate.test.js
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
