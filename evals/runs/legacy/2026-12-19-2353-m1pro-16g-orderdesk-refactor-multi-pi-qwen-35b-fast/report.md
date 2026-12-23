# orderdesk-refactor · qwen-35b UD-IQ2_XXS · fast

**0 of 71 hidden tests passed after 5s.** It was interrupted.

- run: `2026-12-19-2353-m1pro-16g-orderdesk-refactor-multi-pi-qwen-35b-fast`, from suite `16g-repeats`
- model: Qwen4 35B-A3B · UD-IQ2_XXS, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `orderdesk-refactor` v1.0, from source @ `9080650`
- versions: bonsai 0.7.0, pi 1.8.0, llama-server 13368 (7b923e60a), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Ran 15 tests in 0.000s |
| hidden shop tests | **fail** (exit 1) | shop tests: 0 passed, 71 failed |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 1; 0/1 tasks done |
| tokens | 0 written, 0 read |
| context | at most 0 of 48K; full in 0 sessions |
| tool calls | 0, 0 failed |
| memory | wired at most 11.7 GB, available at least 1.3 GB, swap +0.0 GB (at most 0.0 GB), model server 1.5 GB, worst pressure normal |
| power, whole Mac | peak 15 W |

## Files

- changed by the agent: none
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
