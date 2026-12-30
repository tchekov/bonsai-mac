# parson-json-pointer · bonsai PQ2_0 · fast-pq2

**44 of 44 hidden tests passed after 1.9 h.** The agent said it was finished.

- run: `2026-12-16-0435-m1pro-16g-parson-json-pointer-multi-pi-fast-pq2`, from suite `16g-profile-design`
- model: Ternary Bonsai 2.5 27B · PQ2_0, profile `fast-pq2` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `parson-json-pointer` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.6.0, pi 1.8.0, llama-server prismml 12368 (cefef7c9d), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 417 |
| hidden pointer tests | pass | pointer tests: 44 passed, 0 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `▄█▄▇▃` | 11m48s | 22m48s | 38m35s |
| peak ctx | `▂█▁█▁` | 20.7K | 27.5K | 36.2K |
| speed | `█▁█▂▆` | 12.7 t/s | 13.3 t/s | 13.8 t/s |
| wired | `█▂▁▄▁` | 12.0 GB | 12.0 GB | 12.0 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 04:35 | T0 | done | 15m28s | 17 | 23.3K  47% | 13.8 | 12.0 GB |
| 02 | 04:51 | T1 | done | 38m35s | 35 (2✗) | 35.5K  72% | 12.7 | 12.0 GB |
| 03 | 05:29 | T2 | done | 14m45s | 20 | 20.7K  42% | 13.8 | 12.0 GB |
| 04 | 05:44 | T3 | done | 33m23s | 34 | 36.2K  73% | 12.8 | 12.0 GB |
| 05 | 06:17 | T4 | done | 11m48s | 18 (1✗) | 21.6K  44% | 13.5 | 12.0 GB |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 5; 5/5 tasks done |
| time | 1.4 h writing, 32 min reading prompts, 0 min running tools |
| start-up | 27s per session until the first answer |
| speed | 12.7 tokens/s while writing; by context: 14.1 at 0–16K, 13.1 at 16–24K, 12.2 at 24–32K, 11.5 at 32–40K |
| tokens | 62.1K written, 111.2K read and 1.7M from the cache |
| context | at most 36.2K of 48K; full in 0 sessions |
| thinking | 94% of the text outside tool calls; the reasoning budget cut off 11 of 100 steps, the output limit 0 |
| tool calls | 124, 3 failed |
| memory | wired at most 12.0 GB, available at least 1.1 GB, swap +0.0 GB (at most 0.9 GB), model server 4.3 GB, worst pressure normal |

## Files

- changed by the agent: parson.c, parson.h, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
