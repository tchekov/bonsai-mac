# parson-array-find · bonsai PTQ1_0 · fast

**15 of 15 hidden tests passed after 30 min.** The agent said it was finished.

- run: `2026-12-16-2126-m1pro-16g-parson-array-find-multi-pi-bonsai-fast`, from suite `16g-defaults`
- model: Ternary Bonsai 2.5 27B · PTQ1_0, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `parson-array-find` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.6.0, pi 1.8.0, llama-server prismml 12368 (cefef7c9d), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 382 |
| hidden find tests | pass | find tests: 15 passed, 0 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `█▅▇` | 6m45s | 9m53s | 12m50s |
| peak ctx | `█▁▅` | 13.1K | 15.6K | 17.8K |
| speed | `▁█▂` | 13.3 t/s | 13.4 t/s | 13.5 t/s |
| wired | `█▄▁` | 11.0 GB | 11.1 GB | 11.2 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 21:26 | T0 | done | 12m50s | 17 | 17.8K  36% | 13.3 | 11.2 GB |
| 02 | 21:39 | T1 | done | 6m45s | 18 | 13.1K  26% | 13.5 | 11.1 GB |
| 03 | 21:46 | T2 | done | 10m05s | 14 | 16.0K  32% | 13.4 | 11.0 GB |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 3; 3/3 tasks done |
| time | 21 min writing, 9 min reading prompts, 0 min running tools |
| start-up | 41s per session until the first answer |
| speed | 13.3 tokens/s while writing; by context: 13.4 at 0–16K, 12.9 at 16–24K |
| tokens | 16.6K written, 25.7K read and 372.1K from the cache |
| context | at most 17.8K of 48K; full in 0 sessions |
| thinking | 89% of the text outside tool calls; the reasoning budget cut off 1 of 36 steps, the output limit 0 |
| tool calls | 49, 0 failed |
| memory | wired at most 11.2 GB, available at least 1.3 GB, swap +0.0 GB (at most 0.2 GB), model server 4.1 GB, worst pressure normal |

## Files

- changed by the agent: parson.c, parson.h, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
