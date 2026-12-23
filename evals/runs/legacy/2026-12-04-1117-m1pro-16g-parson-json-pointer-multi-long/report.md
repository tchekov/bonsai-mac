# parson-json-pointer · bonsai Q2_0 · long

**Failed: hidden pointer tests after 3 min.** It was interrupted.

- run: `2026-12-04-1117-m1pro-16g-parson-json-pointer-multi-long`, from suite `debug-16g`
- model: Ternary Bonsai 2.5 27B · Q2_0, profile `long` (96K window, q4_0 KV cache, effort medium)
- mode: task loop (`multi`)
- problem: `parson-json-pointer` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.3.0, kilo 7.8.40, Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 362 |
| hidden pointer tests | **fail** (exit 1) | FAIL: pointer tests do not link (missing or misdeclared API?) |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 1, 1 failed; 0/1 tasks done |
| tokens | 0 written, 0 read |
| context | at most 0 of 96K; full in 0 sessions |
| tool calls | 0, 0 failed |
| memory | wired at most 12.0 GB, available at least 0.8 GB, swap +0.0 GB (at most 3.7 GB), model server 2.1 GB, worst pressure warn |

## Files

- changed by the agent: none
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
