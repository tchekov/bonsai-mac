# parson-array-find · bonsai Q2_0 · lite

**15 of 15 hidden tests passed after 1.0 h.** It reached its time limit of 1.0 h.

> ⚠ The agent changed files outside the allowed ones: test_asan_debug.

- run: `2026-12-08-1321-m1pro-16g-parson-array-find-single-pi-lite`, from suite `local-16g`
- model: Ternary Bonsai 2.5 27B · Q2_0, profile `lite` (48K window, q4_0 KV cache, effort high)
- mode: one session (`single`)
- problem: `parson-array-find` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.5.0, pi 1.8.0, Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 382 |
| hidden find tests | pass | find tests: 15 passed, 0 failed |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 1, 1 failed |
| time | 50 min writing, 9 min reading prompts, 0 min running tools |
| start-up | 52s per session until the first answer |
| speed | 5.7 tokens/s while writing; by context: 7.9 at 0–16K, 6.0 at 16–24K, 5.6 at 24–32K, 5.0 at 32–40K |
| tokens | 15.1K written, 24.8K read and 568.3K from the cache |
| context | at most 39.0K of 48K; compacted 1×, the first in session 1 after 59.2 min, 24 steps and 28 tool calls, at 39.0K |
| thinking | 96% of the text outside tool calls; the reasoning budget cut off 1 of 24 steps, the output limit 0 |
| tool calls | 28, 3 failed |
| memory | wired at most 10.8 GB, available at least 2.0 GB, swap +0.0 GB (at most 0.3 GB), model server 2.2 GB, worst pressure normal |

## Files

- changed by the agent: parson.c, parson.h, test_asan_debug, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
