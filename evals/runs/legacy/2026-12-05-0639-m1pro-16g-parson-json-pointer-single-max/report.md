# parson-json-pointer · bonsai Q2_0 · max

**44 of 44 hidden tests passed after 6.9 h.** The agent said it was finished.

- run: `2026-12-05-0639-m1pro-16g-parson-json-pointer-single-max`, from suite `debug-16g`
- model: Ternary Bonsai 2.5 27B · Q2_0, profile `max` (128K window, q4_0 KV cache, effort high)
- mode: one session (`single`)
- problem: `parson-json-pointer` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.3.0, kilo 7.8.40, Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 410 |
| hidden pointer tests | pass | pointer tests: 44 passed, 0 failed |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 1 |
| start-up | 4m44s per session until the first answer |
| speed | 3.5 tokens/s on average |
| tokens | 67.3K written, 166.4K read and 6.6M from the cache |
| context | at most 123.0K of 128K; compacted 1×, the first in session 1 after 398.1 min, 81 steps and 86 tool calls, at 123.0K |
| tool calls | 90, 8 failed |
| memory | wired at most 13.5 GB, available at least 0.4 GB, swap +2.4 GB (at most 3.2 GB), model server 3.7 GB, worst pressure warn |

## Files

- changed by the agent: parson.c, parson.h, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
