# parson-json-pointer · bonsai PTQ1_0 · fast64-ptq1

**44 of 44 hidden tests passed after 4.3 h.** The agent said it was finished.

- run: `2026-12-16-0854-m1pro-16g-parson-json-pointer-multi-pi-fast64-ptq1`, from suite `16g-profile-design`
- model: Ternary Bonsai 2.5 27B · PTQ1_0, profile `fast64-ptq1` (64K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `parson-json-pointer` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.6.0, pi 1.8.0, llama-server prismml 12368 (cefef7c9d), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 443 |
| hidden pointer tests | pass | pointer tests: 44 passed, 0 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `▂▆▂▂█▆` | 11m16s | 42m28s | 1h27m |
| peak ctx | `▂▆▁▂█▆` | 19.3K | 38.1K | 59.6K |
| speed | `█▂█▇▁▂` | 11.1 t/s | 12.1 t/s | 13.2 t/s |
| wired | `▃▂▁▂▂█` | 11.8 GB | 11.9 GB | 12.4 GB |
| swap | `▁▁▁▁▁█` | +0.0 GB | +0.0 GB | +0.1 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 08:54 | T0 | done | 15m45s | 17 | 26.0K  39% | 13.0 | 11.9 GB |
| 02 | 09:10 | T1 | done | 1h00m | 48 (2✗) | 50.7K  77% | 11.4 | 11.9 GB |
| 03 | 10:11 | T2 | done | 11m16s | 15 | 19.3K  29% | 13.2 | 11.8 GB |
| 04 | 10:22 | T3 | done | 17m14s | 19 | 24.8K  37% | 12.7 | 11.8 GB |
| 05 | 10:39 | T4 | context full | 1h27m | 63 (6✗) | 59.6K  90% | 11.1 | 11.8 GB |
| 06 | 12:07 | T4 | done | 1h01m | 37 (5✗) | 48.3K  73% | 11.3 | 12.4 GB |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 6; 5/5 tasks done |
| time | 2.8 h writing, 1.4 h reading prompts, 0 min running tools |
| start-up | 37s per session until the first answer |
| speed | 11.2 tokens/s while writing; by context: 13.4 at 0–16K, 12.4 at 16–24K, 11.6 at 24–32K, 10.8 at 32–40K, 10.2 at 40–48K, 9.6 at 48–64K |
| tokens | 113.3K written, 233.4K read and 4.7M from the cache |
| context | at most 59.6K of 64K; full in 1 session |
| thinking | 94% of the text outside tool calls; the reasoning budget cut off 13 of 176 steps, the output limit 0 |
| tool calls | 199, 13 failed |
| memory | wired at most 12.4 GB, available at least 0.7 GB, swap +0.1 GB (at most 0.5 GB), model server 5.3 GB, worst pressure warn |

## Files

- changed by the agent: parson.c, parson.h, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
