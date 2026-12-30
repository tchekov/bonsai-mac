# parson-json-pointer · bonsai PTQ1_0 · fast

**44 of 44 hidden tests passed after 1.6 h.** The agent said it was finished.

- run: `2026-12-21-0153-m1pro-16g-parson-json-pointer-multi-pi-bonsai-fast`, from suite `16g-repeats`
- model: Ternary Bonsai 2.5 27B · PTQ1_0, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `parson-json-pointer` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.7.1, pi 1.8.0, llama-server prismml 12368 (cefef7c9d), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 413 |
| hidden pointer tests | pass | pointer tests: 44 passed, 0 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `▄▆▄▅█▂` | 4m05s | 15m37s | 27m01s |
| peak ctx | `▄▆▄▆█▁` | 10.8K | 22.0K | 32.0K |
| speed | `▆▂▅▃▁█` | 12.3 t/s | 13.0 t/s | 13.8 t/s |
| wired | `▃▄▁▅█▄` | 10.3 GB | 10.4 GB | 10.5 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 01:53 | T0 | done | 13m25s | 12 | 19.6K  39% | 13.4 | 10.3 GB |
| 02 | 02:06 | T1 | done | 19m13s | 28 | 26.2K  53% | 12.6 | 10.4 GB |
| 03 | 02:26 | T2 | done | 13m06s | 18 | 18.8K  38% | 13.2 | 10.3 GB |
| 04 | 02:39 | T3 | done | 16m52s | 23 (1✗) | 24.5K  49% | 12.8 | 10.4 GB |
| 05 | 02:56 | T4 | done | 27m01s | 26 | 32.0K  65% | 12.3 | 10.5 GB |
| 06 | 03:23 | T5 | done | 4m05s | 9 | 10.8K  22% | 13.8 | 10.4 GB |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 6; 6/6 tasks done |
| time | 1.1 h writing, 25 min reading prompts, 0 min running tools |
| start-up | 25s per session until the first answer |
| speed | 12.5 tokens/s while writing; by context: 13.4 at 0–16K, 12.5 at 16–24K, 11.6 at 24–32K |
| tokens | 51.9K written, 71.2K read and 1.4M from the cache |
| context | at most 32.0K of 48K; full in 0 sessions |
| thinking | 93% of the text outside tool calls; the reasoning budget cut off 8 of 92 steps, the output limit 0 |
| tool calls | 116, 1 failed |
| memory | wired at most 10.5 GB, available at least 1.4 GB, swap +0.0 GB (at most 0.1 GB), model server 4.3 GB, worst pressure normal |
| power, whole Mac | peak 46 W, average 41 W, 64 Wh |

## Files

- changed by the agent: parson.c, parson.h, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
