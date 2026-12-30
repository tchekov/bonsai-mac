# parson-json-pointer · bonsai Q2_0 · long

**44 of 44 hidden tests passed after 8.5 h.** The agent said it was finished.

> ⚠ The agent may have seen the hidden checks or other runs, so the result may not be a fair measurement: see [below](#possible-access-to-hidden-checks).

- run: `2026-12-06-2012-m1pro-16g-parson-json-pointer-multi-pi-long`, from suite `harness-16g`
- model: Ternary Bonsai 2.5 27B · Q2_0, profile `long` (96K window, q4_0 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `parson-json-pointer` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.3.0, pi 1.8.0, Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 429 |
| hidden pointer tests | pass | pointer tests: 44 passed, 0 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `▃▁▂▂▂▇█▃▂▂▂▂▂▂▅▂` | 4m52s | 31m45s | 1h59m |
| peak ctx | `▃▁▂▂▂██▄▂▂▃▂▃▂▆▂` | 11.0K | 24.6K | 53.7K |
| speed | `▆█▇▇▇▁▁▃▆▆▅▆▅▆▂▆` | 5.4 t/s | 6.6 t/s | 7.5 t/s |
| wired | `▇▄▄▆▁▂█▂▁▁▂▂▁▁▂▁` | 11.2 GB | 11.4 GB | 12.1 GB |
| swap | `█▁▁▁▁▁▆▁▁▁▁▁▁▁▁▁` | +0.0 GB | +0.0 GB | +0.2 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired | swap |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | Sun 20:12 | T0 | done | 27m38s | 15 | 22.8K  23% | 6.9 | 12.0 GB | +0.2 |
| 02 | Sun 20:40 | T1 | done | 4m52s | 9 | 11.0K  11% | 7.5 | 11.5 GB |  |
| 03 | Sun 20:44 | T2 | done | 12m47s | 14 | 15.7K  15% | 7.1 | 11.5 GB |  |
| 04 | Sun 20:57 | T3 | done | 17m10s | 12 | 16.9K  17% | 7.1 | 11.9 GB |  |
| 05 | Sun 21:14 | T4 | done | 12m22s | 11 | 14.8K  15% | 7.2 | 11.2 GB |  |
| 06 | Sun 21:27 | T5 | continues | 1h51m | 35 (7✗) | 52.7K  53% | 5.4 | 11.3 GB |  |
| 07 | Sun 23:18 | T5 | done | 1h59m | 43 (7✗) | 53.7K  54% | 5.4 | 12.1 GB | +0.2 |
| 08 | Mon 01:18 | T5c | done | 41m04s | 23 (5✗) | 29.0K  29% | 6.1 | 11.3 GB |  |
| 09 | Mon 01:59 | T6 | done | 8m49s | 11 | 16.3K  16% | 7.0 | 11.2 GB |  |
| 10 | Mon 02:08 | T7 | done | 11m25s | 13 | 17.3K  17% | 6.9 | 11.2 GB |  |
| 11 | Mon 02:19 | T8 | done | 19m34s | 22 | 23.7K  24% | 6.5 | 11.3 GB |  |
| 12 | Mon 02:39 | T9 | done | 9m57s | 12 | 17.2K  17% | 6.9 | 11.3 GB |  |
| 13 | Mon 02:49 | T10 | done | 16m35s | 16 | 21.1K  21% | 6.6 | 11.2 GB |  |
| 14 | Mon 03:06 | T11 | done | 14m37s | 12 | 19.5K  19% | 6.8 | 11.2 GB |  |
| 15 | Mon 03:20 | T12 | done | 1h07m | 43 (2✗) | 43.8K  44% | 5.5 | 11.3 GB |  |
| 16 | Mon 04:28 | T13 | done | 12m29s | 11 | 17.5K  17% | 6.9 | 11.2 GB |  |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 16; 16/16 tasks done |
| time | 7.3 h writing, 1.2 h reading prompts, 0 min running tools |
| start-up | 43s per session until the first answer |
| speed | 5.7 tokens/s while writing; by context: 7.0 at 0–16K, 6.3 at 16–24K, 5.6 at 24–32K, 5.0 at 32–40K, 4.6 at 40–48K, 4.2 at 48–64K |
| tokens | 149.4K written, 228.9K read and 5.4M from the cache |
| context | at most 53.7K of 96K; full in 0 sessions |
| thinking | 91% of the text outside tool calls; the reasoning budget cut off 15 of 260 steps, the output limit 0 |
| tool calls | 302, 21 failed |
| memory | wired at most 12.1 GB, available at least 0.7 GB, swap +0.2 GB (at most 1.0 GB), model server 3.0 GB, worst pressure warn |

## Possible access to hidden checks

These tool calls touched the problem's hidden checks, its reference solution or other runs:

- iter-11: `grep` "json_array_init|json_array_add_string|json_object_set_array" in . (output mentions `evals/runs`)

## Files

- changed by the agent: parson.c, parson.h, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
