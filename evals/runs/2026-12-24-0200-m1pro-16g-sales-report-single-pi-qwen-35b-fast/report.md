# sales-report · qwen-35b UD-IQ2_XXS · fast

**10 of 25 hidden tests passed after 26 min.** It was stopped: the context is nearly full (45.5K).

> ⚠ The agent changed files outside the allowed ones: analysis/tmp/uniq_dups.txt.

- run: `2026-12-24-0200-m1pro-16g-sales-report-single-pi-qwen-35b-fast`, from suite `16g-probes`
- model: Qwen4 35B-A3B · UD-IQ2_XXS, profile `fast` (48K window, f16 KV cache, effort high)
- mode: one session (`single`), ends at a full context
- problem: `sales-report` v2.0, from source @ `b0abe71`
- versions: bonsai 0.8.0, pi 1.11.0, llama-server 13368 (7b923e60a), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| hidden report checks | **fail** (exit 1) | report checks: 10 passed, 15 failed |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 1, 1 failed |
| time | 23 min writing, 3 min reading prompts, 0 min running tools |
| start-up | 36s per session until the first answer |
| speed | 20.4 tokens/s while writing; by context: 20.7 at 0–16K, 19.5 at 16–24K, 19.8 at 24–32K, 20.2 at 32–40K, 21.1 at 40–48K |
| tokens | 28.3K written, 17.3K read and 508.2K from the cache |
| context | at most 45.5K of 48K |
| thinking | 97% of the text outside tool calls; the reasoning budget cut off 1 of 27 steps, the output limit 0 |
| tool calls | 27, 2 failed |
| memory | wired at most 11.4 GB, available at least 1.1 GB, swap +0.0 GB (at most 0.0 GB), model server 1.9 GB, worst pressure warn |
| power, whole Mac | peak 33 W, average 30 W, 13 Wh |

## Files

- changed by the agent: analysis/analysis.py, analysis/tmp/uniq_dups.txt, answers.json
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
