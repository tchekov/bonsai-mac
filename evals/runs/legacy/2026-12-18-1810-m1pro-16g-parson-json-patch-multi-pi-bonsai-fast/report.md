# parson-json-patch · bonsai PTQ1_0 · fast

**124 of 124 hidden tests passed after 6.5 h.** The agent said it was finished.

- run: `2026-12-18-1810-m1pro-16g-parson-json-patch-multi-pi-bonsai-fast`, from suite `16g-hard`
- model: Ternary Bonsai 2.5 27B · PTQ1_0, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `parson-json-patch` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.6.0, pi 1.8.0, llama-server prismml 12368 (cefef7c9d), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 639 |
| hidden patch tests | pass | patch tests: 124 passed, 0 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `▃██▃▇▇█▇▃▂` | 4m29s | 38m54s | 59m44s |
| peak ctx | `▄▇█▄████▆▁` | 12.6K | 35.6K | 43.9K |
| speed | `▅▂▁▅▁▃▁▁▄█` | 11.5 t/s | 12.1 t/s | 13.5 t/s |
| wired | `▃▁▁▁▃▁▇█▁▂` | 10.6 GB | 10.8 GB | 11.2 GB |
| swap | `▁▁▁▁▁▁█▃▁▁` | +0.0 GB | +0.0 GB | +0.1 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | Fri 18:10 | T0 | done | 19m39s | 16 | 27.3K  55% | 12.7 | 10.8 GB |
| 02 | Fri 18:30 | T1 | done | 55m56s | 41 (3✗) | 39.9K  81% | 11.7 | 10.7 GB |
| 03 | Fri 19:26 | T2 | context full | 56m47s | 50 (3✗) | 43.9K  89% | 11.5 | 10.7 GB |
| 04 | Fri 20:22 | T2 | done | 14m01s | 18 | 25.9K  52% | 12.5 | 10.6 GB |
| 05 | Fri 20:37 | T3 | done | 54m31s | 45 | 42.8K  87% | 11.5 | 10.8 GB |
| 06 | Fri 21:31 | T4 | context full | 52m30s | 23 | 43.6K  88% | 12.2 | 10.7 GB |
| 07 | Fri 22:24 | T4 | done | 59m44s | 32 (4✗) | 42.0K  85% | 11.5 | 11.2 GB |
| 08 | Fri 23:23 | T5 | context full | 54m43s | 30 (1✗) | 43.7K  88% | 11.6 | 11.2 GB |
| 09 | Sat 00:18 | T5 | done | 16m37s | 9 | 34.5K  70% | 12.2 | 10.6 GB |
| 10 | Sat 00:35 | T6 | done | 4m29s | 8 | 12.6K  25% | 13.5 | 10.7 GB |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 10; 7/7 tasks done |
| time | 4.3 h writing, 2.2 h reading prompts, 0 min running tools |
| start-up | 23s per session until the first answer |
| speed | 11.4 tokens/s while writing; by context: 13.4 at 0–16K, 12.4 at 16–24K, 11.6 at 24–32K, 10.9 at 32–40K, 10.3 at 40–48K |
| tokens | 176.1K written, 361.5K read and 5.5M from the cache |
| context | at most 43.9K of 48K; full in 3 sessions |
| thinking | 94% of the text outside tool calls; the reasoning budget cut off 34 of 227 steps, the output limit 0 |
| tool calls | 272, 11 failed |
| memory | wired at most 11.2 GB, available at least 1.0 GB, swap +0.1 GB (at most 0.1 GB), model server 4.3 GB, worst pressure warn |
| power, whole Mac | peak 51 W, average 41 W, 265 Wh |

## Files

- changed by the agent: parson.c, parson.h, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
