# airtime · qwen-35b UD-IQ2_XXS · fast

**0 of 6 milestones and 23% of the hidden tests in 3.0 h.** It reached its time limit of 3.0 h.

- missing: pages (0 of 28 tests), clashes (58 of 63 tests), specials (37 of 66 tests), import (3 of 36 tests), history (7 of 71 tests), drafts (13 of 65 tests)

> ⚠ The final state doesn't work. Scored instead: the newest copy that does, from 2h30m into the run. `changes.patch` shows the final state.

- run: `2026-12-31-0507-m1pro-16g-airtime-multi-pi-qwen-35b-fast`, from suite `16g-medium`
- model: Qwen4 35B-A3B · UD-IQ2_XXS, profile `fast` (48K window, q4_0 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `airtime` v2.1, from source @ `c0e86d4`
- versions: bonsai 0.9.0, pi 1.11.0, llama-server 13580 (5e6424ef9), Apple M1 Pro · 16 GB, macOS 26.7.3

## Milestones

| milestone | reached | tests |
| --- | --- | --- |
| pages | no | 0/28 |
| clashes | no | 58/63 |
| specials | no | 37/66 |
| import | no | 3/36 |
| history | no | 7/71 |
| drafts | no | 13/65 |

The percentage in the result weighs every milestone the same, and leaves out tests that passed before the agent started.

## What worked before

It gives no points. When it breaks, the result is 0.

| guard | still works | tests |
| --- | --- | --- |
| shows | yes | 39/39 |
| slots | yes | 93/93 |

## Other checks

They don't count towards the result.

| check | result | summary |
| --- | --- | --- |
| parts combined | **fail** (exit 1) | 4 passed, 26 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `▅▃██▂▄▅▅` | 6m45s | 22m29s | 39m37s |
| peak ctx | `▆▁██▁▄▅▅` | 21.2K | 33.4K | 43.7K |
| speed | `▅▂▅▃█▂▁▃` | 18.1 t/s | 18.7 t/s | 19.6 t/s |
| wired | `▆█▃▅▂▁▅▂` | 11.7 GB | 11.7 GB | 11.9 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 05:07 | T0 | done | 22m36s | 22 | 35.7K  72% | 19.0 | 11.8 GB |
| 02 | 05:30 | T1 | done | 10m37s | 13 (1✗) | 21.2K  43% | 18.3 | 11.9 GB |
| 03 | 05:40 | T2 | context full | 39m37s | 31 (1✗) | 43.7K  88% | 18.9 | 11.7 GB |
| 04 | 06:20 | T2 | context full | 37m41s | 36 | 43.2K  87% | 18.6 | 11.8 GB |
| 05 | 06:57 | T2 | done | 6m45s | 9 | 22.0K  44% | 19.6 | 11.7 GB |
| 06 | 07:04 | T3 | done | 14m54s | 19 | 31.8K  64% | 18.2 | 11.7 GB |
| 07 | 07:19 | T4 | done | 22m55s | 24 (1✗) | 34.6K  70% | 18.1 | 11.8 GB |
| 08 | 07:42 | T5 | time limit | 24m49s | 19 (1✗) | 35.3K  71% | 18.6 | 11.7 GB |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 8; 5/20 tasks done |
| time | 2.0 h writing, 60 min reading prompts, 0 min running tools |
| start-up | 1m40s per session until the first answer |
| speed | 19.2 tokens/s while writing; by context: 19.3 at 0–16K, 19.2 at 16–24K, 19.0 at 24–32K, 19.4 at 32–40K, 18.7 at 40–48K |
| tokens | 137.3K written, 306.7K read and 3.4M from the cache |
| context | at most 43.7K of 48K; full in 2 sessions |
| thinking | 96% of the text outside tool calls; the reasoning budget cut off 28 of 152 steps, the output limit 0 |
| tool calls | 173, 4 failed |
| memory | wired at most 11.9 GB, available at least 0.9 GB, swap +0.0 GB (at most 0.3 GB), model server 2.0 GB, worst pressure warn |
| power, whole Mac | peak 34 W, average 28 W, 82 Wh |

## Files

- changed by the agent: lib/plan.js, lib/store.js, package.json, server.js, test/clash.test.js, test/skip.test.js, test/smoke.test.js, test/specials.test.js
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
