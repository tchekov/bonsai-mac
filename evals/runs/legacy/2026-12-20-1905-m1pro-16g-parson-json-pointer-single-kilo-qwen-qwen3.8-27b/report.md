# parson-json-pointer · kilo/qwen/qwen3.8-27b

**44 of 44 hidden tests passed after 6 min.** The agent said it was finished.

- run: `2026-12-20-1905-m1pro-16g-parson-json-pointer-single-kilo-qwen-qwen3.8-27b`, from suite `cloud-qwen3.8-27b-kilo`
- model: kilo/qwen/qwen3.8-27b (effort high)
- mode: one session (`single`)
- problem: `parson-json-pointer` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.7.0, kilo 7.9.0, Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 408 |
| hidden pointer tests | pass | pointer tests: 44 passed, 0 failed |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 1 |
| start-up | 8s per session until the first answer |
| speed | 91.1 tokens/s on average |
| tokens | 23.3K written, 73.7K read and 817.5K from the cache |
| context | at most 68.5K |
| thinking | 94% of the text outside tool calls; the reasoning budget cut off 0 of 19 steps, the output limit 0 |
| tool calls | 26, 0 failed |
| memory | wired at most 2.6 GB, available at least 5.7 GB, swap +0.0 GB (at most 0.1 GB), worst pressure normal |
| power, whole Mac | peak 10 W, average 8 W, 0.83 Wh |
| cost | $0.19 |

## Files

- changed by the agent: parson.c, parson.h, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
