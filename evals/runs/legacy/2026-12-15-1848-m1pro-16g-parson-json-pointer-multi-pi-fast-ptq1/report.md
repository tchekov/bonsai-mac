# parson-json-pointer · bonsai PTQ1_0 · fast-ptq1

**Failed: hidden pointer tests after 15s.** It was interrupted.

- run: `2026-12-15-1848-m1pro-16g-parson-json-pointer-multi-pi-fast-ptq1`, from suite `16g-prismml`
- model: Ternary Bonsai 2.5 27B · PTQ1_0, profile `fast-ptq1` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `parson-json-pointer` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.6.0, pi 1.8.0, llama-server prismml 12368 (cefef7c9d), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 362 |
| hidden pointer tests | **fail** (exit 1) | FAIL: pointer tests do not link (missing or misdeclared API?) |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 1; 0/1 tasks done |
| tokens | 0 written, 0 read |
| context | at most 0 of 48K; full in 0 sessions |
| tool calls | 0, 0 failed |
| memory | wired at most 10.9 GB, available at least 1.6 GB, swap +0.0 GB (at most 0.0 GB), model server 3.4 GB, worst pressure normal |

## Files

- changed by the agent: none
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
