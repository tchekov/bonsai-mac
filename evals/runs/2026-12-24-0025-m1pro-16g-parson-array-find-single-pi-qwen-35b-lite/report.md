# parson-array-find · qwen-35b UD-IQ2_XXS · lite

**15 of 15 hidden tests passed after 13 min.** The agent said it was finished.

- run: `2026-12-24-0025-m1pro-16g-parson-array-find-single-pi-qwen-35b-lite`, from suite `16g-probes`
- model: Qwen4 35B-A3B · UD-IQ2_XXS, profile `lite` (48K window, f16 KV cache, effort high)
- mode: one session (`single`), ends at a full context
- problem: `parson-array-find` v2.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.8.0, pi 1.11.0, llama-server 13368 (7b923e60a), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 410 |
| hidden find tests | pass | find tests: 15 passed, 0 failed |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 1 |
| time | 10 min writing, 3 min reading prompts, 0 min running tools |
| start-up | 30s per session until the first answer |
| speed | 17.9 tokens/s while writing; by context: 18.5 at 0–16K, 17.4 at 16–24K |
| tokens | 11.0K written, 13.3K read and 294.4K from the cache |
| context | at most 22.9K of 48K |
| thinking | 92% of the text outside tool calls; the reasoning budget cut off 0 of 23 steps, the output limit 0 |
| tool calls | 28, 0 failed |
| memory | wired at most 10.1 GB, available at least 1.7 GB, swap +0.0 GB (at most 0.0 GB), model server 1.9 GB, worst pressure normal |
| power, whole Mac | peak 39 W, average 35 W, 7.65 Wh |

## Files

- changed by the agent: parson.c, parson.h, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
