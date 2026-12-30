# sales-report · glimmer UD-IQ2_XXS · fast

**14 of 25 hidden tests passed after 34 min.** The agent said it was finished.

- run: `2026-12-22-0609-m1pro-16g-sales-report-single-pi-glimmer-fast`, from suite `16g-single-session`
- model: Muse Glimmer 1.5 30B · UD-IQ2_XXS, profile `fast` (48K window, f16 KV cache, effort high)
- mode: one session (`single`), ends at a full context
- problem: `sales-report` v1.0, from source @ `b0abe71`
- versions: bonsai 0.7.1, pi 1.8.0, llama-server 13368 (7b923e60a), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| hidden report checks | **fail** (exit 1) | report checks: 14 passed, 11 failed |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 1 |
| time | 31 min writing, 3 min reading prompts, 0 min running tools |
| start-up | 1m23s per session until the first answer |
| speed | 6.5 tokens/s while writing; by context: 6.6 at 0–16K, 6.4 at 16–24K |
| tokens | 11.9K written, 11.0K read and 159.6K from the cache |
| context | at most 22.9K of 48K |
| thinking | 96% of the text outside tool calls; the reasoning budget cut off 0 of 13 steps, the output limit 0 |
| tool calls | 13, 0 failed |
| memory | wired at most 12.5 GB, available at least 0.7 GB, swap +0.0 GB (at most 0.3 GB), model server 1.4 GB, worst pressure warn |
| power, whole Mac | peak 40 W, average 39 W, 22 Wh |

## Files

- changed by the agent: analysis/generate_report.py, answers.json, report.md
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
