# parson-json-pointer · bonsai Q2_0 · lite

**43 of 44 hidden tests passed after 3.3 h.** The agent said it was finished.

- run: `2026-12-07-2145-m1pro-16g-parson-json-pointer-multi-pi-lite`, from suite `next-16g`
- model: Ternary Bonsai 2.5 27B · Q2_0, profile `lite` (48K window, q4_0 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `parson-json-pointer` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.5.0, pi 1.8.0, Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 421 |
| hidden pointer tests | **fail** (exit 1) | pointer tests: 43 passed, 1 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `▃▃▄█▇▅▂` | 6m21s | 28m14s | 53m52s |
| peak ctx | `▂▃▄█▇▅▁` | 12.4K | 23.3K | 35.8K |
| speed | `▇▅▄▁▂▄█` | 6.1 t/s | 6.7 t/s | 7.4 t/s |
| wired | `█▅▁█▂▂▁` | 10.3 GB | 10.6 GB | 11.0 GB |
| swap | `██▁▃▁▁▁` | +0.0 GB | +0.1 GB | +0.2 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired | swap |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | Mon 21:45 | T0 | done | 14m45s | 11 | 15.3K  31% | 7.2 | 11.0 GB | +0.2 |
| 02 | Mon 22:00 | T1 | done | 15m48s | 21 | 19.3K  39% | 6.9 | 10.7 GB | +0.2 |
| 03 | Mon 22:16 | T2 | done | 25m53s | 25 (7✗) | 21.7K  44% | 6.7 | 10.3 GB |  |
| 04 | Mon 22:42 | T3 | done | 53m52s | 31 (6✗) | 35.8K  72% | 6.1 | 11.0 GB |  |
| 05 | Mon 23:36 | T4 | done | 47m20s | 24 (1✗) | 32.0K  65% | 6.2 | 10.4 GB |  |
| 06 | Tue 00:23 | T5 | done | 33m36s | 19 | 27.0K  54% | 6.6 | 10.5 GB |  |
| 07 | Tue 00:57 | T6 | done | 6m21s | 10 (1✗) | 12.4K  25% | 7.4 | 10.3 GB |  |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 7; 7/7 tasks done |
| time | 2.8 h writing, 26 min reading prompts, 0 min running tools |
| start-up | 31s per session until the first answer |
| speed | 6.2 tokens/s while writing; by context: 7.1 at 0–16K, 6.2 at 16–24K, 5.5 at 24–32K, 5.1 at 32–40K |
| tokens | 63.4K written, 87.0K read and 2.0M from the cache |
| context | at most 35.8K of 48K; full in 0 sessions |
| thinking | 90% of the text outside tool calls; the reasoning budget cut off 19 of 121 steps, the output limit 0 |
| tool calls | 141, 15 failed |
| memory | wired at most 11.0 GB, available at least 0.9 GB, swap +0.2 GB (at most 1.7 GB), model server 2.1 GB, worst pressure warn |

## Files

- changed by the agent: parson.c, parson.h, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
