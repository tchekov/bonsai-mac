# sales-report · bonsai PTQ1_0 · fast

**25 of 25 hidden tests passed after 26 min.** The agent said it was finished.

- run: `2026-12-17-0500-m1pro-16g-sales-report-single-pi-bonsai-fast`, from suite `16g-single-session`
- model: Ternary Bonsai 2.5 27B · PTQ1_0, profile `fast` (48K window, f16 KV cache, effort high)
- mode: one session (`single`), ends at a full context
- problem: `sales-report` v1.0, from source @ `b0abe71`
- versions: bonsai 0.6.0, pi 1.8.0, llama-server prismml 12368 (cefef7c9d), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| hidden report checks | pass | report checks: 25 passed, 0 failed |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 1 |
| time | 20 min writing, 5 min reading prompts, 0 min running tools |
| start-up | 1m07s per session until the first answer |
| speed | 12.8 tokens/s while writing; by context: 13.7 at 0–16K, 12.4 at 16–24K, 11.8 at 24–32K |
| tokens | 15.5K written, 15.5K read and 209.8K from the cache |
| context | at most 26.3K of 48K |
| thinking | 86% of the text outside tool calls; the reasoning budget cut off 1 of 16 steps, the output limit 0 |
| tool calls | 16, 3 failed |
| memory | wired at most 10.9 GB, available at least 1.4 GB, swap +0.0 GB (at most 0.2 GB), model server 4.3 GB, worst pressure normal |

## Files

- changed by the agent: analysis/analyze.py, answers.json, report.md
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
