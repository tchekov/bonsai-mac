# sales-report · qwen-35b UD-IQ2_XXS · fast

**14 of 25 hidden tests passed after 21 min.** The agent said it was finished.

- run: `2026-12-17-0642-m1pro-16g-sales-report-single-pi-qwen-35b-fast`, from suite `16g-single-session`
- model: Qwen4 35B-A3B · UD-IQ2_XXS, profile `fast` (48K window, f16 KV cache, effort high)
- mode: one session (`single`), ends at a full context
- problem: `sales-report` v1.0, from source @ `b0abe71`
- versions: bonsai 0.6.0, pi 1.8.0, llama-server 13368 (7b923e60a), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| hidden report checks | **fail** (exit 1) | report checks: 14 passed, 11 failed |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 1 |
| time | 17 min writing, 3 min reading prompts, 0 min running tools |
| start-up | 45s per session until the first answer |
| speed | 17.3 tokens/s while writing; by context: 18.1 at 0–16K, 17.5 at 16–24K, 15.8 at 24–32K |
| tokens | 18.0K written, 15.1K read and 325.5K from the cache |
| context | at most 30.6K of 48K |
| thinking | 91% of the text outside tool calls; the reasoning budget cut off 1 of 22 steps, the output limit 0 |
| tool calls | 22, 1 failed |
| memory | wired at most 12.1 GB, available at least 0.7 GB, swap +0.0 GB (at most 0.2 GB), model server 1.9 GB, worst pressure warn |

## Files

- changed by the agent: analysis/analyze.py, analysis/make_report.py, answers.json, report.md
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
