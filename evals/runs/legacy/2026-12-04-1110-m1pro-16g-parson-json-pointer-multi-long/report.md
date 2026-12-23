# parson-json-pointer · bonsai Q2_0 · long

**Failed: hidden pointer tests after 6 min.** It was interrupted.

- run: `2026-12-04-1110-m1pro-16g-parson-json-pointer-multi-long`, from suite `debug-16g`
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
| start-up | 34s per session until the first answer |
| speed | 6.1 tokens/s on average |
| tokens | 1.2K written, 4.5K read and 87.0K from the cache |
| context | at most 21.2K of 96K; full in 0 sessions |
| tool calls | 8, 1 failed |
| memory | wired at most 12.3 GB, available at least 0.7 GB, swap +0.5 GB (at most 4.3 GB), model server 2.8 GB, worst pressure warn |

## Files

- changed by the agent: none
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
