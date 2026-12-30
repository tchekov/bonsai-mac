# calendar-rules · qwen-35b UD-IQ2_XXS · fast

**2 of 8 milestones in 16.0 h.** It reached its time limit of 16.0 h.

- missing: free (0 of 30 tests), closed (16 of 27 tests), moves (30 of 32 tests), conflicts (0 of 27 tests), undo (1 of 28 tests), ical (3 of 33 tests)
- after the first 3 hours: 0 of 8

- run: `2026-12-28-1035-m1pro-16g-calendar-rules-multi-pi-qwen-35b-fast`, from suite `16g-jobs`
- model: Qwen4 35B-A3B · UD-IQ2_XXS, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `calendar-rules` v2.0, from source @ `1727647`
- versions: bonsai 0.8.0, pi 1.11.0, llama-server 13368 (7b923e60a), Apple M1 Pro · 16 GB, macOS 26.7.3

## Milestones

| milestone | reached | tests | first reached |
| --- | --- | --- | --- |
| tags | yes | 28/28 | 4h30m |
| mask | yes | 28/28 | 7h18m |
| free | no | 0/30 | – |
| closed | no | 16/27 | – |
| moves | no | 30/32 | – |
| conflicts | no | 0/27 | – |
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
| time | `▄▃▄▄▅▅▄▅▄▅▅▅▄▄▅▄█▆█▅▄▃▅▃▂▇▄▄▅▃▅▆▅▅▃▃▄` | 7m51s | 25m56s | 53m02s |
| peak ctx | `▆▆▇███▅███▇██▅█▅▇▅█▆▅▅█▅▁▆█▅█▄█▅██▃▅▇` | 19.7K | 38.9K | 44.9K |
| speed | `█▇▅▆▆▅▅▇▅█▆▆▅▆▄▆····▄▇▂▅▃▁▆▆▆▇▆▅▄▄▄▆▅` | 19.0 t/s | 20.4 t/s | 21.4 t/s |
| wired | `▁▂▁▁▂▁▁▁▁▁▁▁▁▁▁▄▇█▆▆▅▂▁▂▂▆▃▂▂▁▂▂▂▂▁▁▁` | 11.5 GB | 11.7 GB | 12.8 GB |
| swap | `▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▂█▃▃▃▁▁▁▁▁▆▁▁▁▁▁▁▁▁▁▁▁` | +0.0 GB | +0.3 GB | +4.2 GB |

The speeds leave out the time in which the Mac was swapping because other programs needed memory, and steps in which it slept. A session without a speed had no other time.

| # | started | task | result | time | tools | peak ctx | t/s | wired | swap |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | Mon 10:35 | T0 | done | 20m55s | 28 (3✗) | 37.0K  75% | 21.3 | 11.6 GB |  |
| 02 | Mon 10:56 | T1 | context full | 15m10s | 26 | 37.0K  75% | 20.9 | 11.6 GB |  |
| 03 | Mon 11:11 | T1 | continues | 22m06s | 40 (1✗) | 41.5K  84% | 20.5 | 11.6 GB |  |
| 04 | Mon 11:33 | T1 | context full | 25m18s | 47 (4✗) | 44.9K  91% | 20.6 | 11.6 GB |  |
| 05 | Mon 11:59 | T1 | context full | 28m01s | 53 (8✗) | 44.3K  90% | 20.6 | 11.6 GB |  |
| 06 | Mon 12:27 | T1 | context full | 27m10s | 46 (6✗) | 43.9K  89% | 20.3 | 11.6 GB |  |
| 07 | Mon 12:54 | T1 | continues | 20m04s | 44 (5✗) | 34.6K  70% | 20.5 | 11.6 GB |  |
| 08 | Mon 13:14 | T2 | context full | 29m22s | 48 (7✗) | 43.5K  88% | 21.0 | 11.6 GB |  |
| 09 | Mon 13:43 | T2 | context full | 22m49s | 44 | 44.7K  90% | 20.3 | 11.6 GB |  |
| 10 | Mon 14:06 | T2 | context full | 29m31s | 54 (9✗) | 44.8K  91% | 21.4 | 11.5 GB |  |
| 11 | Mon 14:36 | T2 | done | 29m29s | 49 | 40.2K  81% | 20.6 | 11.5 GB |  |
| 12 | Mon 15:05 | T3 | context full | 26m43s | 45 | 43.5K  88% | 20.6 | 11.6 GB |  |
| 13 | Mon 15:32 | T3 | context full | 20m07s | 19 | 43.1K  87% | 20.2 | 11.6 GB |  |
| 14 | Mon 15:52 | T3 | done | 20m27s | 27 | 35.2K  71% | 20.8 | 11.5 GB |  |
| 15 | Mon 16:13 | T4 | context full | 28m01s | 54 (3✗) | 44.7K  90% | 20.0 | 11.6 GB |  |
| 16 | Mon 16:41 | T4 | done | 24m31s | 29 (1✗) | 35.2K  71% | 20.7 | 12.1 GB | +0.8 |
| 17 | Mon 17:05 | T5 | done | 53m02s | 52 (3✗) | 41.5K  84% |  | 12.5 GB | +4.2 |
| 18 | Mon 17:58 | T6 | continues | 37m34s | 24 (1✗) | 34.9K  71% |  | 12.8 GB | +1.3 |
| 19 | Mon 18:36 | T6 | context full | 51m13s | 42 (1✗) | 43.8K  89% |  | 12.5 GB | +1.2 |
| 20 | Mon 19:27 | T6 | context full | 31m32s | 24 | 38.6K  78% |  | 12.4 GB | +1.2 |
| 21 | Mon 19:58 | T6 | done | 21m41s | 20 | 32.9K  66% | 20.0 | 12.3 GB | +0.2 |
| 22 | Mon 20:20 | T6b | context full | 13m31s | 24 | 33.7K  68% | 20.9 | 11.7 GB |  |
| 23 | Mon 20:34 | T6b | context full | 27m35s | 44 | 44.6K  90% | 19.2 | 11.6 GB |  |
| 24 | Mon 21:01 | T6b | done | 17m03s | 20 (1✗) | 34.1K  69% | 20.4 | 11.6 GB |  |
| 25 | Mon 21:18 | T6ba | done | 7m51s | 15 (2✗) | 19.7K  40% | 19.8 | 11.6 GB |  |
| 26 | Mon 21:26 | T6c | done | 43m10s | 46 | 38.0K  77% | 19.0 | 12.4 GB | +3.1 |
| 27 | Mon 22:09 | T7 | context full | 23m41s | 39 | 44.2K  89% | 20.7 | 11.9 GB |  |
| 28 | Mon 22:33 | T7 | done | 20m11s | 36 (1✗) | 34.8K  70% | 20.8 | 11.6 GB |  |
| 29 | Mon 22:53 | T8 | context full | 27m25s | 56 (5✗) | 43.7K  88% | 20.6 | 11.6 GB |  |
| 30 | Mon 23:21 | T8 | done | 12m51s | 24 | 29.3K  59% | 20.9 | 11.6 GB |  |
| 31 | Mon 23:34 | T9 | context full | 26m53s | 51 (1✗) | 43.9K  89% | 20.6 | 11.6 GB |  |
| 32 | Tue 00:01 | T9 | hung | 34m23s | 38 (1✗) | 34.5K  70% | 20.4 | 11.6 GB |  |
| 33 | Tue 00:35 | T9 | context full | 32m13s | 84 (2✗) | 43.6K  88% | 19.9 | 11.7 GB |  |
| 34 | Tue 01:07 | T9 | context full | 32m05s | 40 | 43.6K  88% | 20.1 | 11.6 GB |  |
| 35 | Tue 01:39 | T9 | done | 12m36s | 23 | 26.9K  54% | 20.0 | 11.6 GB |  |
| 36 | Tue 01:52 | T9b | done | 17m54s | 22 | 34.5K  70% | 20.6 | 11.5 GB |  |
| 37 | Tue 02:10 | T10 | time limit | 25m23s | 31 (1✗) | 41.0K  83% | 20.2 | 11.6 GB |  |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 37; 13/23 tasks done |
| time | 10.6 h writing, 5.0 h reading prompts, 0 min running tools |
| start-up | 1m28s per session until the first answer |
| speed | 20.8 tokens/s while writing; by context: 21.2 at 0–16K, 21.1 at 16–24K, 21.1 at 24–32K, 20.3 at 32–40K, 20.3 at 40–48K; without 3.7 h in which the Mac was swapping, which cost about 1.8 h |
| tokens | 700.2K written, 1.9M read and 30.2M from the cache |
| context | at most 44.9K of 48K; full in 19 sessions |
| thinking | 96% of the text outside tool calls; the reasoning budget cut off 51 of 1219 steps, the output limit 0 |
| tool calls | 1408, 66 failed |
| memory | wired at most 12.8 GB, available at least 0.6 GB, swap +4.2 GB (at most 5.5 GB), model server 2.0 GB, worst pressure warn |
| power, whole Mac | peak 44 W, average 29 W, 459 Wh |

## Files

- changed by the agent: src/apoint.c, src/args.c, src/calcurse.h, src/day.c, src/event.c, src/ical.c, src/io.c, src/pcal.c, src/recur.c, src/tags.c, src/todo.c, src/ui-day.c, src/utils.c, src/vars.c, test/closed-000.sh, test/closed-001.sh, test/data/closed-001/apts, test/data/closed-001/conf, test/data/closed-001/todo, test/mask-001.sh, test/mask-002.sh, test/mask-003.sh, test/moved-000.sh, test/moved-001.sh, test/moved-002.sh, test/tags-001.sh, test/tags-002.sh, test/tmp-cd/apts, test/tmp-cd/conf, test/tmp-cd/todo, test/tmp-dbg/apts, test/tmp-dbg/conf, test/tmp-dbg/l1, test/tmp-dbg/out, test/tmp-dbg/todo, test/tmp-moved/apts, test/tmp-moved/conf, test/tmp-moved/gout, test/tmp-moved/todo, test/tmp-sd/apts, test/tmp-sd/conf, test/tmp-sd/todo
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
