# parson-array-find · bonsai Q2_0 · long

**15 of 15 hidden tests passed after 29 min.** It was interrupted.

- run: `2026-12-07-1348-m1pro-16g-parson-array-find-multi-pi-long`, from suite `harness-16g`
- model: Ternary Bonsai 2.5 27B · Q2_0, profile `long` (96K window, q4_0 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `parson-array-find` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.3.0, pi 1.8.0, Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 362 |
| hidden find tests | pass | find tests: 15 passed, 0 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `█▂▃▁` | 57s | 7m15s | 19m33s |
| peak ctx | `█▃▄▁` | 4.1K | 10.2K | 18.3K |
| speed | `▁▅▅█` | 7.2 t/s | 7.7 t/s | 8.1 t/s |
| wired | `▁▂▂█` | 11.2 GB | 11.4 GB | 11.7 GB |
| swap | `▁▁▁█` | +0.0 GB | +0.0 GB | +0.0 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 13:48 | T0 | done | 19m33s | 16 | 18.3K  18% | 7.2 | 11.2 GB |
| 02 | 14:07 | T1 | done | 3m08s | 9 | 8.6K   8% | 7.8 | 11.3 GB |
| 03 | 14:10 | T2 | done | 5m24s | 11 | 9.9K  10% | 7.6 | 11.2 GB |
| 04 | 14:16 | T3 | interrupted | 57s | 3 | 4.1K   4% | 8.1 | 11.7 GB |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 4; 3/8 tasks done |
| time | 22 min writing, 6 min reading prompts, 0 min running tools |
| start-up | 35s per session until the first answer |
| speed | 7.0 tokens/s while writing; by context: 7.5 at 0–16K, 6.6 at 16–24K |
| tokens | 9.4K written, 22.2K read and 225.4K from the cache |
| context | at most 18.3K of 96K; full in 0 sessions |
| thinking | 82% of the text outside tool calls; the reasoning budget cut off 0 of 27 steps, the output limit 0 |
| tool calls | 39, 0 failed |
| memory | wired at most 11.7 GB, available at least 1.2 GB, swap +0.0 GB (at most 0.9 GB), model server 3.0 GB, worst pressure warn |

## Files

- changed by the agent: parson.c, parson.h
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
