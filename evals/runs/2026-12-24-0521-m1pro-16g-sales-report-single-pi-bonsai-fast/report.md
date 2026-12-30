# sales-report · bonsai PTQ1_0 · fast

**25 of 25 hidden tests passed after 36 min.** The agent said it was finished.

- run: `2026-12-24-0521-m1pro-16g-sales-report-single-pi-bonsai-fast`, from suite `16g-probes`
- model: Ternary Bonsai 2.5 27B · PTQ1_0, profile `fast` (48K window, f16 KV cache, effort high)
- mode: one session (`single`), ends at a full context
- problem: `sales-report` v2.0, from source @ `b0abe71`
- versions: bonsai 0.8.0, pi 1.11.0, llama-server prismml 12368 (cefef7c9d), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| hidden report checks | pass | report checks: 25 passed, 0 failed |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 1 |
| time | 31 min writing, 5 min reading prompts, 0 min running tools |
| start-up | 26s per session until the first answer |
| speed | 12.0 tokens/s while writing; by context: 13.9 at 0–16K, 12.6 at 16–24K, 11.4 at 24–32K, 10.8 at 32–40K |
| tokens | 22.5K written, 13.7K read and 387.4K from the cache |
| context | at most 38.4K of 48K |
| thinking | 93% of the text outside tool calls; the reasoning budget cut off 3 of 20 steps, the output limit 0 |
| tool calls | 20, 2 failed |
| memory | wired at most 10.4 GB, available at least 1.9 GB, swap +0.0 GB (at most 0.0 GB), model server 4.3 GB, worst pressure normal |
| power, whole Mac | peak 44 W, average 42 W, 25 Wh |

## Files

- changed by the agent: analysis/analyze.py, answers.json, report.md
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
