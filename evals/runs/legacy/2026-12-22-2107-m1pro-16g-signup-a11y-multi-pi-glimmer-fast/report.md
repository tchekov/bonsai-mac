# signup-a11y · glimmer UD-IQ2_XXS · fast

**35 of 35 hidden tests passed after 2.5 h.** The agent said it was finished.

- run: `2026-12-22-2107-m1pro-16g-signup-a11y-multi-pi-glimmer-fast`, from suite `16g-variety`
- model: Muse Glimmer 1.5 30B · UD-IQ2_XXS, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `signup-a11y` v1.0, from source @ `5c4869a`
- versions: bonsai 0.7.1, pi 1.11.0, llama-server 13368 (7b923e60a), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| node tests | pass | ℹ tests 37 |
| hidden signup checks | pass | signup checks: 35 passed, 0 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `█▃▄▄▃▃▅▄▄▄▄▃` | 7m45s | 12m35s | 29m16s |
| peak ctx | `▇▁▂▃▄▄█▆▅▅▆▄` | 12.8K | 17.1K | 20.9K |
| speed | `▁█▆▂██▇▁▆▆▂▃` | 6.6 t/s | 7.0 t/s | 7.3 t/s |
| wired | `▇▄▁▂▁▁▁██▄▅▅` | 11.9 GB | 12.2 GB | 12.5 GB |
| swap | `█▁▁▁▁▁▁▅▂▁▁▁` | +0.0 GB | +0.1 GB | +0.7 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired | swap |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 21:07 | T0 | done | 29m16s | 15 | 19.7K  40% | 6.6 | 12.4 GB | +0.7 |
| 02 | 21:37 | T1 | done | 7m45s | 11 | 12.8K  26% | 7.2 | 12.2 GB |  |
| 03 | 21:44 | T2 | done | 10m29s | 10 | 14.5K  29% | 7.1 | 12.0 GB |  |
| 04 | 21:55 | T3 | done | 11m20s | 10 | 15.4K  31% | 6.7 | 12.0 GB |  |
| 05 | 22:06 | T4 | done | 9m33s | 10 | 16.2K  32% | 7.2 | 12.0 GB |  |
| 06 | 22:16 | T5 | done | 8m35s | 10 | 16.1K  32% | 7.3 | 12.0 GB |  |
| 07 | 22:24 | T6 | done | 18m08s | 9 | 20.9K  42% | 7.1 | 11.9 GB |  |
| 08 | 22:43 | T7 | done | 13m50s | 10 | 18.9K  38% | 6.6 | 12.5 GB | +0.4 |
| 09 | 22:56 | T8 | done | 12m32s | 9 | 17.6K  35% | 7.1 | 12.5 GB |  |
| 10 | 23:09 | T9 | done | 10m40s | 10 | 17.6K  35% | 7.1 | 12.2 GB |  |
| 11 | 23:20 | T10 | done | 11m06s | 11 | 18.9K  38% | 6.7 | 12.2 GB |  |
| 12 | 23:31 | T11 | done | 7m52s | 7 | 16.5K  33% | 6.8 | 12.2 GB |  |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 12; 12/12 tasks done |
| time | 1.7 h writing, 50 min reading prompts, 0 min running tools |
| start-up | 1m46s per session until the first answer |
| speed | 6.5 tokens/s while writing; by context: 6.5 at 0–16K, 6.4 at 16–24K |
| tokens | 39.2K written, 166.3K read and 1.1M from the cache |
| context | at most 20.9K of 48K; full in 0 sessions |
| thinking | 90% of the text outside tool calls; the reasoning budget cut off 0 of 92 steps, the output limit 0 |
| tool calls | 122, 0 failed |
| memory | wired at most 12.5 GB, available at least 0.6 GB, swap +0.7 GB (at most 1.1 GB), model server 1.4 GB, worst pressure warn |
| power, whole Mac | peak 45 W, average 39 W, 98 Wh |

## Files

- changed by the agent: app.js, index.html, styles.css, test/validate.test.js, validate.js
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
