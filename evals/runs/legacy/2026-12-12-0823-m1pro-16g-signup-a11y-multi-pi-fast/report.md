# signup-a11y · bonsai Q2_0 · fast

**33 of 35 hidden tests passed after 3.5 h.** The agent said it was finished.

- run: `2026-12-12-0823-m1pro-16g-signup-a11y-multi-pi-fast`, from suite `16g-all`
- model: Ternary Bonsai 2.5 27B · Q2_0, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `signup-a11y` v1.0, from source @ `5c4869a`
- versions: bonsai 0.5.1, pi 1.8.0, Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| node tests | pass | ℹ tests 37 |
| hidden signup checks | **fail** (exit 1) | signup checks: 33 passed, 2 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `▄▂▂▂▂▃▂█▂▂▂▃▂▆` | 5m14s | 15m12s | 51m24s |
| peak ctx | `▂▁▁▁▁▃▂█▁▂▂▃▃█` | 14.2K | 19.7K | 35.5K |
| speed | `████▇▆▇▁█▆▆▅▅▁` | 7.8 t/s | 8.3 t/s | 8.5 t/s |
| wired | `▁▁▃▄▄▄▂▂▂▂▁▄▃█` | 12.5 GB | 12.7 GB | 13.2 GB |
| swap | `▁▁▁▁▁▄▁▃▁▁▁▁▁█` | +0.0 GB | +0.0 GB | +0.4 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired | swap |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 08:23 | T0 | done | 22m21s | 12 | 18.2K  36% | 8.5 | 12.5 GB |  |
| 02 | 08:45 | T1 | done | 6m58s | 9 | 14.2K  28% | 8.5 | 12.6 GB |  |
| 03 | 08:52 | T2 | done | 7m57s | 9 | 15.2K  30% | 8.5 | 12.8 GB |  |
| 04 | 09:00 | T3 | done | 8m11s | 7 | 14.9K  30% | 8.5 | 12.8 GB |  |
| 05 | 09:08 | T4 | done | 6m53s | 10 | 14.4K  29% | 8.5 | 12.8 GB |  |
| 06 | 09:15 | T5 | done | 16m24s | 15 (1✗) | 20.4K  41% | 8.3 | 12.8 GB | +0.1 |
| 07 | 09:32 | T6 | done | 10m22s | 8 | 15.9K  32% | 8.4 | 12.6 GB |  |
| 08 | 09:42 | T7 | done | 51m24s | 23 (3✗) | 35.5K  72% | 7.8 | 12.6 GB | +0.1 |
| 09 | 10:34 | T8 | done | 5m14s | 8 | 15.1K  30% | 8.5 | 12.6 GB |  |
| 10 | 10:39 | T9 | done | 8m23s | 10 | 17.5K  35% | 8.4 | 12.6 GB |  |
| 11 | 10:47 | T10 | done | 8m25s | 10 | 18.2K  36% | 8.4 | 12.6 GB |  |
| 12 | 10:56 | T11 | done | 14m07s | 8 | 21.3K  43% | 8.3 | 12.8 GB |  |
| 13 | 11:10 | T12 | done | 9m12s | 9 | 20.9K  42% | 8.3 | 12.7 GB |  |
| 14 | 11:19 | T13 | done | 36m59s | 30 (5✗) | 34.9K  70% | 7.8 | 13.2 GB | +0.4 |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 14; 14/14 tasks done |
| time | 2.5 h writing, 1.1 h reading prompts, 0 min running tools |
| start-up | 28s per session until the first answer |
| speed | 8.1 tokens/s while writing; by context: 8.4 at 0–16K, 8.1 at 16–24K, 7.8 at 24–32K, 7.4 at 32–40K |
| tokens | 72.9K written, 215.6K read and 2.1M from the cache |
| context | at most 35.5K of 48K; full in 0 sessions |
| thinking | 89% of the text outside tool calls; the reasoning budget cut off 8 of 133 steps, the output limit 0 |
| tool calls | 168, 9 failed |
| memory | wired at most 13.2 GB, available at least 0.5 GB, swap +0.4 GB (at most 1.3 GB), model server 4.3 GB, worst pressure warn |

## Files

- changed by the agent: app.js, index.html, styles.css, test/validate.test.js, validate.js
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
