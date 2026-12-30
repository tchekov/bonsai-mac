# sales-report · qwen-35b UD-IQ2_XXS · fast

**25 of 25 hidden tests passed after 20 min.** It was stopped: the context is nearly full (43.5K).

- run: `2026-12-21-0132-m1pro-16g-sales-report-single-pi-qwen-35b-fast`, from suite `16g-repeats`
- model: Qwen4 35B-A3B · UD-IQ2_XXS, profile `fast` (48K window, f16 KV cache, effort high)
- mode: one session (`single`), ends at a full context
- problem: `sales-report` v1.0, from source @ `b0abe71`
- versions: bonsai 0.7.1, pi 1.8.0, llama-server 13368 (7b923e60a), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| hidden report checks | pass | report checks: 25 passed, 0 failed |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 1, 1 failed |
| time | 17 min writing, 3 min reading prompts, 0 min running tools |
| start-up | 41s per session until the first answer |
| speed | 19.9 tokens/s while writing; by context: 20.2 at 0–16K, 19.2 at 24–32K, 19.5 at 32–40K, 20.5 at 40–48K |
| tokens | 20.7K written, 23.1K read and 498.9K from the cache |
| context | at most 43.5K of 48K |
| thinking | 95% of the text outside tool calls; the reasoning budget cut off 0 of 25 steps, the output limit 0 |
| tool calls | 25, 4 failed |
| memory | wired at most 11.7 GB, available at least 1.0 GB, swap +0.0 GB (at most 0.1 GB), model server 1.9 GB, worst pressure warn |
| power, whole Mac | peak 36 W, average 33 W, 11 Wh |

## Files

- changed by the agent: analysis/report.py, answers.json, report.md
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
