# parson-array-find · bonsai Q2_0 · long

**Failed: hidden find tests after 5s.** It was interrupted.

- run: `2026-12-07-1443-m1pro-16g-parson-array-find-single-long`, from suite `harness-16g`
- model: Ternary Bonsai 2.5 27B · Q2_0, profile `long` (96K window, q4_0 KV cache, effort high)
- mode: one session (`single`)
- problem: `parson-array-find` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.4.0, kilo 7.8.40, Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 362 |
| hidden find tests | **fail** (exit 1) | FAIL: find tests do not link (missing or misdeclared API?) |

## Numbers

No session was recorded.

## Files

- changed by the agent: none
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
