# signup-a11y · bonsai Q2_0 · fast

**35 of 35 hidden tests passed after 3.3 h.** The agent said it was finished.

- run: `2026-12-10-0023-m1pro-16g-signup-a11y-multi-pi-fast`, from suite `16g-breadth`
- model: Ternary Bonsai 2.5 27B · Q2_0, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `signup-a11y` v1.0, from source @ `5c4869a`
- versions: bonsai 0.5.1, pi 1.8.0, Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| node tests | pass | ℹ tests 11 |
| hidden signup checks | pass | signup checks: 35 passed, 0 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `▅▃▃▂▂▂█▄▅▂▄▃` | 6m34s | 16m31s | 41m33s |
| peak ctx | `▂▂▂▁▁▁█▄▅▂▅▄` | 15.2K | 21.1K | 34.1K |
| speed | `█▇▇█▇█▁▄▃▆▃▅` | 8.0 t/s | 8.3 t/s | 8.5 t/s |
| wired | `▅▂▁▂▄▁█▃▄▃▃▃` | 12.1 GB | 12.2 GB | 12.3 GB |
| swap | `▁▁▁▁▁▁█▁▁▁▁▁` | +0.0 GB | +0.0 GB | +0.0 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 00:23 | T0 | done | 23m33s | 11 | 19.0K  38% | 8.4 | 12.2 GB |
| 02 | 00:47 | T1 | done | 13m00s | 10 | 17.8K  36% | 8.4 | 12.2 GB |
| 03 | 01:00 | T2 | done | 11m20s | 10 | 17.9K  36% | 8.4 | 12.1 GB |
| 04 | 01:11 | T3 | done | 7m55s | 8 | 15.5K  31% | 8.5 | 12.2 GB |
| 05 | 01:19 | T4 | done | 8m19s | 9 | 16.3K  33% | 8.4 | 12.2 GB |
| 06 | 01:27 | T5 | done | 6m34s | 8 | 15.2K  30% | 8.5 | 12.1 GB |
| 07 | 01:34 | T6 | done | 41m33s | 17 (3✗) | 34.1K  69% | 8.0 | 12.3 GB |
| 08 | 02:15 | T7 | done | 20m07s | 17 | 23.4K  47% | 8.2 | 12.2 GB |
| 09 | 02:35 | T8 | done | 24m01s | 11 | 25.5K  51% | 8.1 | 12.2 GB |
| 10 | 02:59 | T9 | done | 7m14s | 10 | 18.7K  37% | 8.3 | 12.2 GB |
| 11 | 03:07 | T10 | done | 20m32s | 17 | 26.1K  53% | 8.1 | 12.2 GB |
| 12 | 03:27 | T11 | done | 14m04s | 13 | 23.1K  47% | 8.2 | 12.2 GB |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 12; 12/12 tasks done |
| time | 2.6 h writing, 42 min reading prompts, 0 min running tools |
| start-up | 32s per session until the first answer |
| speed | 8.1 tokens/s while writing; by context: 8.4 at 0–16K, 8.1 at 16–24K, 7.8 at 24–32K, 7.5 at 32–40K |
| tokens | 76.1K written, 146.1K read and 1.8M from the cache |
| context | at most 34.1K of 48K; full in 0 sessions |
| thinking | 91% of the text outside tool calls; the reasoning budget cut off 10 of 113 steps, the output limit 0 |
| tool calls | 141, 3 failed |
| memory | wired at most 12.3 GB, available at least 0.7 GB, swap +0.0 GB (at most 0.5 GB), model server 4.3 GB, worst pressure warn |

## Files

- changed by the agent: app.js, index.html, styles.css, test/validate.test.js, validate.js
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
