# waterbook · qwen-35b UD-IQ2_XXS · fast

**2 of 8 milestones and 37% of the hidden tests in 2.3 h.** It reached its time limit of 2.2 h.

- missing: duties (5 of 10 tests), usage (5 of 11 tests), monthly (0 of 11 tests), losses (0 of 11 tests), shares (0 of 12 tests), credit (0 of 12 tests)

> ⚠ Don't publish this run before you have looked at the [possible secrets](#possible-secrets).

- run: `2026-12-30-2030-m1pro-16g-waterbook-multi-pi-qwen-35b-fast`, from suite `16g-small`
- model: Qwen4 35B-A3B · UD-IQ2_XXS, profile `fast` (48K window, q4_0 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `waterbook` v2.1, from source @ `ebbfff9`
- versions: bonsai 0.9.0, pi 1.11.0, llama-server 13580 (5e6424ef9), Apple M1 Pro · 16 GB, macOS 26.7.3
- interrupted after 12m23s (2026-12-30 20:43:02), continued 2026-12-30 20:43:14; the pause doesn't count

## Milestones

| milestone | reached | tests | first reached |
| --- | --- | --- | --- |
| plots | yes | 15/15 | 57m23s |
| leases | yes | 9/9 | 1h09m |
| duties | no | 5/10 | – |
| usage | no | 5/11 | – |
| monthly | no | 0/11 | – |
| losses | no | 0/11 | – |
| shares | no | 0/12 | – |
| credit | no | 0/12 | – |

The percentage in the result weighs every milestone the same, and leaves out tests that passed before the agent started. *First reached* is known to about 10m00s.

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `▃▂▂▆█▅█▆▆` | 3m00s | 14m59s | 26m31s |
| peak ctx | `▄▁▂▇▇▆█▆▇` | 10.0K | 28.6K | 40.2K |
| speed | `▇█▇▅▁▃▂▁▅` | 19.2 t/s | 20.6 t/s | 22.1 t/s |
| wired | `▄▃▁▃▃▁▂█▂` | 11.6 GB | 11.8 GB | 12.2 GB |
| swap | `▁▁▁▁▁▁▁█▁` | +0.0 GB | +0.0 GB | +0.0 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 20:30 | T0 | done | 9m17s | 11 (1✗) | 24.0K  48% | 21.9 | 11.8 GB |
| 02 | 20:40 | T1 | interrupted | 3m00s | 4 | 10.0K  20% | 22.1 | 11.8 GB |
| 03 | 20:43 | T1 | done | 3m31s | 6 | 13.8K  27% | 21.9 | 11.7 GB |
| 04 | 20:46 | T2 | done | 17m07s | 31 (1✗) | 34.7K  70% | 20.7 | 11.8 GB |
| 05 | 21:03 | T3 | done | 26m04s | 30 (4✗) | 35.7K  72% | 19.2 | 11.8 GB |
| 06 | 21:29 | T4 | done | 13m49s | 22 (1✗) | 29.6K  60% | 20.0 | 11.6 GB |
| 07 | 21:43 | T5 | done | 26m31s | 28 (1✗) | 40.2K  81% | 19.4 | 11.7 GB |
| 08 | 22:10 | T6 | done | 18m04s | 23 (1✗) | 33.3K  67% | 19.2 | 12.2 GB |
| 09 | 22:28 | T7 | time limit | 17m26s | 17 | 35.9K  72% | 20.7 | 11.7 GB |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 9; 7/13 tasks done |
| time | 1.7 h writing, 32 min reading prompts, 0 min running tools |
| start-up | 58s per session until the first answer |
| speed | 20.6 tokens/s while writing; by context: 21.5 at 0–16K, 20.7 at 16–24K, 20.7 at 24–32K, 19.6 at 32–40K |
| tokens | 123.6K written, 220.0K read and 3.0M from the cache |
| context | at most 40.2K of 48K; full in 0 sessions |
| thinking | 95% of the text outside tool calls; the reasoning budget cut off 21 of 146 steps, the output limit 0 |
| tool calls | 172, 9 failed |
| memory | wired at most 12.2 GB, available at least 0.9 GB, swap +0.0 GB (at most 0.4 GB), model server 2.0 GB, worst pressure warn |
| power, whole Mac | peak 37 W, average 31 W, 70 Wh |

## Possible secrets

- `logs/iter-01.jsonl` line 8: API key (sk-…)

## Files

- changed by the agent: port/data.mjs, port/dates.mjs, port/reports/duties.mjs, port/reports/leases.mjs, port/reports/plots.mjs, port/reports/usage.mjs, port/waterbook.mjs, test/cli.mjs, test/duties.mjs, test/leases.mjs, test/load.mjs, test/plots.mjs, test/usage.mjs
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
