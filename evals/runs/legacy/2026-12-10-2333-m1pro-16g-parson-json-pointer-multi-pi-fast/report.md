# parson-json-pointer · bonsai Q2_0 · fast

**44 of 44 hidden tests passed after 3.6 h.** The agent said it was finished.

- run: `2026-12-10-2333-m1pro-16g-parson-json-pointer-multi-pi-fast`, from suite `16g-all`
- model: Ternary Bonsai 2.5 27B · Q2_0, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `parson-json-pointer` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.5.1, pi 1.8.0, Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 422 |
| hidden pointer tests | pass | pointer tests: 44 passed, 0 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `▄▁▂▃█▇▃█▂` | 3m26s | 23m55s | 50m32s |
| peak ctx | `▅▁▂▄██▄█▂` | 9.5K | 22.2K | 34.7K |
| speed | `▅█▇▅▁▁▅▁▇` | 7.9 t/s | 8.3 t/s | 8.7 t/s |
| wired | `▅▄█▄▆▄▁▃▁` | 12.4 GB | 12.6 GB | 12.9 GB |
| swap | `▆▁▇▂█▅▁▅▁` | +0.0 GB | +0.1 GB | +0.2 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired | swap |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | Thu 23:33 | T0 | done | 20m21s | 19 | 23.7K  48% | 8.3 | 12.7 GB | +0.1 |
| 02 | Thu 23:53 | T1 | done | 3m26s | 6 | 9.5K  19% | 8.7 | 12.6 GB |  |
| 03 | Thu 23:57 | T2 | done | 9m27s | 10 | 13.4K  27% | 8.6 | 12.9 GB | +0.1 |
| 04 | Fri 00:06 | T3 | done | 17m15s | 15 | 18.6K  37% | 8.4 | 12.6 GB |  |
| 05 | Fri 00:24 | T4 | done | 48m00s | 46 (2✗) | 34.4K  70% | 8.0 | 12.8 GB | +0.2 |
| 06 | Fri 01:12 | T5 | done | 46m41s | 26 (3✗) | 34.5K  70% | 7.9 | 12.6 GB | +0.1 |
| 07 | Fri 01:58 | T6 | done | 15m42s | 16 | 19.9K  40% | 8.3 | 12.4 GB |  |
| 08 | Fri 02:14 | T7 | done | 50m32s | 34 | 34.7K  70% | 8.0 | 12.5 GB | +0.1 |
| 09 | Fri 03:05 | T8 | done | 3m54s | 7 | 11.4K  23% | 8.6 | 12.4 GB |  |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 9; 9/9 tasks done |
| time | 2.7 h writing, 52 min reading prompts, 0 min running tools |
| start-up | 30s per session until the first answer |
| speed | 8.0 tokens/s while writing; by context: 8.5 at 0–16K, 8.1 at 16–24K, 7.7 at 24–32K, 7.5 at 32–40K |
| tokens | 78.4K written, 173.2K read and 2.6M from the cache |
| context | at most 34.7K of 48K; full in 0 sessions |
| thinking | 90% of the text outside tool calls; the reasoning budget cut off 5 of 150 steps, the output limit 0 |
| tool calls | 179, 5 failed |
| memory | wired at most 12.9 GB, available at least 0.5 GB, swap +0.2 GB (at most 1.1 GB), model server 4.3 GB, worst pressure warn |

## Files

- changed by the agent: parson.c, parson.h, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
