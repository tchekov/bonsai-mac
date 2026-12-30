# sqlite-reports · qwen-35b UD-IQ2_XXS · fast

**0 of 32 hidden tests passed after 2 min.** It was interrupted.

- run: `2026-12-17-1855-m1pro-16g-sqlite-reports-multi-pi-qwen-35b-fast`, from suite `16g-variety`
- model: Qwen4 35B-A3B · UD-IQ2_XXS, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `sqlite-reports` v1.0, from source @ `3f23894`
- versions: bonsai 0.6.0, pi 1.8.0, llama-server 13368 (7b923e60a), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| hidden report tests | **fail** (exit 1) | report tests: 0 passed, 32 failed |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 1; 0/1 tasks done |
| time | 1 min writing, 2 min reading prompts, 0 min running tools |
| start-up | 1m07s per session until the first answer |
| speed | not known; without 2 min in which the Mac was swapping |
| tokens | 494 written, 7.3K read and 11.4K from the cache |
| context | at most 7.8K of 48K; full in 0 sessions |
| thinking | 100% of the text outside tool calls; the reasoning budget cut off 0 of 3 steps, the output limit 0 |
| tool calls | 5, 0 failed |
| memory | wired at most 12.2 GB, available at least 0.7 GB, swap +0.5 GB (at most 1.5 GB), model server 1.8 GB, worst pressure warn |

## Files

- changed by the agent: none
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
