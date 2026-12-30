# parson-json-pointer · bonsai Q2_0 · fast

**44 of 44 hidden tests passed after 1.8 h.** The agent said it was finished.

- run: `2026-12-13-1809-m1pro-16g-parson-json-pointer-multi-pi-fast`
- model: Ternary Bonsai 2.5 27B · Q2_0, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `parson-json-pointer` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.6.0, pi 1.8.0, Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 454 |
| hidden pointer tests | pass | pointer tests: 44 passed, 0 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `▅▇▄█▄▂` | 4m57s | 18m15s | 31m12s |
| peak ctx | `▄▆▃█▃▁` | 10.7K | 20.8K | 31.9K |
| speed | `▆▂▇▁▆█` | 8.0 t/s | 8.4 t/s | 8.6 t/s |
| wired | `▅▂▁█▄▄` | 12.2 GB | 12.6 GB | 13.2 GB |
| swap | `▂▂▁█▁▁` | +0.0 GB | +0.3 GB | +1.4 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired | swap |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 18:09 | T0 | done | 19m56s | 16 | 20.2K  41% | 8.5 | 12.7 GB | +0.1 |
| 02 | 18:29 | T1 | done | 28m39s | 24 | 27.2K  55% | 8.1 | 12.3 GB | +0.2 |
| 03 | 18:58 | T2 | done | 12m51s | 15 | 17.1K  34% | 8.5 | 12.2 GB |  |
| 04 | 19:11 | T3 | done | 31m12s | 29 (1✗) | 31.9K  64% | 8.0 | 13.2 GB | +1.4 |
| 05 | 19:42 | T4 | done | 11m56s | 12 | 17.8K  36% | 8.5 | 12.6 GB |  |
| 06 | 19:54 | T5 | done | 4m57s | 10 | 10.7K  21% | 8.6 | 12.6 GB |  |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 6; 6/6 tasks done |
| time | 1.5 h writing, 19 min reading prompts, 0 min running tools |
| start-up | 34s per session until the first answer |
| speed | 8.2 tokens/s while writing; by context: 8.5 at 0–16K, 8.1 at 16–24K, 7.7 at 24–32K |
| tokens | 44.1K written, 65.1K read and 1.3M from the cache |
| context | at most 31.9K of 48K; full in 0 sessions |
| thinking | 91% of the text outside tool calls; the reasoning budget cut off 7 of 86 steps, the output limit 0 |
| tool calls | 106, 1 failed |
| memory | wired at most 13.2 GB, available at least 0.5 GB, swap +1.4 GB (at most 1.6 GB), model server 4.3 GB, worst pressure warn |

## Files

- changed by the agent: parson.c, parson.h, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
