# parson-array-find · qwen-35b UD-IQ2_XXS · fast

**15 of 15 hidden tests passed after 8 min.** The agent said it was finished.

- run: `2026-12-17-0526-m1pro-16g-parson-array-find-single-pi-qwen-35b-fast`, from suite `16g-single-session`
- model: Qwen4 35B-A3B · UD-IQ2_XXS, profile `fast` (48K window, f16 KV cache, effort high)
- mode: one session (`single`), ends at a full context
- problem: `parson-array-find` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.6.0, pi 1.8.0, llama-server 13368 (7b923e60a), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 400 |
| hidden find tests | pass | find tests: 15 passed, 0 failed |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 1 |
| time | 5 min writing, 3 min reading prompts, 0 min running tools |
| start-up | 37s per session until the first answer |
| speed | 16.1 tokens/s while writing |
| tokens | 4.5K written, 11.3K read and 131.9K from the cache |
| context | at most 15.7K of 48K |
| thinking | 75% of the text outside tool calls; the reasoning budget cut off 0 of 15 steps, the output limit 0 |
| tool calls | 18, 0 failed |
| memory | wired at most 12.0 GB, available at least 0.7 GB, swap +0.0 GB (at most 0.2 GB), model server 1.9 GB, worst pressure warn |

## Files

- changed by the agent: parson.c, parson.h, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
