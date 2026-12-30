# parson-json-pointer · bonsai PTQ1_0 · lite48-ptq1

**44 of 44 hidden tests passed after 1.7 h.** The agent said it was finished.

- run: `2026-12-16-1309-m1pro-16g-parson-json-pointer-multi-pi-lite48-ptq1`, from suite `16g-profile-design`
- model: Ternary Bonsai 2.5 27B · PTQ1_0, profile `lite48-ptq1` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `parson-json-pointer` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.6.0, pi 1.8.0, llama-server prismml 12368 (cefef7c9d), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 410 |
| hidden pointer tests | pass | pointer tests: 44 passed, 0 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `▄█▃▇▂` | 7m35s | 20m29s | 36m47s |
| peak ctx | `▄█▂▇▁` | 15.1K | 24.6K | 34.7K |
| speed | `▆▁▇▃█` | 12.0 t/s | 12.8 t/s | 13.4 t/s |
| wired | `▄▅█▃▁` | 10.7 GB | 11.1 GB | 11.5 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 13:09 | T0 | done | 17m07s | 20 | 23.7K  48% | 13.0 | 11.0 GB |
| 02 | 13:26 | T1 | done | 36m47s | 35 | 34.7K  70% | 12.0 | 11.2 GB |
| 03 | 14:03 | T2 | done | 11m18s | 14 | 17.4K  35% | 13.1 | 11.5 GB |
| 04 | 14:14 | T3 | done | 29m39s | 25 | 31.9K  64% | 12.3 | 10.9 GB |
| 05 | 14:44 | T4 | done | 7m35s | 13 | 15.1K  30% | 13.4 | 10.7 GB |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 5; 5/5 tasks done |
| time | 1.2 h writing, 29 min reading prompts, 0 min running tools |
| start-up | 28s per session until the first answer |
| speed | 12.4 tokens/s while writing; by context: 13.2 at 0–16K, 12.4 at 16–24K, 11.5 at 24–32K, 11.0 at 32–40K |
| tokens | 54.3K written, 83.1K read and 1.4M from the cache |
| context | at most 34.7K of 48K; full in 0 sessions |
| thinking | 93% of the text outside tool calls; the reasoning budget cut off 7 of 87 steps, the output limit 0 |
| tool calls | 107, 0 failed |
| memory | wired at most 11.5 GB, available at least 1.3 GB, swap +0.0 GB (at most 0.5 GB), model server 4.3 GB, worst pressure normal |

## Files

- changed by the agent: parson.c, parson.h, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
