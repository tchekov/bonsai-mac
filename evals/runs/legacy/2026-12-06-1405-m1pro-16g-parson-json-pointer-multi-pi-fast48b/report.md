# parson-json-pointer · bonsai Q2_0 · fast48b

**Failed: hidden pointer tests after 4s.** It was interrupted.

- run: `2026-12-06-1405-m1pro-16g-parson-json-pointer-multi-pi-fast48b`, from suite `harness-16g`
- model: Ternary Bonsai 2.5 27B · Q2_0, profile `fast48b` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `parson-json-pointer` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.3.0, pi 1.8.0, Apple M1 Pro · 16 GB, macOS 26.7.3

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
| memory | wired at most 2.2 GB, available at least 5.5 GB, swap +0.0 GB (at most 0.9 GB), model server 4.1 GB, worst pressure normal |

## Files

- changed by the agent: none
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
