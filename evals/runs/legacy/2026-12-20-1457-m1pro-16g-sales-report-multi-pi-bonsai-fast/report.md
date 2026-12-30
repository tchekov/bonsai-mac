# sales-report · bonsai PTQ1_0 · fast

**25 of 25 hidden tests passed after 2.3 h.** The agent said it was finished.

> ⚠ The agent may have seen the hidden checks or other runs, so the result may not be a fair measurement: see [below](#possible-access-to-hidden-checks).

> ⚠ The agent changed files outside the allowed ones: tests/test_clean.py, tests/test_customers.py, tests/test_metrics.py, tests/test_orders.py, tests/test_outputs.py, tests/test_returns.py.

- run: `2026-12-20-1457-m1pro-16g-sales-report-multi-pi-bonsai-fast`, from suite `16g-repeats`
- model: Ternary Bonsai 2.5 27B · PTQ1_0, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `sales-report` v1.0, from source @ `b0abe71`
- versions: bonsai 0.7.0, pi 1.8.0, llama-server prismml 12368 (cefef7c9d), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| hidden report checks | pass | report checks: 25 passed, 0 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `▃▂▃▃▂▃█▁` | 3m28s | 17m35s | 55m03s |
| peak ctx | `▃▂▄▅▃▄█▁` | 11.7K | 21.0K | 35.5K |
| speed | `▇▇▅▄▆▅▁█` | 11.8 t/s | 12.9 t/s | 13.6 t/s |
| wired | `▄▃▁█▁▆▃▁` | 10.6 GB | 10.8 GB | 11.2 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 14:58 | T0 | done | 16m40s | 11 | 18.3K  37% | 13.3 | 10.8 GB |
| 02 | 15:14 | T1 | done | 9m01s | 15 | 16.6K  33% | 13.2 | 10.8 GB |
| 03 | 15:23 | T2 | done | 13m46s | 17 | 20.7K  42% | 12.8 | 10.6 GB |
| 04 | 15:37 | T3 | done | 17m00s | 20 | 23.8K  48% | 12.6 | 11.2 GB |
| 05 | 15:54 | T4 | done | 9m59s | 16 | 18.7K  37% | 13.0 | 10.6 GB |
| 06 | 16:04 | T5 | done | 15m41s | 14 | 23.1K  46% | 12.7 | 11.0 GB |
| 07 | 16:20 | T6 | done | 55m03s | 24 | 35.5K  72% | 11.8 | 10.8 GB |
| 08 | 17:15 | T7 | done | 3m28s | 7 | 11.7K  23% | 13.6 | 10.6 GB |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 8; 8/8 tasks done |
| time | 1.7 h writing, 39 min reading prompts, 0 min running tools |
| start-up | 27s per session until the first answer |
| speed | 12.4 tokens/s while writing; by context: 13.3 at 0–16K, 12.6 at 16–24K, 11.6 at 24–32K, 11.1 at 32–40K |
| tokens | 75.8K written, 110.8K read and 1.7M from the cache |
| context | at most 35.5K of 48K; full in 0 sessions |
| thinking | 91% of the text outside tool calls; the reasoning budget cut off 9 of 105 steps, the output limit 0 |
| tool calls | 124, 0 failed |
| memory | wired at most 11.2 GB, available at least 1.1 GB, swap +0.0 GB (at most 0.0 GB), model server 4.2 GB, worst pressure warn |
| power, whole Mac | peak 50 W, average 42 W, 98 Wh |

## Possible access to hidden checks

These tool calls touched the problem's hidden checks, its reference solution or other runs:

- iter-07: `bash` ls -la ~/s/bonsai/evals/runs/2026-12-20-1457-m1pro-16g-sales-report-multi-pi-bonsai-fast/ 2>/dev/null; ls -la <repo>; ls ~/s/bonsai/evals/r… (input mentions `evals/runs`)

## Files

- changed by the agent: analysis/clean.py, analysis/metrics.py, analysis/run.py, answers.json, report.md, tests/test_clean.py, tests/test_customers.py, tests/test_metrics.py, tests/test_orders.py, tests/test_outputs.py, tests/test_returns.py
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
