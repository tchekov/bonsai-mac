# parson-json-pointer · bonsai PTQ1_0 · fast

**43 of 44 hidden tests passed after 1.4 h.** The agent said it was finished.

- run: `2026-12-16-2156-m1pro-16g-parson-json-pointer-multi-pi-bonsai-fast`, from suite `16g-defaults`
- model: Ternary Bonsai 2.5 27B · PTQ1_0, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `parson-json-pointer` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.6.0, pi 1.8.0, llama-server prismml 12368 (cefef7c9d), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 436 |
| hidden pointer tests | **fail** (exit 1) | pointer tests: 43 passed, 1 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `▇█▆▇▄▂` | 3m20s | 13m53s | 21m00s |
| peak ctx | `▆█▅▇▄▁` | 10.3K | 21.0K | 28.0K |
| speed | `▃▁▄▃▅█` | 12.5 t/s | 13.0 t/s | 13.7 t/s |
| wired | `▂▁▁█▁▁` | 10.9 GB | 11.1 GB | 11.6 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 21:56 | T0 | done | 19m03s | 18 | 24.1K  49% | 12.9 | 11.0 GB |
| 02 | 22:15 | T1 | done | 21m00s | 27 | 28.0K  57% | 12.5 | 10.9 GB |
| 03 | 22:36 | T2 | done | 13m57s | 19 | 21.4K  43% | 13.0 | 10.9 GB |
| 04 | 22:50 | T3 | done | 16m30s | 15 | 24.4K  49% | 12.9 | 11.6 GB |
| 05 | 23:06 | T4 | done | 9m31s | 14 | 17.9K  36% | 13.2 | 10.9 GB |
| 06 | 23:16 | T5 | done | 3m20s | 6 | 10.3K  21% | 13.7 | 10.9 GB |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 6; 6/6 tasks done |
| time | 60 min writing, 23 min reading prompts, 0 min running tools |
| start-up | 28s per session until the first answer |
| speed | 12.6 tokens/s while writing; by context: 13.4 at 0–16K, 12.4 at 16–24K, 11.8 at 24–32K |
| tokens | 45.0K written, 68.3K read and 1.2M from the cache |
| context | at most 28.0K of 48K; full in 0 sessions |
| thinking | 92% of the text outside tool calls; the reasoning budget cut off 7 of 82 steps, the output limit 0 |
| tool calls | 99, 0 failed |
| memory | wired at most 11.6 GB, available at least 1.0 GB, swap +0.0 GB (at most 0.2 GB), model server 4.2 GB, worst pressure warn |

## Files

- changed by the agent: parson.c, parson.h, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
