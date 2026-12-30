# parson-array-find · qwen-35b UD-IQ2_XXS · lite

**15 of 15 hidden tests passed after 12 min.** The agent said it was finished.

- run: `2026-12-16-2325-m1pro-16g-parson-array-find-single-pi-qwen-35b-lite`, from suite `16g-defaults`
- model: Qwen4 35B-A3B · UD-IQ2_XXS, profile `lite` (48K window, f16 KV cache, effort high)
- mode: one session (`single`), ends at a full context
- problem: `parson-array-find` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.6.0, pi 1.8.0, llama-server 13368 (7b923e60a), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 391 |
| hidden find tests | pass | find tests: 15 passed, 0 failed |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 1 |
| time | 8 min writing, 4 min reading prompts, 0 min running tools |
| start-up | 42s per session until the first answer |
| speed | 16.9 tokens/s while writing; by context: 17.0 at 0–16K, 16.7 at 16–24K |
| tokens | 7.7K written, 13.7K read and 249.1K from the cache |
| context | at most 20.9K of 48K |
| thinking | 81% of the text outside tool calls; the reasoning budget cut off 0 of 19 steps, the output limit 0 |
| tool calls | 22, 0 failed |
| memory | wired at most 10.5 GB, available at least 1.5 GB, swap +0.0 GB (at most 0.2 GB), model server 1.9 GB, worst pressure normal |

## Files

- changed by the agent: parson.c, parson.h, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
