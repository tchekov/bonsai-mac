# signup-a11y · glimmer UD-IQ2_XXS · fast

**0 of 35 hidden tests passed after 50 min.** It was interrupted.

- run: `2026-12-22-0917-m1pro-16g-signup-a11y-multi-pi-glimmer-fast`, from suite `16g-variety`
- model: Muse Glimmer 1.5 30B · UD-IQ2_XXS, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `signup-a11y` v1.0, from source @ `5c4869a`
- versions: bonsai 0.7.1, pi 1.8.0, llama-server 13368 (7b923e60a), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| node tests | pass | ℹ tests 9 |
| hidden signup checks | **fail** (exit 1) | signup checks: 0 passed, 35 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `█▃▃` | 7m27s | 16m47s | 33m55s |
| peak ctx | `█▁▁` | 13.9K | 16.9K | 22.4K |
| speed | `▁█▁` | 6.7 t/s | 6.9 t/s | 7.2 t/s |
| wired | `▄▁█` | 12.5 GB | 12.7 GB | 12.8 GB |
| swap | `█▁▃` | +0.0 GB | +0.9 GB | +2.2 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired | swap |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 09:17 | T0 | done | 33m55s | 15 | 22.4K  45% | 6.7 | 12.6 GB | +2.2 |
| 02 | 09:51 | T1 | done | 9m00s | 10 | 14.3K  29% | 7.2 | 12.5 GB |  |
| 03 | 10:00 | T2 | interrupted | 7m27s | 7 | 13.9K  28% | 6.7 | 12.8 GB | +0.5 |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 3; 2/13 tasks done |
| time | 39 min writing, 11 min reading prompts, 0 min running tools |
| start-up | 1m49s per session until the first answer |
| speed | 6.5 tokens/s while writing; by context: 6.6 at 0–16K, 6.5 at 16–24K |
| tokens | 15.3K written, 35.3K read and 247.4K from the cache |
| context | at most 22.4K of 48K; full in 0 sessions |
| thinking | 94% of the text outside tool calls; the reasoning budget cut off 0 of 22 steps, the output limit 0 |
| tool calls | 32, 0 failed |
| memory | wired at most 12.8 GB, available at least 0.6 GB, swap +2.2 GB (at most 3.7 GB), model server 1.4 GB, worst pressure warn |
| power, whole Mac | peak 40 W, average 39 W, 32 Wh |

## Files

- changed by the agent: test/validate.test.js, validate.js
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
