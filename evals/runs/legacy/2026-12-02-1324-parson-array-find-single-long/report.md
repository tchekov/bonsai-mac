# parson-array-find · bonsai Q2_0 · long

**15 of 15 hidden tests passed after 30 min.** The agent said it was finished.

- run: `2026-12-02-1324-parson-array-find-single-long`, from suite `local`
- model: Ternary Bonsai 2.5 27B · Q2_0, profile `long` (96K window, q4_0 KV cache, effort high)
- mode: one session (`single`)
- problem: `parson-array-find` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.2.0, kilo 7.8.32, Apple M1 Pro · 16 GB

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 381 |
| hidden find tests | pass | find tests: 15 passed, 0 failed |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 1 |
| start-up | 5m18s per session until the first answer |
| tokens | 5.0K written, 36.3K read |
| context | at most 41.2K of 96K |
| tool calls | 16, 0 failed |

## Files

- changed by the agent: parson.c, parson.h, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
