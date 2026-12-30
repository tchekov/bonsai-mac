# signup-a11y · bonsai PTQ1_0 · fast

**35 of 35 hidden tests passed after 2.6 h.** The agent said it was finished.

- run: `2026-12-17-0941-m1pro-16g-signup-a11y-multi-pi-bonsai-fast`, from suite `16g-variety`
- model: Ternary Bonsai 2.5 27B · PTQ1_0, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `signup-a11y` v1.0, from source @ `5c4869a`
- versions: bonsai 0.6.0, pi 1.8.0, llama-server prismml 12368 (cefef7c9d), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| node tests | pass | ℹ tests 13 |
| hidden signup checks | pass | signup checks: 35 passed, 0 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `▅▃▂▃▂▃▃▃█` | 5m18s | 17m38s | 50m59s |
| peak ctx | `▅▃▁▃▁▄▄▄█` | 14.0K | 22.2K | 36.5K |
| speed | `▅▆█▆▇▅▅▅▁` | 11.7 t/s | 12.8 t/s | 13.4 t/s |
| wired | `▂▂▂▂▁▂█▃▇` | 10.8 GB | 11.0 GB | 11.6 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 09:41 | T0 | done | 27m58s | 15 (1✗) | 27.9K  56% | 12.8 | 10.9 GB |
| 02 | 10:09 | T1 | done | 11m48s | 15 (1✗) | 18.9K  38% | 13.0 | 10.9 GB |
| 03 | 10:20 | T2 | done | 5m18s | 9 | 14.0K  28% | 13.4 | 10.9 GB |
| 04 | 10:26 | T3 | done | 12m23s | 10 (2✗) | 19.1K  38% | 12.9 | 10.9 GB |
| 05 | 10:38 | T4 | done | 6m54s | 10 | 15.5K  31% | 13.2 | 10.8 GB |
| 06 | 10:45 | T5 | done | 14m38s | 13 (1✗) | 22.3K  45% | 12.7 | 10.9 GB |
| 07 | 11:00 | T6 | done | 15m11s | 13 (2✗) | 23.5K  47% | 12.6 | 11.6 GB |
| 08 | 11:15 | T7 | done | 13m33s | 17 | 22.3K  45% | 12.6 | 11.0 GB |
| 09 | 11:28 | T8 | done | 50m59s | 39 (6✗) | 36.5K  74% | 11.7 | 11.4 GB |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 9; 9/9 tasks done |
| time | 1.9 h writing, 45 min reading prompts, 0 min running tools |
| start-up | 24s per session until the first answer |
| speed | 12.4 tokens/s while writing; by context: 13.2 at 0–16K, 12.6 at 16–24K, 11.7 at 24–32K, 11.0 at 32–40K |
| tokens | 84.3K written, 129.2K read and 1.9M from the cache |
| context | at most 36.5K of 48K; full in 0 sessions |
| thinking | 92% of the text outside tool calls; the reasoning budget cut off 12 of 111 steps, the output limit 0 |
| tool calls | 141, 13 failed |
| memory | wired at most 11.6 GB, available at least 1.0 GB, swap +0.0 GB (at most 0.2 GB), model server 4.3 GB, worst pressure warn |

## Files

- changed by the agent: app.js, index.html, styles.css, test/app.test.js, test/validate.test.js, validate.js
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
