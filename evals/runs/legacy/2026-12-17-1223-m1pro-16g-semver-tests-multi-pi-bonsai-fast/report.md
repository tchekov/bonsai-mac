# semver-tests · bonsai PTQ1_0 · fast

**0 of 50 hidden tests passed after 26s.** It was interrupted.

- run: `2026-12-17-1223-m1pro-16g-semver-tests-multi-pi-bonsai-fast`, from suite `16g-variety`
- model: Ternary Bonsai 2.5 27B · PTQ1_0, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `semver-tests` v1.0, from source @ `523c9df`
- versions: bonsai 0.6.0, pi 1.8.0, llama-server prismml 12368 (cefef7c9d), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Ran 0 tests in 0.000s |
| hidden bugs caught | **fail** (exit 1) | semver checks: 0 passed, 50 failed |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 1; 0/1 tasks done |
| tokens | 0 written, 0 read |
| context | at most 0 of 48K; full in 0 sessions |
| tool calls | 0, 0 failed |
| memory | wired at most 11.1 GB, available at least 1.7 GB, swap +0.0 GB (at most 0.2 GB), model server 3.5 GB, worst pressure normal |

## Files

- changed by the agent: none
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
