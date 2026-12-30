# parson-json-patch · bonsai PTQ1_0 · fast

**108 of 124 hidden tests passed, but make test failed after 6.2 h.** It was interrupted: T4 is still not done 2 sessions after it was re-planned: split it in .bonsai/state.json, or the model can't do it.

- run: `2026-12-18-0234-m1pro-16g-parson-json-patch-multi-pi-bonsai-fast`, from suite `16g-hard`
- model: Ternary Bonsai 2.5 27B · PTQ1_0, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `parson-json-patch` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.6.0, pi 1.8.0, llama-server prismml 12368 (cefef7c9d), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | **fail** (exit 1) | Tests failed: 21 |
| hidden patch tests | **fail** (exit 1) | patch tests: 108 passed, 16 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `▃█▃▅▇▇▇▆▆` | 14m31s | 41m02s | 1h00m |
| peak ctx | `▂█▁▅███▅▆` | 22.4K | 36.4K | 44.0K |
| speed | `█▁▇▃▂▂▁▄▄` | 11.5 t/s | 12.0 t/s | 12.9 t/s |
| wired | `▂▂▁▂▂▁▂█▂` | 10.8 GB | 11.0 GB | 11.6 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 02:34 | T0 | done | 19m04s | 12 | 24.0K  48% | 12.9 | 10.9 GB |
| 02 | 02:53 | T1 | done | 1h00m | 42 (2✗) | 42.5K  86% | 11.5 | 10.9 GB |
| 03 | 03:54 | T2 | done | 14m31s | 15 | 22.4K  45% | 12.6 | 10.8 GB |
| 04 | 04:08 | T3 | done | 34m46s | 21 | 35.0K  71% | 11.9 | 11.0 GB |
| 05 | 04:43 | T4 | context full | 52m01s | 33 (2✗) | 44.0K  89% | 11.6 | 10.9 GB |
| 06 | 05:35 | T4 | context full | 51m48s | 42 (2✗) | 43.9K  89% | 11.6 | 10.9 GB |
| 07 | 06:27 | T4 | context full | 54m11s | 35 (2✗) | 43.7K  88% | 11.6 | 11.0 GB |
| 08 | 07:21 | T4 | continues | 41m13s | 19 | 35.1K  71% | 12.0 | 11.6 GB |
| 09 | 08:02 | T4 | continues | 41m18s | 15 | 36.9K  75% | 12.2 | 11.0 GB |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 9; 4/12 tasks done |
| time | 4.0 h writing, 2.1 h reading prompts, 0 min running tools |
| start-up | 24s per session until the first answer |
| speed | 11.5 tokens/s while writing; by context: 13.3 at 0–16K, 12.4 at 16–24K, 11.5 at 24–32K, 10.9 at 32–40K, 10.3 at 40–48K |
| tokens | 165.7K written, 358.4K read and 4.9M from the cache |
| context | at most 44.0K of 48K; full in 3 sessions |
| thinking | 94% of the text outside tool calls; the reasoning budget cut off 28 of 207 steps, the output limit 0 |
| tool calls | 234, 8 failed |
| memory | wired at most 11.6 GB, available at least 1.1 GB, swap +0.0 GB (at most 0.3 GB), model server 4.3 GB, worst pressure warn |
| power, whole Mac | peak 47 W, average 41 W, 250 Wh |

## Files

- changed by the agent: parson.c, parson.h, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
