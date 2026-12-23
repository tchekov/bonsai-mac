# parson-json-pointer · bonsai Q2_0 · long

**Failed: hidden pointer tests after 2 min.** It was interrupted.

- run: `2026-12-06-1802-m1pro-16g-parson-json-pointer-multi-pi-long`, from suite `harness-16g`
- model: Ternary Bonsai 2.5 27B · Q2_0, profile `long` (96K window, q4_0 KV cache, effort high)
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
| time | 0 min writing, 1 min reading prompts |
| start-up | 1m18s per session until the first answer |
| speed | 8.6 tokens/s while writing |
| tokens | 120 written, 4.0K read |
| context | at most 4.1K of 96K; full in 0 sessions |
| tool calls | 3, 0 failed |
| memory | wired at most 14.3 GB, available at least 0.2 GB, swap +0.2 GB (at most 3.6 GB), model server 2.5 GB, worst pressure warn |

## Files

- changed by the agent: none
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
