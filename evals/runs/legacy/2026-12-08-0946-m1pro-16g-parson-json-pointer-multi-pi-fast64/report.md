# parson-json-pointer · bonsai Q2_0 · fast64

**Failed: hidden pointer tests after 13s.** It was interrupted.

- run: `2026-12-08-0946-m1pro-16g-parson-json-pointer-multi-pi-fast64`, from suite `next-16g`
- model: Ternary Bonsai 2.5 27B · Q2_0, profile `fast64` (64K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `parson-json-pointer` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.5.0, pi 1.8.0, Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 362 |
| hidden pointer tests | **fail** (exit 1) | FAIL: pointer tests do not link (missing or misdeclared API?) |

## Numbers

No session was recorded.

## Files

- changed by the agent: none
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
