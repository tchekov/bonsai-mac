# parson-json-patch · bonsai Q2_0 · fast

**124 of 124 hidden tests passed after 5.4 h.** It was stopped: T5 filled the context 3 sessions in a row: split it in .bonsai/state.json or use a profile with a larger window.

> ⚠ The agent changed files outside the allowed ones: smoke_patch, smoke_patch.c, smoke_patch_asan.

- run: `2026-12-08-2122-m1pro-16g-parson-json-patch-multi-pi-fast`, from suite `hard-16g`
- model: Ternary Bonsai 2.5 27B · Q2_0, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `parson-json-patch` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.5.0, pi 1.8.0, Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 447 |
| hidden patch tests | pass | patch tests: 124 passed, 0 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `▄█▃▃▃▃█▇█` | 14m12s | 36m05s | 1h01m |
| peak ctx | `▃█▁▁▁▂███` | 18.8K | 31.1K | 44.5K |
| speed | `▅▁██▇▇▂▁▂` | 7.7 t/s | 8.1 t/s | 8.4 t/s |
| wired | `█▁▁▁▁▂▂▂▂` | 12.5 GB | 13.0 GB | 15.1 GB |
| swap | `█▁▁▁▁▁▁▁▁` | +0.0 GB | +0.4 GB | +3.1 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired | swap |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | Tue 21:22 | T0 | done | 26m24s | 14 | 26.7K  54% | 8.2 | 15.1 GB | +3.1 |
| 02 | Tue 21:48 | T1 | context full | 59m12s | 37 (3✗) | 43.8K  89% | 7.7 | 12.7 GB | +0.1 |
| 03 | Tue 22:47 | T1 | done | 14m12s | 14 | 18.8K  38% | 8.4 | 12.6 GB |  |
| 04 | Tue 23:02 | T2 | done | 15m55s | 14 | 19.4K  39% | 8.4 | 12.5 GB |  |
| 05 | Tue 23:18 | T3 | done | 14m12s | 14 | 19.2K  39% | 8.4 | 12.6 GB |  |
| 06 | Tue 23:32 | T4 | done | 18m06s | 14 | 21.6K  43% | 8.3 | 12.9 GB |  |
| 07 | Tue 23:50 | T5 | context full | 59m52s | 25 (3✗) | 44.5K  90% | 7.8 | 12.8 GB | +0.2 |
| 08 | Wed 00:50 | T5 | context full | 55m09s | 27 (3✗) | 43.2K  87% | 7.8 | 12.8 GB |  |
| 09 | Wed 01:45 | T5 | context full | 1h01m | 26 (6✗) | 43.1K  87% | 7.8 | 12.7 GB |  |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 9; 5/9 tasks done |
| time | 4.7 h writing, 43 min reading prompts, 0 min running tools |
| start-up | 43s per session until the first answer |
| speed | 7.8 tokens/s while writing; by context: 8.5 at 0–16K, 8.1 at 16–24K, 7.8 at 24–32K, 7.4 at 32–40K, 7.2 at 40–48K |
| tokens | 131.8K written, 140.6K read and 3.3M from the cache |
| context | at most 44.5K of 48K; full in 4 sessions |
| thinking | 94% of the text outside tool calls; the reasoning budget cut off 20 of 151 steps, the output limit 0 |
| tool calls | 185, 15 failed |
| memory | wired at most 15.1 GB, available at least 0.1 GB, swap +3.1 GB (at most 3.8 GB), model server 4.3 GB, worst pressure warn |

## Files

- changed by the agent: parson.c, parson.h, smoke_patch, smoke_patch.c, smoke_patch_asan, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
