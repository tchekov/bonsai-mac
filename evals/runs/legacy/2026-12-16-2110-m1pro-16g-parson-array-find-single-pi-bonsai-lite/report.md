# parson-array-find · bonsai PTQ1_0 · lite

**15 of 15 hidden tests passed after 16 min.** The agent said it was finished.

- run: `2026-12-16-2110-m1pro-16g-parson-array-find-single-pi-bonsai-lite`, from suite `16g-defaults`
- model: Ternary Bonsai 2.5 27B · PTQ1_0, profile `lite` (48K window, q4_0 KV cache, effort high)
- mode: one session (`single`), ends at a full context
- problem: `parson-array-find` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.6.0, pi 1.8.0, llama-server prismml 12368 (cefef7c9d), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 390 |
| hidden find tests | pass | find tests: 15 passed, 0 failed |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 1 |
| time | 11 min writing, 5 min reading prompts, 0 min running tools |
| start-up | 54s per session until the first answer |
| speed | 9.3 tokens/s while writing; by context: 10.9 at 0–16K, 9.0 at 16–24K |
| tokens | 5.9K written, 14.6K read and 203.8K from the cache |
| context | at most 19.9K of 48K |
| thinking | 82% of the text outside tool calls; the reasoning budget cut off 0 of 17 steps, the output limit 0 |
| tool calls | 19, 0 failed |
| memory | wired at most 9.0 GB, available at least 2.9 GB, swap +0.0 GB (at most 0.2 GB), model server 2.0 GB, worst pressure normal |

## Files

- changed by the agent: parson.c, parson.h, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
