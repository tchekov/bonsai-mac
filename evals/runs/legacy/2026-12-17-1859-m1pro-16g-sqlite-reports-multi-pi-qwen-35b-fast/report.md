# sqlite-reports · qwen-35b UD-IQ2_XXS · fast

**0 of 32 hidden tests passed after 10 min.** It was interrupted.

- run: `2026-12-17-1859-m1pro-16g-sqlite-reports-multi-pi-qwen-35b-fast`, from suite `16g-variety`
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
| time | 4 min writing, 2 min reading prompts, 0 min running tools |
| start-up | 56s per session until the first answer |
| speed | not known; without 6 min in which the Mac was swapping |
| tokens | 2.6K written, 8.1K read and 26.9K from the cache |
| context | at most 10.7K of 48K; full in 0 sessions |
| thinking | 97% of the text outside tool calls; the reasoning budget cut off 1 of 5 steps, the output limit 0 |
| tool calls | 10, 0 failed |
| memory | wired at most 12.8 GB, available at least 0.6 GB, swap +1.0 GB (at most 2.3 GB), model server 1.9 GB, worst pressure warn |

## Files

- changed by the agent: none
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
