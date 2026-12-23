# orderdesk-refactor · bonsai PTQ1_0 · fast

**0 of 71 hidden tests passed after 43s.** It was interrupted.

- run: `2026-12-18-0844-m1pro-16g-orderdesk-refactor-multi-pi-bonsai-fast`, from suite `16g-hard`
- model: Ternary Bonsai 2.5 27B · PTQ1_0, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `orderdesk-refactor` v1.0, from source @ `9080650`
- versions: bonsai 0.6.0, pi 1.8.0, llama-server prismml 12368 (cefef7c9d), Apple M1 Pro · 16 GB, macOS 26.7.3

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
| memory | wired at most 10.8 GB, available at least 1.8 GB, swap +0.0 GB (at most 0.3 GB), model server 4.1 GB, worst pressure normal |
| power, whole Mac | peak 46 W, average 42 W, 0.35 Wh |

## Files

- changed by the agent: none
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
