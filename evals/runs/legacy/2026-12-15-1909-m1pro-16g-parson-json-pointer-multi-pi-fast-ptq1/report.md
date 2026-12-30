# parson-json-pointer · bonsai PTQ1_0 · fast-ptq1

**44 of 44 hidden tests passed after 1.5 h.** It was interrupted.

- run: `2026-12-15-1909-m1pro-16g-parson-json-pointer-multi-pi-fast-ptq1`, from suite `16g-prismml`
- model: Ternary Bonsai 2.5 27B · PTQ1_0, profile `fast-ptq1` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `parson-json-pointer` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.6.0, pi 1.8.0, llama-server prismml 12368 (cefef7c9d), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 396 |
| hidden pointer tests | pass | pointer tests: 44 passed, 0 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `▃█▅▅▁` | 40s | 18m00s | 37m01s |
| peak ctx | `▅█▆▆▁` | 4.2K | 22.6K | 34.7K |
| speed | `▄▁▃▂█` | 12.1 t/s | 13.0 t/s | 14.3 t/s |
| wired | `▅▁▁█▃` | 10.8 GB | 11.0 GB | 11.4 GB |
| swap | `▁▁▁█▁` | +0.0 GB | +0.0 GB | +0.2 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired | swap |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 19:09 | T0 | done | 13m11s | 14 | 20.2K  41% | 13.2 | 11.2 GB |  |
| 02 | 19:23 | T1 | done | 37m01s | 35 (4✗) | 34.7K  70% | 12.1 | 10.8 GB |  |
| 03 | 20:00 | T2 | done | 19m05s | 27 | 26.1K  53% | 12.7 | 10.8 GB |  |
| 04 | 20:19 | T3 | done | 20m02s | 26 | 27.8K  56% | 12.5 | 11.4 GB | +0.2 |
| 05 | 20:39 | T4 | interrupted | 40s | 3 | 4.2K   8% | 14.3 | 11.0 GB |  |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 5; 4/5 tasks done |
| time | 1.0 h writing, 27 min reading prompts, 0 min running tools |
| start-up | 35s per session until the first answer |
| speed | 12.2 tokens/s while writing; by context: 13.5 at 0–16K, 12.4 at 16–24K, 11.6 at 24–32K, 11.0 at 32–40K |
| tokens | 45.6K written, 78.9K read and 1.3M from the cache |
| context | at most 34.7K of 48K; full in 0 sessions |
| thinking | 94% of the text outside tool calls; the reasoning budget cut off 6 of 77 steps, the output limit 0 |
| tool calls | 105, 4 failed |
| memory | wired at most 11.4 GB, available at least 1.1 GB, swap +0.2 GB (at most 0.2 GB), model server 4.3 GB, worst pressure warn |

## Files

- changed by the agent: parson.c, parson.h, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
