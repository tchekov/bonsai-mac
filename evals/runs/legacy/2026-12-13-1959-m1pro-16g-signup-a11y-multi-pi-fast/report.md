# signup-a11y · bonsai Q2_0 · fast

**35 of 35 hidden tests passed after 3.5 h.** The agent said it was finished.

- run: `2026-12-13-1959-m1pro-16g-signup-a11y-multi-pi-fast`
- model: Ternary Bonsai 2.5 27B · Q2_0, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `signup-a11y` v1.0, from source @ `5c4869a`
- versions: bonsai 0.6.0, pi 1.8.0, Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| node tests | pass | ℹ tests 34 |
| hidden signup checks | pass | signup checks: 35 passed, 0 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `▆▃▅▄█▃█▄▆▃` | 10m01s | 20m48s | 36m10s |
| peak ctx | `▃▂▄▃▇▁█▆▆▂` | 15.4K | 23.0K | 32.4K |
| speed | `▇▇▅▆▂█▁▃▃▇` | 7.9 t/s | 8.2 t/s | 8.5 t/s |
| wired | `▄▁▂▄▅▅▆▅█▇` | 12.3 GB | 12.6 GB | 12.9 GB |
| swap | `▁▁▁▅▂▅▁▁█▁` | +0.0 GB | +0.0 GB | +0.2 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired | swap |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 19:59 | T0 | done | 25m35s | 15 | 19.8K  40% | 8.4 | 12.6 GB |  |
| 02 | 20:24 | T1 | done | 11m59s | 14 | 17.1K  34% | 8.4 | 12.3 GB |  |
| 03 | 20:36 | T2 | done | 20m06s | 20 (2✗) | 22.9K  46% | 8.2 | 12.4 GB |  |
| 04 | 20:56 | T3 | done | 16m25s | 14 | 19.9K  40% | 8.3 | 12.6 GB | +0.1 |
| 05 | 21:13 | T4 | done | 34m24s | 25 (1✗) | 30.0K  61% | 8.0 | 12.6 GB |  |
| 06 | 21:47 | T5 | done | 10m32s | 11 | 15.4K  31% | 8.5 | 12.7 GB | +0.1 |
| 07 | 21:58 | T6 | done | 36m10s | 25 | 32.4K  66% | 7.9 | 12.8 GB |  |
| 08 | 22:34 | T7 | done | 16m23s | 17 | 27.5K  55% | 8.1 | 12.7 GB |  |
| 09 | 22:50 | T8 | done | 26m23s | 26 | 26.7K  54% | 8.1 | 12.9 GB | +0.2 |
| 10 | 23:17 | T9 | done | 10m01s | 13 | 18.2K  37% | 8.4 | 12.8 GB |  |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 10; 10/10 tasks done |
| time | 2.8 h writing, 40 min reading prompts, 0 min running tools |
| start-up | 27s per session until the first answer |
| speed | 8.2 tokens/s while writing; by context: 8.4 at 0–16K, 8.2 at 16–24K, 7.8 at 24–32K, 7.5 at 32–40K |
| tokens | 81.9K written, 136.3K read and 2.5M from the cache |
| context | at most 32.4K of 48K; full in 0 sessions |
| thinking | 92% of the text outside tool calls; the reasoning budget cut off 11 of 144 steps, the output limit 0 |
| tool calls | 180, 3 failed |
| memory | wired at most 12.9 GB, available at least 0.6 GB, swap +0.2 GB (at most 0.8 GB), model server 4.3 GB, worst pressure warn |

## Files

- changed by the agent: app.js, index.html, styles.css, test/accessibility.test.js, test/app.test.js, test/styles.test.js, test/validate.test.js, validate.js
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
