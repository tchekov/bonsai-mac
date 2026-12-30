# waterbook · bonsai PTQ1_0 · fast

**3 of 8 milestones in 16.0 h.** It reached its time limit of 16.0 h.

- missing: usage (7 of 11 tests), monthly (0 of 11 tests), losses (0 of 11 tests), shares (0 of 12 tests), credit (0 of 12 tests)
- after the first 3 hours: 1 of 8

> ⚠ The agent may have seen the hidden checks or other runs, so the result may not be a fair measurement: see [below](#possible-access-to-hidden-checks).

- run: `2026-12-24-2231-m1pro-16g-waterbook-multi-pi-bonsai-fast`, from suite `16g-jobs`
- model: Ternary Bonsai 2.5 27B · PTQ1_0, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `waterbook` v2.0, from source @ `ebbfff9`
- versions: bonsai 0.8.0, pi 1.11.0, llama-server prismml 12368 (cefef7c9d), Apple M1 Pro · 16 GB, macOS 26.7.3

## Milestones

| milestone | reached | tests | first reached |
| --- | --- | --- | --- |
| plots | yes | 15/15 | 2h00m |
| leases | yes | 9/9 | 3h00m |
| duties | yes | 10/10 | 11h51m |
| usage | no | 7/11 | – |
| monthly | no | 0/11 | – |
| losses | no | 0/11 | – |
| shares | no | 0/12 | – |
| credit | no | 0/12 | – |

Only a complete milestone counts; *tests* shows how close the others came. *First reached* is known to about 20m01s.

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `▃▅▇▂▇▄▃▇▅▅█▆▆▇▄▃▃▆▃▄▅▃` | 9m05s | 43m37s | 1h18m |
| peak ctx | `▃▅▇▁▅▇▃██▅██▇█▅▄██▅▅▅▄` | 19.3K | 37.1K | 45.5K |
| speed | `▇▁▁█▃▄▆▂▃▅▃▂▂▁▅▅▇▃▅▄▃▇` | 11.5 t/s | 12.1 t/s | 13.0 t/s |
| wired | `▇▇▅▁▄▅▂▆██▂▃▅▅▅▂▂▅▁▃▅▁` | 10.2 GB | 10.4 GB | 10.5 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | Thu 22:31 | T0 | done | 21m33s | 9 | 26.0K  52% | 12.8 | 10.5 GB |
| 02 | Thu 22:53 | T1 | done | 40m27s | 25 | 34.6K  70% | 11.5 | 10.4 GB |
| 03 | Thu 23:33 | T2 | context full | 1h03m | 42 (2✗) | 43.3K  88% | 11.6 | 10.4 GB |
| 04 | Fri 00:37 | T2 | done | 9m05s | 17 (1✗) | 19.3K  39% | 13.0 | 10.3 GB |
| 05 | Fri 00:46 | T3 | hung | 1h04m | 30 (1✗) | 35.9K  73% | 12.0 | 10.4 GB |
| 06 | Fri 01:50 | T3 | context full | 32m44s | 11 | 43.1K  87% | 12.2 | 10.4 GB |
| 07 | Fri 02:23 | T3 | done | 20m57s | 19 (1✗) | 27.6K  56% | 12.5 | 10.3 GB |
| 08 | Fri 02:44 | T4 | context full | 1h10m | 33 (7✗) | 43.9K  89% | 11.8 | 10.4 GB |
| 09 | Fri 03:55 | T4 | context full | 48m28s | 18 (1✗) | 45.0K  91% | 11.8 | 10.5 GB |
| 10 | Fri 04:43 | T4 | done | 48m37s | 31 (1✗) | 36.1K  73% | 12.3 | 10.5 GB |
| 11 | Fri 05:32 | T4b | context full | 1h18m | 34 (2✗) | 44.7K  91% | 11.8 | 10.3 GB |
| 12 | Fri 06:51 | T4b | context full | 52m20s | 22 (3✗) | 44.4K  90% | 11.6 | 10.3 GB |
| 13 | Fri 07:43 | T4b | done | 59m40s | 33 (4✗) | 40.5K  82% | 11.7 | 10.4 GB |
| 14 | Fri 08:43 | T4bb | context full | 1h07m | 41 (2✗) | 45.5K  92% | 11.5 | 10.4 GB |
| 15 | Fri 09:50 | T4bb | done | 37m23s | 23 | 35.0K  71% | 12.4 | 10.4 GB |
| 16 | Fri 10:28 | T4c | done | 27m41s | 22 | 29.0K  58% | 12.4 | 10.3 GB |
| 17 | Fri 10:55 | T5 | context full | 28m09s | 17 | 44.5K  90% | 12.8 | 10.3 GB |
| 18 | Fri 11:23 | T5 | context full | 1h00m | 38 (4✗) | 44.3K  90% | 11.8 | 10.4 GB |
| 19 | Fri 12:24 | T5 | done | 23m31s | 23 | 33.8K  68% | 12.3 | 10.2 GB |
| 20 | Fri 12:47 | T5b | done | 36m31s | 28 (4✗) | 35.2K  71% | 12.1 | 10.3 GB |
| 21 | Fri 13:24 | T5c | done | 48m42s | 23 (2✗) | 35.7K  72% | 11.9 | 10.4 GB |
| 22 | Fri 14:12 | T6 | time limit | 18m50s | 11 | 29.6K  60% | 12.9 | 10.2 GB |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 22; 11/16 tasks done |
| time | 11.0 h writing, 4.8 h reading prompts, 0 min running tools |
| start-up | 1m11s per session until the first answer |
| speed | 11.6 tokens/s while writing; by context: 13.5 at 0–16K, 12.4 at 16–24K, 11.6 at 24–32K, 10.9 at 32–40K, 10.2 at 40–48K |
| tokens | 459.2K written, 799.5K read and 9.1M from the cache |
| context | at most 45.5K of 48K; full in 9 sessions |
| thinking | 96% of the text outside tool calls; the reasoning budget cut off 108 of 426 steps, the output limit 0 |
| tool calls | 550, 35 failed |
| memory | wired at most 10.5 GB, available at least 1.6 GB, swap +0.0 GB (at most 0.2 GB), model server 4.3 GB, worst pressure warn |
| power, whole Mac | peak 47 W, average 40 W, 637 Wh |

## Possible access to hidden checks

These tool calls touched the problem's hidden checks, its reference solution or other runs:

- iter-06: `bash` cd <repo> && grep -n 'command' .bonsai/harness/pi/sessions/2026-12-25T00-50-56-172Z_bonsai-20261225-015055-64565-06.jsonl 2>/dev/null | tai… (output mentions `evals/runs`)

## Files

- changed by the agent: port/load.mjs, port/reports/duties.mjs, port/reports/leases.mjs, port/reports/plots.mjs, port/reports/usage.mjs, port/tests/test-load.mjs, port/tests/test-reports.mjs, port/views.mjs, port/waterbook.mjs
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
