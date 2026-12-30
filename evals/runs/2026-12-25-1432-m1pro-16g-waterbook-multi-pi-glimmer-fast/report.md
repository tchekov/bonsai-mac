# waterbook · glimmer UD-IQ2_XXS · fast

**7 of 8 milestones in 5.7 h.** The agent said it was finished.

- missing: duties (5 of 10 tests)
- after the first 3 hours: 6 of 8

- run: `2026-12-25-1432-m1pro-16g-waterbook-multi-pi-glimmer-fast`, from suite `16g-jobs`
- model: Muse Glimmer 1.5 30B · UD-IQ2_XXS, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `waterbook` v2.0, from source @ `ebbfff9`
- versions: bonsai 0.8.0, pi 1.11.0, llama-server 13368 (7b923e60a), Apple M1 Pro · 16 GB, macOS 26.7.3

## Milestones

| milestone | reached | tests | first reached |
| --- | --- | --- | --- |
| plots | yes | 15/15 | 48m00s |
| leases | yes | 9/9 | 1h00m |
| duties | no | 5/10 | – |
| usage | yes | 11/11 | 1h39m |
| monthly | yes | 11/11 | 2h00m |
| losses | yes | 11/11 | 2h27m |
| shares | yes | 12/12 | 2h48m |
| credit | yes | 12/12 | 3h36m |

Only a complete milestone counts; *tests* shows how close the others came. *First reached* is known to about 10m00s.

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `▅▄▂▅▃▅▄▅█▄▇█▃` | 8m18s | 26m15s | 47m38s |
| peak ctx | `▇▄▁▆▃▅▅▄█▃▆▇▃` | 12.3K | 23.4K | 32.9K |
| speed | `▂▂█▃▅▅▃▃▁▂▄▂▂` | 6.8 t/s | 7.0 t/s | 7.5 t/s |
| wired | `▄▃▁▁██▁▂▅▂▅▂▄` | 11.9 GB | 12.0 GB | 12.2 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 14:32 | T0 | done | 29m53s | 9 (1✗) | 28.5K  57% | 6.9 | 12.0 GB |
| 02 | 15:02 | T1 | done | 19m38s | 15 | 21.5K  43% | 6.8 | 12.0 GB |
| 03 | 15:22 | T2 | done | 8m18s | 7 | 12.3K  25% | 7.5 | 11.9 GB |
| 04 | 15:30 | T3 | done | 24m48s | 11 (1✗) | 28.0K  57% | 6.9 | 11.9 GB |
| 05 | 15:55 | T4 | done | 16m58s | 11 | 19.4K  39% | 7.1 | 12.2 GB |
| 06 | 16:12 | T5 | done | 25m10s | 17 | 22.6K  46% | 7.2 | 12.2 GB |
| 07 | 16:37 | T6 | done | 23m44s | 16 | 24.9K  50% | 7.0 | 11.9 GB |
| 08 | 17:01 | T7 | done | 25m39s | 12 (1✗) | 22.2K  45% | 7.0 | 11.9 GB |
| 09 | 17:27 | T8 | done | 46m29s | 20 (1✗) | 32.9K  66% | 6.8 | 12.1 GB |
| 10 | 18:13 | T9 | done | 19m39s | 16 | 18.2K  36% | 6.9 | 11.9 GB |
| 11 | 18:33 | T10 | done | 41m24s | 15 (1✗) | 25.9K  52% | 7.0 | 12.1 GB |
| 12 | 19:14 | T11 | done | 47m38s | 15 (1✗) | 28.8K  58% | 6.9 | 11.9 GB |
| 13 | 20:02 | T12 | done | 11m59s | 8 (1✗) | 18.6K  37% | 6.8 | 12.0 GB |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 13; 13/13 tasks done |
| time | 4.6 h writing, 1.1 h reading prompts, 0 min running tools |
| start-up | 2m29s per session until the first answer |
| speed | 6.4 tokens/s while writing; by context: 6.6 at 0–16K, 6.4 at 16–24K, 6.3 at 24–32K, 6.3 at 32–40K |
| tokens | 105.7K written, 215.3K read and 2.3M from the cache |
| context | at most 32.9K of 48K; full in 0 sessions |
| thinking | 96% of the text outside tool calls; the reasoning budget cut off 0 of 145 steps, the output limit 0 |
| tool calls | 172, 7 failed |
| memory | wired at most 12.2 GB, available at least 0.9 GB, swap +0.0 GB (at most 0.2 GB), model server 1.4 GB, worst pressure warn |
| power, whole Mac | peak 44 W, average 38 W, 217 Wh |

## Files

- changed by the agent: port/waterbook.mjs, tests/check.mjs, tests/edge.mjs
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
