# parson-array-find · glimmer UD-IQ2_XXS · lite

**15 of 15 hidden tests passed after 16 min.** The agent said it was finished.

- run: `2026-12-21-2257-m1pro-16g-parson-array-find-single-pi-glimmer-lite`, from suite `16g-defaults`
- model: Muse Glimmer 1.5 30B · UD-IQ2_XXS, profile `lite` (48K window, q4_0 KV cache, effort high)
- mode: one session (`single`), ends at a full context
- problem: `parson-array-find` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.7.1, pi 1.8.0, llama-server 13368 (7b923e60a), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 383 |
| hidden find tests | pass | find tests: 15 passed, 0 failed |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 1 |
| time | 11 min writing, 4 min reading prompts, 0 min running tools |
| start-up | 1m04s per session until the first answer |
| speed | 6.2 tokens/s while writing; by context: 6.3 at 0–16K, 6.2 at 16–24K |
| tokens | 4.2K written, 13.7K read and 143.3K from the cache |
| context | at most 17.9K of 48K |
| thinking | 78% of the text outside tool calls; the reasoning budget cut off 0 of 13 steps, the output limit 0 |
| tool calls | 18, 0 failed |
| memory | wired at most 11.5 GB, available at least 1.3 GB, swap +0.0 GB (at most 0.0 GB), model server 0.5 GB, worst pressure normal |
| power, whole Mac | peak 38 W, average 38 W, 9.61 Wh |

## Files

- changed by the agent: parson.c, parson.h, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
