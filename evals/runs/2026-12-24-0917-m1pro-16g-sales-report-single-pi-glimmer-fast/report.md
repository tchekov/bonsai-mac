# sales-report · glimmer UD-IQ2_XXS · fast

**14 of 25 hidden tests passed after 26 min.** The agent said it was finished.

- run: `2026-12-24-0917-m1pro-16g-sales-report-single-pi-glimmer-fast`, from suite `16g-probes`
- model: Muse Glimmer 1.5 30B · UD-IQ2_XXS, profile `fast` (48K window, f16 KV cache, effort high)
- mode: one session (`single`), ends at a full context
- problem: `sales-report` v2.0, from source @ `b0abe71`
- versions: bonsai 0.8.0, pi 1.11.0, llama-server 13368 (7b923e60a), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| hidden report checks | **fail** (exit 1) | report checks: 14 passed, 11 failed |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 1 |
| time | 22 min writing, 3 min reading prompts, 0 min running tools |
| start-up | 1m18s per session until the first answer |
| speed | 6.5 tokens/s while writing; by context: 6.6 at 0–16K, 6.4 at 16–24K |
| tokens | 8.8K written, 10.3K read and 166.9K from the cache |
| context | at most 19.0K of 48K |
| thinking | 91% of the text outside tool calls; the reasoning budget cut off 0 of 15 steps, the output limit 0 |
| tool calls | 15, 0 failed |
| memory | wired at most 12.6 GB, available at least 0.7 GB, swap +0.0 GB (at most 0.0 GB), model server 1.4 GB, worst pressure warn |
| power, whole Mac | peak 44 W, average 40 W, 17 Wh |

## Files

- changed by the agent: analysis/analyze.py, analysis/make_report.py, answers.json, report.md
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
