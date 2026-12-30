# parson-json-patch · kilo/qwen/qwen3.8-27b

**124 of 124 hidden tests passed after 21 min.** The agent said it was finished.

- run: `2026-12-20-1912-m1pro-16g-parson-json-patch-single-kilo-qwen-qwen3.8-27b`, from suite `cloud-qwen3.8-27b-kilo`
- model: kilo/qwen/qwen3.8-27b (effort high)
- mode: one session (`single`)
- problem: `parson-json-patch` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.7.0, kilo 7.9.0, Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 638 |
| hidden patch tests | pass | patch tests: 124 passed, 0 failed |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 1 |
| start-up | 6s per session until the first answer |
| speed | 98.9 tokens/s on average |
| tokens | 92.2K written, 292.3K read and 4.0M from the cache |
| context | at most 162.2K |
| thinking | 97% of the text outside tool calls; the reasoning budget cut off 0 of 40 steps, the output limit 0 |
| tool calls | 47, 3 failed |
| memory | wired at most 3.2 GB, available at least 5.2 GB, swap +0.0 GB (at most 0.1 GB), worst pressure normal |
| power, whole Mac | peak 12 W, average 8 W, 2.72 Wh |
| cost | $0.83 |

## Files

- changed by the agent: parson.c, parson.h, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
