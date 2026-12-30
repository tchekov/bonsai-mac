# sales-report · bonsai PTQ1_0 · fast

**0 of 25 hidden tests passed after 37 min.** It was interrupted.

- run: `2026-12-20-0945-m1pro-16g-sales-report-multi-pi-bonsai-fast`, from suite `16g-repeats`
- model: Ternary Bonsai 2.5 27B · PTQ1_0, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `sales-report` v1.0, from source @ `b0abe71`
- versions: bonsai 0.7.0, pi 1.8.0, llama-server prismml 12368 (cefef7c9d), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| hidden report checks | **fail** (exit 1) | report checks: 0 passed, 25 failed |

## Sessions

| # | started | task | result | time | tools | peak ctx | t/s | wired |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 09:45 | T0 | done | 19m12s | 12 (1✗) | 20.0K  40% | 12.6 | 10.9 GB |
| 02 | 10:04 | T1 | interrupted | 18m08s | 11 (2✗) | 22.5K  45% | 12.0 | 11.1 GB |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 2; 1/10 tasks done |
| time | 30 min writing, 6 min reading prompts, 0 min running tools |
| start-up | 54s per session until the first answer |
| speed | 12.0 tokens/s while writing; by context: 12.4 at 0–16K, 11.7 at 16–24K |
| tokens | 21.6K written, 19.3K read and 237.5K from the cache |
| context | at most 22.5K of 48K; full in 0 sessions |
| thinking | 97% of the text outside tool calls; the reasoning budget cut off 2 of 20 steps, the output limit 0 |
| tool calls | 23, 3 failed |
| memory | wired at most 11.1 GB, available at least 1.5 GB, swap +0.0 GB (at most 0.3 GB), model server 4.1 GB, worst pressure normal |
| power, whole Mac | peak 57 W, average 47 W, 29 Wh |

## Files

- changed by the agent: analysis/clean.py, analysis/test_clean.py
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
