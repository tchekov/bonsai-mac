# parson-json-pointer · bonsai Q2_0 · max

**44 of 44 hidden tests passed.** The agent said it was finished.

> Imported from bonsai 1.x (evaluation/01-parson-long-compaction): Kilo `code` agent, one session on the 128K q4_0 profile (then called bonsai-long). Session logs were not kept, so there are no metrics or transcript.

- run: `2026-12-01-parson-json-pointer-single-max`
- model: Ternary Bonsai 2.5 27B · Q2_0, profile `max` (128K window, q4_0 KV cache, effort high)
- mode: one session (`single`)
- problem: `parson-json-pointer` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 1.0, Apple M1 Pro · 16 GB

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 406 |
| hidden pointer tests | pass | pointer tests: 44 passed, 0 failed |

## Numbers

No session was recorded.

## Files

- changed by the agent: parson.c, parson.h, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
