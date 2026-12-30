# calendar-rules · glimmer UD-IQ2_XXS · fast

**3 of 8 milestones in 16.0 h.** It reached its time limit of 16.0 h.

- missing: closed (lost later, 27 of 29 tests), moves (32 of 33 tests), conflicts (0 of 28 tests), undo (1 of 28 tests), ical (3 of 33 tests)
- after the first 3 hours: 1 of 8

- run: `2026-12-29-0438-m1pro-16g-calendar-rules-multi-pi-glimmer-fast`, from suite `16g-jobs`
- model: Muse Glimmer 1.5 30B · UD-IQ2_XXS, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `calendar-rules` v2.0, from source @ `1727647`
- versions: bonsai 0.8.0, pi 1.11.0, llama-server 13368 (7b923e60a), Apple M1 Pro · 16 GB, macOS 26.7.3

## Milestones

| milestone | reached | tests | first reached |
| --- | --- | --- | --- |
| tags | yes | 28/28 | 2h12m |
| mask | yes | 28/28 | 6h54m |
| free | yes | 30/30 | 15h15m |
| closed | no | 27/29 | 12h30m, lost later |
| moves | no | 32/33 | – |
| conflicts | no | 0/28 | – |
| undo | no | 1/28 | – |
| ical | no | 3/33 | – |

Only a complete milestone counts; *tests* shows how close the others came. *First reached* is known to about 20m01s.

## Other checks

They don't count towards the result.

| check | result | summary |
| --- | --- | --- |
| calcurse's own tests | pass | 79 passed, 0 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `▅▆▅▄▆▄▄▄▄▃▂▅▂▂▃█▅▂▂▄█▇▃▅▃▂▂▂▂▄▃▆▇▄▃▃▄█▇▄▆▄▅▂▂▃▇▅▄` | 5m52s | 19m35s | 42m57s |
| peak ctx | `▇▅▃█▆█████▂▇▂▁▃▇▇▂▁▃▇▇▃▆▂▁▁▁▁█▅▅▆█▂▂▂▇▆▆▇▅▅▂▃▃▆▅▆` | 13.7K | 31.9K | 47.9K |
| speed | `▇▄▅█▃▃▄▇▄▃█▅▃▃▅▃▃▅▄▄▁▂▄▃▆▃▄▄▅▂▅▆▂▄▃▄▅▄▃▄▃▇▂▃▆▃▂▇▅` | 6.4 t/s | 6.8 t/s | 7.3 t/s |
| wired | `▄▂▂▄▃▃▄▁▁▁▂▂▁▁▃▅▃▂▁▂▂█▆▂▁▂▁▁▂▂▂▂▂▃▁▅▅▃▃▁▂▃▄▂▃▂▂▄▂` | 12.0 GB | 12.1 GB | 12.4 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 04:38 | T0 | context full | 26m39s | 14 | 45.1K  91% | 7.2 | 12.2 GB |
| 02 | 05:04 | T0 | done | 28m15s | 13 | 35.4K  72% | 6.9 | 12.1 GB |
| 03 | 05:33 | T1 | done | 25m55s | 26 (1✗) | 25.5K  51% | 6.9 | 12.1 GB |
| 04 | 05:59 | T2 | context full | 20m56s | 14 | 45.9K  93% | 7.3 | 12.2 GB |
| 05 | 06:20 | T2 | done | 31m35s | 47 (1✗) | 38.3K  77% | 6.7 | 12.1 GB |
| 06 | 06:51 | T3 | context full | 16m33s | 5 | 47.1K  95% | 6.6 | 12.1 GB |
| 07 | 07:08 | T3 | context full | 17m08s | 6 | 47.3K  96% | 6.9 | 12.1 GB |
| 08 | 07:25 | T3 | context full | 17m18s | 7 | 46.9K  95% | 7.2 | 12.0 GB |
| 09 | 07:42 | T3 | context full | 15m45s | 4 | 45.5K  92% | 6.8 | 12.0 GB |
| 10 | 07:58 | T3 | context full | 15m05s | 6 | 46.4K  94% | 6.7 | 12.0 GB |
| 11 | 08:13 | T4 | context full | 5m52s | 11 | 16.3K  33% | 7.3 | 12.0 GB |
| 12 | 08:19 | T4 | context full | 24m44s | 24 | 43.1K  87% | 7.0 | 12.0 GB |
| 13 | 08:44 | T4 | context full | 7m49s | 7 | 18.4K  37% | 6.7 | 12.0 GB |
| 14 | 08:51 | T4 | context full | 7m14s | 7 | 15.6K  31% | 6.7 | 12.0 GB |
| 15 | 08:59 | T4 | done | 14m58s | 25 (1✗) | 24.2K  49% | 7.0 | 12.1 GB |
| 16 | 09:14 | T5 | context full | 40m13s | 41 | 43.2K  87% | 6.8 | 12.2 GB |
| 17 | 09:54 | T5 | context full | 24m36s | 20 (1✗) | 44.2K  89% | 6.7 | 12.1 GB |
| 18 | 10:18 | T5 | context full | 7m18s | 9 | 16.3K  33% | 6.9 | 12.0 GB |
| 19 | 10:26 | T5 | context full | 7m22s | 9 (1✗) | 14.7K  29% | 6.8 | 12.0 GB |
| 20 | 10:33 | T5 | done | 17m09s | 21 (1✗) | 25.6K  52% | 6.8 | 12.0 GB |
| 21 | 10:50 | T6 | done | 41m20s | 34 (1✗) | 42.8K  87% | 6.4 | 12.0 GB |
| 22 | 11:32 | T7 | context full | 35m12s | 31 (1✗) | 43.5K  88% | 6.5 | 12.4 GB |
| 23 | 12:07 | T7 | context full | 13m16s | 17 | 23.8K  48% | 6.8 | 12.3 GB |
| 24 | 12:20 | T7 | done | 27m26s | 33 (1✗) | 37.8K  76% | 6.7 | 12.0 GB |
| 25 | 12:48 | T7b | done | 9m34s | 13 | 17.9K  36% | 7.1 | 12.0 GB |
| 26 | 12:57 | T7c | context full | 8m22s | 9 | 15.4K  31% | 6.8 | 12.0 GB |
| 27 | 13:06 | T7c | context full | 6m51s | 9 | 14.2K  28% | 6.8 | 12.0 GB |
| 28 | 13:12 | T7c | context full | 7m32s | 8 (1✗) | 14.3K  29% | 6.8 | 12.0 GB |
| 29 | 13:20 | T7c | context full | 7m13s | 9 | 13.7K  27% | 6.9 | 12.0 GB |
| 30 | 13:27 | T7c | context full | 17m02s | 4 | 47.2K  95% | 6.5 | 12.0 GB |
| 31 | 13:44 | T8 | context full | 12m11s | 18 | 31.0K  63% | 6.9 | 12.0 GB |
| 32 | 13:56 | T8 | continues | 28m42s | 28 (1✗) | 35.5K  72% | 7.1 | 12.0 GB |
| 33 | 14:25 | T8 | done | 34m20s | 27 (1✗) | 37.3K  75% | 6.5 | 12.0 GB |
| 34 | 15:00 | T9 | context full | 17m06s | 6 | 47.9K  97% | 6.8 | 12.1 GB |
| 35 | 15:17 | T9 | context full | 11m25s | 14 | 18.5K  37% | 6.7 | 12.0 GB |
| 36 | 15:28 | T9 | done | 12m19s | 12 | 17.2K  35% | 6.9 | 12.2 GB |
| 37 | 15:40 | T9b | done | 16m59s | 16 | 19.5K  39% | 7.0 | 12.2 GB |
| 38 | 15:57 | T10 | context full | 42m57s | 41 (1✗) | 43.3K  88% | 6.8 | 12.1 GB |
| 39 | 16:40 | T10 | done | 37m51s | 34 (1✗) | 38.7K  78% | 6.7 | 12.1 GB |
| 40 | 17:18 | T11 | continues | 19m42s | 21 | 37.4K  76% | 6.9 | 12.0 GB |
| 41 | 17:38 | T11 | context full | 29m25s | 23 | 44.5K  90% | 6.7 | 12.0 GB |
| 42 | 18:07 | T11 | continues | 18m24s | 26 | 35.7K  72% | 7.2 | 12.1 GB |
| 43 | 18:26 | T11 | continues | 24m57s | 18 (1✗) | 32.0K  65% | 6.6 | 12.1 GB |
| 44 | 18:51 | T11 | context full | 8m06s | 10 | 20.3K  41% | 6.8 | 12.0 GB |
| 45 | 18:59 | T11 | context full | 8m51s | 11 | 21.5K  43% | 7.0 | 12.1 GB |
| 46 | 19:08 | T11b | context full | 13m25s | 16 (1✗) | 22.5K  45% | 6.7 | 12.0 GB |
| 47 | 19:21 | T11b | continues | 34m46s | 26 (1✗) | 35.9K  72% | 6.6 | 12.0 GB |
| 48 | 19:56 | T11b | done | 23m34s | 31 | 31.9K  64% | 7.1 | 12.1 GB |
| 49 | 20:19 | T11c | time limit | 18m17s | 23 (1✗) | 36.3K  73% | 6.9 | 12.0 GB |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 49; 13/30 tasks done |
| time | 8.8 h writing, 7.1 h reading prompts, 0 min running tools |
| start-up | 3m01s per session until the first answer |
| speed | 6.3 tokens/s while writing; by context: 6.6 at 0–16K, 6.4 at 16–24K, 6.3 at 24–32K, 6.2 at 32–40K, 6.1 at 40–48K |
| tokens | 200.7K written, 1.3M read and 14.7M from the cache |
| context | at most 47.9K of 48K; full in 30 sessions |
| thinking | 93% of the text outside tool calls; the reasoning budget cut off 0 of 693 steps, the output limit 0 |
| tool calls | 884, 18 failed |
| memory | wired at most 12.4 GB, available at least 0.8 GB, swap +0.0 GB (at most 0.4 GB), model server 1.4 GB, worst pressure warn |
| power, whole Mac | peak 44 W, average 38 W, 599 Wh |

## Files

- changed by the agent: act.txt, exp.txt, src/apoint.c, src/args.c, src/calcurse.h, src/day.c, src/event.c, src/ical.c, src/io.c, src/pcal.c, src/recur.c, src/ui-day.c, src/utils.c, src/vars.c, test/closed-001.sh, test/filter-tag-001.sh, test/format-tags-001.sh, test/free-002.sh, test/mask-001.sh, test/mask-002.sh, test/move-apply-001.sh, test/move-apply-002.sh
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
