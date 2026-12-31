# waterbook · glimmer UD-IQ2_XXS · fast

**4 of 8 milestones and 50% of the hidden tests in 2.3 h.** It reached its time limit of 2.2 h.

- missing: monthly (0 of 11 tests), losses (0 of 11 tests), shares (0 of 12 tests), credit (0 of 12 tests)

- run: `2026-12-30-2247-m1pro-16g-waterbook-multi-pi-glimmer-fast`, from suite `16g-small`
- model: Muse Glimmer 1.5 30B · UD-IQ2_XXS, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `waterbook` v2.1, from source @ `ebbfff9`
- versions: bonsai 0.9.0, pi 1.11.0, llama-server 13580 (5e6424ef9), Apple M1 Pro · 16 GB, macOS 26.7.3

## Milestones

| milestone | reached | tests | first reached |
| --- | --- | --- | --- |
| plots | yes | 15/15 | 54m00s |
| leases | yes | 9/9 | 1h09m |
| duties | yes | 10/10 | 1h36m |
| usage | yes | 11/11 | 1h51m |
| monthly | no | 0/11 | – |
| losses | no | 0/11 | – |
| shares | no | 0/12 | – |
| credit | no | 0/12 | – |

The percentage in the result weighs every milestone the same, and leaves out tests that passed before the agent started. *First reached* is known to about 10m00s.

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `██▄█▅▇` | 12m14s | 22m29s | 28m06s |
| peak ctx | `█▆▁▅▂▅` | 14.8K | 21.3K | 27.7K |
| speed | `▅▁█▄▆▄` | 6.4 t/s | 6.5 t/s | 6.6 t/s |
| wired | `▁█▆▇▆▆` | 12.3 GB | 12.4 GB | 12.5 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | Wed 22:47 | T0 | done | 27m25s | 11 | 27.7K  56% | 6.5 | 12.3 GB |
| 02 | Wed 23:14 | T1 | done | 28m00s | 23 (1✗) | 24.4K  49% | 6.4 | 12.5 GB |
| 03 | Wed 23:42 | T2 | done | 12m14s | 13 | 14.8K  30% | 6.6 | 12.4 GB |
| 04 | Wed 23:54 | T3 | done | 28m06s | 17 | 22.0K  44% | 6.5 | 12.5 GB |
| 05 | Thu 00:22 | T4 | done | 14m44s | 17 | 16.9K  34% | 6.5 | 12.4 GB |
| 06 | Thu 00:37 | T5 | time limit | 24m27s | 13 | 22.1K  44% | 6.5 | 12.4 GB |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 6; 5/11 tasks done |
| time | 1.7 h writing, 31 min reading prompts, 0 min running tools |
| start-up | 2m32s per session until the first answer |
| speed | 6.3 tokens/s while writing; by context: 6.4 at 0–16K, 6.3 at 16–24K, 6.2 at 24–32K |
| tokens | 39.1K written, 101.6K read and 963.5K from the cache |
| context | at most 27.7K of 48K; full in 0 sessions |
| thinking | 96% of the text outside tool calls; the reasoning budget cut off 4 of 69 steps, the output limit 0 |
| tool calls | 94, 1 failed |
| memory | wired at most 12.5 GB, available at least 0.7 GB, swap +0.0 GB (at most 0.3 GB), model server 1.4 GB, worst pressure warn |
| power, whole Mac | peak 42 W, average 40 W, 90 Wh |

## Files

- changed by the agent: port/lib/io.mjs, port/lib/load.mjs, port/lib/sql.mjs, port/lib/views.mjs, port/reports/duties.mjs, port/reports/index.mjs, port/reports/leases.mjs, port/reports/monthly.mjs, port/reports/plots.mjs, port/reports/usage.mjs, port/waterbook.mjs, tests/compare.mjs
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
