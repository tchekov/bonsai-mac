# parson-json-patch · bonsai Q2_0 · long

**123 of 124 hidden tests passed after 11.2 h.** The agent said it was finished.

- run: `2026-12-09-0247-m1pro-16g-parson-json-patch-multi-pi-long`, from suite `hard-16g`
- model: Ternary Bonsai 2.5 27B · Q2_0, profile `long` (96K window, q4_0 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `parson-json-patch` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.5.0, pi 1.8.0, Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 520 |
| hidden patch tests | **fail** (exit 1) | patch tests: 123 passed, 1 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `▃▂█▂▅▇█▇▁` | 6m26s | 1h14m | 2h16m |
| peak ctx | `▃▂▇▂▅▇█▆▁` | 13.4K | 40.7K | 64.7K |
| speed | `▆▆▃▇▃▁▁▂█` | 4.8 t/s | 5.9 t/s | 7.2 t/s |
| wired | `▂▁▂▁▇█▇█▇` | 11.5 GB | 12.2 GB | 12.8 GB |
| swap | `▁▁▁▁█▂▂▁▁` | +0.0 GB | +0.1 GB | +0.7 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired | swap |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 02:47 | T0 | done | 38m08s | 22 | 27.3K  27% | 6.6 | 11.6 GB |  |
| 02 | 03:25 | T1 | done | 28m40s | 14 | 23.0K  23% | 6.6 | 11.5 GB |  |
| 03 | 03:54 | T2 | done | 2h16m | 63 (10✗) | 60.5K  61% | 5.5 | 11.7 GB |  |
| 04 | 06:10 | T3 | done | 24m50s | 13 | 21.4K  21% | 6.9 | 11.6 GB |  |
| 05 | 06:35 | T4 | done | 1h12m | 41 (2✗) | 42.9K  43% | 5.5 | 12.6 GB | +0.7 |
| 06 | 07:47 | T5 | done | 2h03m | 61 (1✗) | 59.8K  60% | 4.9 | 12.7 GB |  |
| 07 | 09:51 | T6 | done | 2h12m | 51 (9✗) | 64.7K  65% | 4.8 | 12.6 GB |  |
| 08 | 12:03 | T7 | done | 1h51m | 34 (2✗) | 53.6K  54% | 5.1 | 12.8 GB |  |
| 09 | 13:55 | T8 | done | 6m26s | 8 | 13.4K  13% | 7.2 | 12.6 GB |  |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 9; 9/9 tasks done |
| time | 10.2 h writing, 1.1 h reading prompts, 0 min running tools |
| start-up | 1m02s per session until the first answer |
| speed | 5.1 tokens/s while writing; by context: 7.1 at 0–16K, 6.2 at 16–24K, 5.5 at 24–32K, 5.0 at 32–40K, 4.6 at 40–48K, 4.0 at 48–64K, 3.6 at 64–96K |
| tokens | 187.3K written, 191.1K read and 8.6M from the cache |
| context | at most 64.7K of 96K; full in 0 sessions |
| thinking | 92% of the text outside tool calls; the reasoning budget cut off 21 of 272 steps, the output limit 0 |
| tool calls | 307, 24 failed |
| memory | wired at most 12.8 GB, available at least 0.6 GB, swap +0.7 GB (at most 1.4 GB), model server 3.1 GB, worst pressure warn |

## Files

- changed by the agent: parson.c, parson.h, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
