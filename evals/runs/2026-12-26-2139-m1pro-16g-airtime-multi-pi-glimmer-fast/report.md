# airtime · glimmer UD-IQ2_XXS · fast

**8 of 8 milestones in 12.0 h.** The agent said it was finished.

- after the first 3 hours: 2 of 8

- run: `2026-12-26-2139-m1pro-16g-airtime-multi-pi-glimmer-fast`, from suite `16g-jobs`
- model: Muse Glimmer 1.5 30B · UD-IQ2_XXS, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `airtime` v2.0, from source @ `45c510b`
- versions: bonsai 0.8.0, pi 1.11.0, llama-server 13368 (7b923e60a), Apple M1 Pro · 16 GB, macOS 26.7.3

## Milestones

| milestone | reached | tests | first reached |
| --- | --- | --- | --- |
| shows | yes | 39/39 | 1h09m |
| slots | yes | 93/93 | 2h54m |
| pages | yes | 28/28 | 4h09m |
| clashes | yes | 63/63 | 3h42m |
| specials | yes | 66/66 | 6h00m |
| import | yes | 36/36 | 7h09m |
| history | yes | 68/68 | 8h21m |
| drafts | yes | 60/60 | 9h42m |

Only a complete milestone counts; *tests* shows how close the others came. *First reached* is known to about 14m58s.

## Other checks

They don't count towards the result.

| check | result | summary |
| --- | --- | --- |
| parts combined | pass | 26 passed, 0 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `▄▃▄▄▆▄▆▃█▆▄█▄▆▅▅▆▆▅▅▅▃▇▄▄█` | 13m28s | 27m36s | 47m37s |
| peak ctx | `▂▁▂▃▃▃▄▃▇▅▂█▃▅▄▅▄▆▄▅█▄▇▃▃▅` | 13.9K | 28.0K | 43.9K |
| speed | `▂█▇▅▅▄▄▄▅▃▄▁▅▅▅▆▄▄▄█▅▁▄▅▆▂` | 6.5 t/s | 6.9 t/s | 7.4 t/s |
| wired | `█▂▅▁▄▃▄▁▂▂▅▂▄▂▅▂▅▁▂▁▂▂▆▁▁▂` | 11.9 GB | 12.0 GB | 12.2 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | Sat 21:39 | T0 | done | 17m33s | 10 | 20.1K  40% | 6.6 | 12.2 GB |
| 02 | Sat 21:57 | T1 | done | 13m52s | 13 (1✗) | 13.9K  28% | 7.4 | 12.0 GB |
| 03 | Sat 22:11 | T2 | done | 22m15s | 14 | 18.0K  36% | 7.2 | 12.1 GB |
| 04 | Sat 22:33 | T3 | done | 19m17s | 15 | 20.4K  41% | 7.0 | 11.9 GB |
| 05 | Sat 22:52 | T4 | hung | 31m38s | 15 | 22.4K  45% | 7.0 | 12.0 GB |
| 06 | Sat 23:24 | T4 | done | 21m08s | 22 (1✗) | 22.0K  44% | 6.8 | 12.0 GB |
| 07 | Sat 23:45 | T5 | done | 35m28s | 20 | 28.0K  56% | 6.9 | 12.0 GB |
| 08 | Sun 00:21 | T6 | done | 13m28s | 12 | 20.5K  41% | 6.9 | 11.9 GB |
| 09 | Sun 00:34 | T7 | done | 45m59s | 20 | 39.1K  79% | 7.0 | 12.0 GB |
| 10 | Sun 01:20 | T8 | done | 35m03s | 19 | 32.8K  66% | 6.8 | 11.9 GB |
| 11 | Sun 01:55 | T9 | done | 17m45s | 13 | 20.3K  41% | 6.9 | 12.1 GB |
| 12 | Sun 02:13 | T10 | context full | 47m14s | 13 | 43.9K  89% | 6.5 | 12.0 GB |
| 13 | Sun 03:00 | T10 | done | 22m21s | 17 | 24.2K  49% | 6.9 | 12.0 GB |
| 14 | Sun 03:23 | T11 | done | 33m01s | 16 | 30.1K  61% | 7.0 | 12.0 GB |
| 15 | Sun 03:56 | T12 | done | 29m54s | 12 | 26.5K  53% | 7.0 | 12.1 GB |
| 16 | Sun 04:25 | T13 | done | 30m03s | 19 | 32.2K  65% | 7.1 | 11.9 GB |
| 17 | Sun 04:56 | T14 | done | 33m26s | 18 | 27.9K  56% | 6.8 | 12.1 GB |
| 18 | Sun 05:29 | T15 | done | 31m15s | 11 | 37.1K  75% | 6.8 | 11.9 GB |
| 19 | Sun 06:00 | T16 | done | 27m21s | 11 | 27.8K  56% | 6.9 | 12.0 GB |
| 20 | Sun 06:28 | T17 | done | 26m01s | 14 | 31.9K  64% | 7.3 | 11.9 GB |
| 21 | Sun 06:54 | T18 | context full | 28m03s | 13 | 43.2K  87% | 7.0 | 12.0 GB |
| 22 | Sun 07:22 | T18 | done | 14m38s | 12 | 28.0K  57% | 6.6 | 11.9 GB |
| 23 | Sun 07:36 | T19 | continues | 37m59s | 20 | 40.2K  81% | 6.9 | 12.1 GB |
| 24 | Sun 08:14 | T19 | done | 17m23s | 16 | 24.5K  49% | 7.0 | 11.9 GB |
| 25 | Sun 08:32 | T19b | done | 17m58s | 13 | 22.5K  45% | 7.2 | 11.9 GB |
| 26 | Sun 08:50 | T19c | done | 47m37s | 24 (1✗) | 30.2K  61% | 6.6 | 11.9 GB |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 26; 22/22 tasks done |
| time | 8.7 h writing, 2.8 h reading prompts, 0 min running tools |
| start-up | 2m50s per session until the first answer |
| speed | 6.4 tokens/s while writing; by context: 6.6 at 0–16K, 6.4 at 16–24K, 6.3 at 24–32K, 6.2 at 32–40K, 6.1 at 40–48K |
| tokens | 200.3K written, 549.0K read and 6.1M from the cache |
| context | at most 43.9K of 48K; full in 2 sessions |
| thinking | 94% of the text outside tool calls; the reasoning budget cut off 0 of 329 steps, the output limit 0 |
| tool calls | 402, 3 failed |
| memory | wired at most 12.2 GB, available at least 0.8 GB, swap +0.0 GB (at most 0.2 GB), model server 1.4 GB, worst pressure warn |
| power, whole Mac | peak 43 W, average 37 W, 439 Wh |

## Files

- changed by the agent: lib/dates.js, lib/import.js, lib/router.js, lib/schedule.js, lib/store.js, lib/validate.js, lib/web.js, server.js, tests/clashes.test.js, tests/dates.test.js, tests/day-rules.test.js, tests/day-slots.test.js, tests/day-specials.test.js, tests/delete-guard.test.js, tests/drafts-compare.test.js, tests/drafts-publish.test.js, tests/drafts.test.js, tests/helpers.js, tests/history.test.js, tests/import-parse.test.js, tests/import.test.js, tests/shows.test.js, tests/slots.test.js, tests/smoke.test.js, tests/specials.test.js, tests/undo.test.js, tests/web.test.js
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
