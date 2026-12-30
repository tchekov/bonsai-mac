# parson-json-patch · bonsai Q2_0 · fast

**Failed: make test, hidden patch tests after 6.0 h.** It failed: no progress in the plan, journal or files for two sessions.

- run: `2026-12-13-2327-m1pro-16g-parson-json-patch-multi-pi-fast`
- model: Ternary Bonsai 2.5 27B · Q2_0, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `parson-json-patch` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.6.0, pi 1.8.0, Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | **fail** (exit 1) | make: *** [test] Error 1 |
| hidden patch tests | **fail** (exit 134) | FAIL: add: whole document |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `▃█▂▂██▇` | 11m30s | 51m40s | 1h22m |
| peak ctx | `▃█▄▁███` | 16.9K | 34.9K | 43.6K |
| speed | `▆▁▄█▂▁▁` | 7.7 t/s | 8.0 t/s | 8.5 t/s |
| wired | `█▅▁▁▆▂▆` | 12.6 GB | 12.7 GB | 12.8 GB |
| swap | `▃█▁▁▁▁▅` | +0.0 GB | +0.0 GB | +0.1 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired | swap |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | Sun 23:27 | T0 | done | 25m50s | 16 | 26.2K  53% | 8.2 | 12.8 GB |  |
| 02 | Sun 23:53 | T1 | context full | 1h22m | 51 (3✗) | 43.1K  87% | 7.7 | 12.7 GB | +0.1 |
| 03 | Mon 01:15 | T1 | done | 11m30s | 12 | 27.7K  56% | 8.0 | 12.6 GB |  |
| 04 | Mon 01:27 | T2 | done | 11m37s | 13 | 16.9K  34% | 8.5 | 12.7 GB |  |
| 05 | Mon 01:39 | T3 | context full | 1h17m | 32 | 43.2K  87% | 7.8 | 12.7 GB |  |
| 06 | Mon 02:56 | T3 | context full | 1h17m | 43 (2✗) | 43.6K  88% | 7.7 | 12.7 GB |  |
| 07 | Mon 04:14 | T3 | context full | 1h14m | 48 (3✗) | 43.5K  88% | 7.7 | 12.7 GB |  |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 7; 3/8 tasks done |
| time | 4.8 h writing, 1.2 h reading prompts, 0 min running tools |
| start-up | 34s per session until the first answer |
| speed | 7.7 tokens/s while writing; by context: 8.5 at 0–16K, 8.1 at 16–24K, 7.7 at 24–32K, 7.4 at 32–40K, 7.2 at 40–48K |
| tokens | 131.7K written, 241.2K read and 4.0M from the cache |
| context | at most 43.6K of 48K; full in 4 sessions |
| thinking | 96% of the text outside tool calls; the reasoning budget cut off 23 of 170 steps, the output limit 0 |
| tool calls | 215, 8 failed |
| memory | wired at most 12.8 GB, available at least 0.6 GB, swap +0.1 GB (at most 0.8 GB), model server 4.3 GB, worst pressure warn |

## Files

- changed by the agent: parson.c, parson.h, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
