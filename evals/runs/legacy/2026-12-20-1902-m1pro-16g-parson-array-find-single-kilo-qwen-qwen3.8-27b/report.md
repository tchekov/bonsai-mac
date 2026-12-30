# parson-array-find · kilo/qwen/qwen3.8-27b

**15 of 15 hidden tests passed after 3 min.** The agent said it was finished.

- run: `2026-12-20-1902-m1pro-16g-parson-array-find-single-kilo-qwen-qwen3.8-27b`, from suite `cloud-qwen3.8-27b-kilo`
- model: kilo/qwen/qwen3.8-27b (effort high)
- mode: one session (`single`)
- problem: `parson-array-find` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.7.0, kilo 7.9.0, Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 387 |
| hidden find tests | pass | find tests: 15 passed, 0 failed |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 1 |
| start-up | 10s per session until the first answer |
| speed | 81.5 tokens/s on average |
| tokens | 8.1K written, 70.9K read and 424.7K from the cache |
| context | at most 40.2K |
| thinking | 89% of the text outside tool calls; the reasoning budget cut off 0 of 16 steps, the output limit 0 |
| tool calls | 19, 0 failed |
| memory | wired at most 2.3 GB, available at least 6.2 GB, swap +0.0 GB (at most 0.1 GB), worst pressure normal |
| power, whole Mac | peak 6 W, average 6 W, 0.27 Wh |
| cost | $0.10 |

## Files

- changed by the agent: parson.c, parson.h, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
