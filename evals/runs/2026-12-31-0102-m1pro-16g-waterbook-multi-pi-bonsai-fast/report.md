# waterbook · bonsai PTQ1_0 · fast

**0 of 8 milestones and 2% of the hidden tests in 2.3 h.** It reached its time limit of 2.2 h.

- missing: plots (3 of 15 tests), leases (0 of 9 tests), duties (0 of 10 tests), usage (0 of 11 tests), monthly (0 of 11 tests), losses (0 of 11 tests), shares (0 of 12 tests), credit (0 of 12 tests)

> ⚠ The final state doesn't work, nor does any copy made during the run. Scored: the final state.

- run: `2026-12-31-0102-m1pro-16g-waterbook-multi-pi-bonsai-fast`, from suite `16g-small`
- model: Ternary Bonsai 2.5 27B · PTQ1_0, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `waterbook` v2.1, from source @ `ebbfff9`
- versions: bonsai 0.9.0, pi 1.11.0, llama-server prismml 12368 (cefef7c9d), Apple M1 Pro · 16 GB, macOS 26.7.3

## Milestones

| milestone | reached | tests |
| --- | --- | --- |
| plots | no | 3/15 |
| leases | no | 0/9 |
| duties | no | 0/10 |
| usage | no | 0/11 |
| monthly | no | 0/11 |
| losses | no | 0/11 |
| shares | no | 0/12 |
| credit | no | 0/12 |

The percentage in the result weighs every milestone the same, and leaves out tests that passed before the agent started.

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `▆█▂` | 12m05s | 44m59s | 1h10m |
| peak ctx | `▆█▁` | 22.5K | 34.1K | 43.6K |
| speed | `▃▁█` | 11.7 t/s | 12.1 t/s | 12.7 t/s |
| wired | `█▁▄` | 10.6 GB | 10.6 GB | 10.7 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 01:03 | T0 | done | 52m29s | 32 (1✗) | 36.2K  73% | 11.9 | 10.7 GB |
| 02 | 01:55 | T1 | context full | 1h10m | 42 (2✗) | 43.6K  88% | 11.7 | 10.6 GB |
| 03 | 03:05 | T1 | time limit | 12m05s | 22 (1✗) | 22.5K  45% | 12.7 | 10.6 GB |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 3; 1/11 tasks done |
| time | 1.7 h writing, 35 min reading prompts, 0 min running tools |
| start-up | 1m34s per session until the first answer |
| speed | 11.5 tokens/s while writing; by context: 13.2 at 0–16K, 12.3 at 16–24K, 11.5 at 24–32K, 10.8 at 32–40K, 10.2 at 40–48K |
| tokens | 68.7K written, 98.8K read and 1.3M from the cache |
| context | at most 43.6K of 48K; full in 1 session |
| thinking | 97% of the text outside tool calls; the reasoning budget cut off 15 of 60 steps, the output limit 0 |
| tool calls | 96, 4 failed |
| memory | wired at most 10.7 GB, available at least 1.5 GB, swap +0.0 GB (at most 0.3 GB), model server 4.3 GB, worst pressure normal |
| power, whole Mac | peak 45 W, average 42 W, 93 Wh |

## Files

- changed by the agent: port/helpers.mjs, port/load.mjs, port/test/entry.test.mjs, port/waterbook.mjs
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
