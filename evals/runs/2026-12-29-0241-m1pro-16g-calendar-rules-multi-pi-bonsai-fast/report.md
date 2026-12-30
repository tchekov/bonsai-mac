# calendar-rules · bonsai PTQ1_0 · fast

**0 of 8 milestones in 1.9 h.** It was stopped: only blocked tasks are left: T0 (is not done after 3 sessions).

- missing: tags (1 of 28 tests), mask (1 of 25 tests), free (0 of 28 tests), closed (11 of 25 tests), moves (1 of 30 tests), conflicts (0 of 23 tests), undo (1 of 28 tests), ical (3 of 31 tests)

- run: `2026-12-29-0241-m1pro-16g-calendar-rules-multi-pi-bonsai-fast`, from suite `16g-jobs`
- model: Ternary Bonsai 2.5 27B · PTQ1_0, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `calendar-rules` v2.0, from source @ `1727647`
- versions: bonsai 0.8.0, pi 1.11.0, llama-server prismml 12368 (cefef7c9d), Apple M1 Pro · 16 GB, macOS 26.7.3

## Milestones

| milestone | reached | tests |
| --- | --- | --- |
| tags | no | 1/28 |
| mask | no | 1/25 |
| free | no | 0/28 |
| closed | no | 11/25 |
| moves | no | 1/30 |
| conflicts | no | 0/23 |
| undo | no | 1/28 |
| ical | no | 3/31 |

Only a complete milestone counts; *tests* shows how close the others came.

## Other checks

They don't count towards the result.

| check | result | summary |
| --- | --- | --- |
| calcurse's own tests | pass | 79 passed, 0 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `█▆▆` | 34m23s | 38m35s | 45m35s |
| peak ctx | `▁█▂` | 42.8K | 43.6K | 44.8K |
| speed | `█▁▆` | 11.5 t/s | 11.7 t/s | 11.9 t/s |
| wired | `█▁▅` | 10.5 GB | 10.6 GB | 10.6 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 02:41 | T0 | continues | 45m35s | 24 (2✗) | 42.8K  87% | 11.9 | 10.6 GB |
| 02 | 03:27 | T0 | context full | 34m23s | 24 | 44.8K  91% | 11.5 | 10.5 GB |
| 03 | 04:01 | T0 | context full | 35m46s | 21 (1✗) | 43.2K  87% | 11.8 | 10.6 GB |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 3; 0/1 tasks done |
| time | 46 min writing, 1.2 h reading prompts, 0 min running tools |
| start-up | 2m07s per session until the first answer |
| speed | 11.1 tokens/s while writing; by context: 13.5 at 0–16K, 12.4 at 16–24K, 11.6 at 24–32K, 10.7 at 32–40K, 10.5 at 40–48K |
| tokens | 30.7K written, 190.2K read and 1.3M from the cache |
| context | at most 44.8K of 48K; full in 2 sessions |
| thinking | 98% of the text outside tool calls; the reasoning budget cut off 2 of 54 steps, the output limit 0 |
| tool calls | 69, 3 failed |
| memory | wired at most 10.6 GB, available at least 1.4 GB, swap +0.0 GB (at most 0.4 GB), model server 4.3 GB, worst pressure normal |
| power, whole Mac | peak 43 W, average 38 W, 72 Wh |

## Files

- changed by the agent: none
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
