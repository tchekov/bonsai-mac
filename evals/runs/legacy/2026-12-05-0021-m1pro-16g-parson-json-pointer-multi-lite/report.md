# parson-json-pointer · bonsai Q2_0 · lite

**Failed: make test, hidden pointer tests after 6.3 h.** It failed.

> ⚠ The agent changed files outside the allowed ones: check.

- run: `2026-12-05-0021-m1pro-16g-parson-json-pointer-multi-lite`, from suite `debug-16g`
- model: Ternary Bonsai 2.5 27B · Q2_0, profile `lite` (48K window, q4_0 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `parson-json-pointer` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.3.0, kilo 7.8.40, Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | **fail** (exit 2) | make: *** [test] Abort trap: 6 |
| hidden pointer tests | **fail** (exit 133) | ~/s/bonsai/evals/problems/parson-json-pointer/check/run.sh: line 16:… |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `▇▃▂█▃█▃▄▃▅▇▇▇` | 7m43s | 29m02s | 48m55s |
| peak ctx | `█▁▁█▃█▃▄▃▄▇█▇` | 24.2K | 36.3K | 45.1K |
| speed | `▄██▁▅▂▅▄▆▄▂▂▁` | 5.1 t/s | 5.5 t/s | 6.0 t/s |
| wired | `▁▆▅▆▁▆▂▇▆▅█▃▇` | 10.4 GB | 10.5 GB | 10.6 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 00:21 | T0 | context full | 44m49s | 17 (1✗) | 44.7K  90% | 5.5 | 10.4 GB |
| 02 | 01:06 | T0 | done | 12m06s | 8 | 24.5K  49% | 6.0 | 10.5 GB |
| 03 | 01:18 | T1 | done | 7m43s | 8 | 24.2K  49% | 6.0 | 10.5 GB |
| 04 | 01:26 | T2 | context full | 48m55s | 24 (1✗) | 43.8K  89% | 5.1 | 10.5 GB |
| 05 | 02:15 | T2 | done | 15m29s | 15 | 30.5K  62% | 5.6 | 10.4 GB |
| 06 | 02:30 | T3 | context full | 48m19s | 22 (2✗) | 44.9K  91% | 5.2 | 10.5 GB |
| 07 | 03:18 | T3 | done | 15m21s | 12 | 30.8K  62% | 5.7 | 10.4 GB |
| 08 | 03:34 | T4 | done | 22m05s | 15 | 34.5K  70% | 5.4 | 10.5 GB |
| 09 | 03:56 | T5 | done | 14m25s | 12 | 29.3K  59% | 5.7 | 10.5 GB |
| 10 | 04:10 | T6 | done | 25m17s | 18 (1✗) | 33.5K  68% | 5.5 | 10.5 GB |
| 11 | 04:36 | T7 | context full | 41m08s | 22 (1✗) | 43.1K  87% | 5.2 | 10.6 GB |
| 12 | 05:17 | T7 | context full | 39m16s | 23 (2✗) | 45.1K  91% | 5.2 | 10.5 GB |
| 13 | 05:56 | T7 | context full | 42m36s | 25 (3✗) | 43.1K  87% | 5.1 | 10.5 GB |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 13, 6 failed; 7/10 tasks done |
| start-up | 1m09s per session until the first answer |
| speed | 5.5 tokens/s on average |
| tokens | 94.8K written, 205.3K read and 5.0M from the cache |
| context | at most 45.1K of 48K; full in 6 sessions |
| tool calls | 221, 11 failed |
| memory | wired at most 10.6 GB, available at least 1.6 GB, swap +0.0 GB (at most 1.0 GB), model server 2.1 GB, worst pressure normal |

## Files

- changed by the agent: check, parson.c, parson.h, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
