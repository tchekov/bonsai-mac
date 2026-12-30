# ledger-import · qwen-35b UD-IQ2_XXS · fast

**5 of 20 hidden tests passed after 7 min.** It was interrupted.

- run: `2026-12-20-1718-m1pro-16g-ledger-import-multi-pi-qwen-35b-fast`, from suite `16g-repeats`
- model: Qwen4 35B-A3B · UD-IQ2_XXS, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `ledger-import` v1.0, from source @ `456aa5b`
- versions: bonsai 0.7.0, pi 1.8.0, llama-server 13368 (7b923e60a), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Ran 3 tests in 0.008s |
| hidden import checks | **fail** (exit 1) | ledger checks: 5 passed, 15 failed |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 1; 1/6 tasks done |
| time | 4 min writing, 2 min reading prompts, 0 min running tools |
| start-up | 56s per session until the first answer |
| speed | 17.1 tokens/s while writing |
| tokens | 4.5K written, 8.1K read and 33.4K from the cache |
| context | at most 12.7K of 48K; full in 0 sessions |
| thinking | 92% of the text outside tool calls; the reasoning budget cut off 1 of 6 steps, the output limit 0 |
| tool calls | 7, 0 failed |
| memory | wired at most 12.2 GB, available at least 0.8 GB, swap +0.1 GB (at most 0.1 GB), model server 1.9 GB, worst pressure warn |
| power, whole Mac | peak 31 W, average 27 W, 2.96 Wh |

## Files

- changed by the agent: none
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
