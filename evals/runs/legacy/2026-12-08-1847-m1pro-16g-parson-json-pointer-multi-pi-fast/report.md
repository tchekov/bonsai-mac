# parson-json-pointer · bonsai Q2_0 · fast

**44 of 44 hidden tests passed after 2.2 h.** The agent said it was finished.

- run: `2026-12-08-1847-m1pro-16g-parson-json-pointer-multi-pi-fast`, from suite `local-16g`
- model: Ternary Bonsai 2.5 27B · Q2_0, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `parson-json-pointer` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.5.0, pi 1.8.0, Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 403 |
| hidden pointer tests | pass | pointer tests: 44 passed, 0 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `▅▂█▅▄▃▂` | 3m44s | 18m39s | 42m54s |
| peak ctx | `▄▁█▅▅▄▁` | 9.1K | 19.8K | 33.7K |
| speed | `▅█▁▄▄▅█` | 7.9 t/s | 8.4 t/s | 8.7 t/s |
| wired | `▆▂▃█▄▃▁` | 12.4 GB | 12.6 GB | 13.0 GB |
| swap | `█▄▃▁▁▄▁` | +0.0 GB | +0.1 GB | +0.2 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired | swap |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 18:47 | T0 | done | 21m31s | 17 | 21.2K  43% | 8.4 | 12.8 GB | +0.2 |
| 02 | 19:09 | T1 | done | 3m44s | 8 | 9.1K  18% | 8.7 | 12.5 GB |  |
| 03 | 19:13 | T2 | done | 42m54s | 36 (2✗) | 33.7K  68% | 7.9 | 12.5 GB |  |
| 04 | 19:56 | T3 | done | 22m43s | 18 (2✗) | 23.2K  47% | 8.3 | 13.0 GB |  |
| 05 | 20:18 | T4 | done | 21m22s | 22 | 23.1K  46% | 8.3 | 12.7 GB |  |
| 06 | 20:40 | T5 | done | 14m16s | 17 | 19.0K  38% | 8.4 | 12.6 GB |  |
| 07 | 20:54 | T6 | done | 4m03s | 7 | 9.6K  19% | 8.7 | 12.4 GB |  |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 7; 7/7 tasks done |
| time | 1.8 h writing, 21 min reading prompts, 0 min running tools |
| start-up | 35s per session until the first answer |
| speed | 8.2 tokens/s while writing; by context: 8.5 at 0–16K, 8.1 at 16–24K, 7.7 at 24–32K, 7.5 at 32–40K |
| tokens | 53.6K written, 70.0K read and 1.7M from the cache |
| context | at most 33.7K of 48K; full in 0 sessions |
| thinking | 91% of the text outside tool calls; the reasoning budget cut off 4 of 109 steps, the output limit 0 |
| tool calls | 125, 4 failed |
| memory | wired at most 13.0 GB, available at least 0.5 GB, swap +0.2 GB (at most 0.6 GB), model server 4.3 GB, worst pressure warn |

## Files

- changed by the agent: parson.c, parson.h, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
