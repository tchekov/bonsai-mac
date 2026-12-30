# signup-a11y · qwen-35b UD-IQ2_XXS · fast

**35 of 35 hidden tests passed after 1.6 h.** The agent said it was finished.

- run: `2026-12-17-2144-m1pro-16g-signup-a11y-multi-pi-qwen-35b-fast`, from suite `16g-variety`
- model: Qwen4 35B-A3B · UD-IQ2_XXS, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `signup-a11y` v1.0, from source @ `5c4869a`
- versions: bonsai 0.6.0, pi 1.8.0, llama-server 13368 (7b923e60a), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| node tests | pass | ℹ tests 26 |
| hidden signup checks | pass | signup checks: 35 passed, 0 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `▆▂▃▃▃▃▃█▂▆▃▃` | 3m39s | 7m55s | 20m51s |
| peak ctx | `▄▁▁▁▂▃▃█▂▇▃▃` | 12.5K | 19.2K | 34.6K |
| speed | `▄█▆▃▁▂▆▆▂▆▄█` | 15.8 t/s | 17.4 t/s | 18.9 t/s |
| wired | `▁▁▁▇▃▃▃▂▂▆█▆` | 12.0 GB | 12.2 GB | 12.5 GB |
| swap | `▁▁▁█▁▁▁▁▁▁▁▁` | +0.0 GB | +0.0 GB | +0.1 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 21:44 | T0 | done | 14m13s | 17 | 21.7K  44% | 16.9 | 12.0 GB |
| 02 | 21:58 | T1 | done | 3m47s | 7 | 12.5K  25% | 18.8 | 12.0 GB |
| 03 | 22:02 | T2 | done | 4m34s | 7 | 13.9K  28% | 18.1 | 12.0 GB |
| 04 | 22:07 | T3 | done | 5m31s | 11 | 14.0K  28% | 16.8 | 12.4 GB |
| 05 | 22:12 | T4 | done | 4m48s | 10 | 15.5K  31% | 15.8 | 12.1 GB |
| 06 | 22:17 | T5 | done | 6m23s | 10 | 18.3K  37% | 16.4 | 12.2 GB |
| 07 | 22:23 | T6 | done | 6m11s | 11 | 18.0K  36% | 17.9 | 12.2 GB |
| 08 | 22:30 | T7 | done | 20m51s | 16 | 34.6K  70% | 18.1 | 12.1 GB |
| 09 | 22:50 | T8 | done | 3m39s | 7 | 14.8K  30% | 16.3 | 12.1 GB |
| 10 | 22:54 | T9 | done | 13m46s | 28 (2✗) | 30.8K  62% | 17.9 | 12.3 GB |
| 11 | 23:08 | T10 | done | 5m34s | 8 | 18.1K  36% | 17.0 | 12.5 GB |
| 12 | 23:13 | T11 | done | 5m43s | 12 | 18.2K  37% | 18.9 | 12.3 GB |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 12; 12/12 tasks done |
| time | 59 min writing, 35 min reading prompts, 0 min running tools |
| start-up | 52s per session until the first answer |
| speed | 17.7 tokens/s while writing; by context: 17.6 at 0–16K, 17.7 at 16–24K, 18.4 at 24–32K, 16.8 at 32–40K |
| tokens | 63.3K written, 170.9K read and 1.8M from the cache |
| context | at most 34.6K of 48K; full in 0 sessions |
| thinking | 92% of the text outside tool calls; the reasoning budget cut off 10 of 123 steps, the output limit 0 |
| tool calls | 144, 2 failed |
| memory | wired at most 12.5 GB, available at least 0.7 GB, swap +0.1 GB (at most 0.3 GB), model server 1.9 GB, worst pressure warn |
| power, whole Mac | peak 35 W, average 28 W, 44 Wh |

## Files

- changed by the agent: app.js, index.html, styles.css, test/colors.test.js, test/validate.test.js, validate.js
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
