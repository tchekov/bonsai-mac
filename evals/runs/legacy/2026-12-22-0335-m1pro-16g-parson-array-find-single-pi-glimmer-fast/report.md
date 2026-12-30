# parson-array-find · glimmer UD-IQ2_XXS · fast

**15 of 15 hidden tests passed after 22 min.** The agent said it was finished.

- run: `2026-12-22-0335-m1pro-16g-parson-array-find-single-pi-glimmer-fast`, from suite `16g-single-session`
- model: Muse Glimmer 1.5 30B · UD-IQ2_XXS, profile `fast` (48K window, f16 KV cache, effort high)
- mode: one session (`single`), ends at a full context
- problem: `parson-array-find` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.7.1, pi 1.8.0, llama-server 13368 (7b923e60a), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 408 |
| hidden find tests | pass | find tests: 15 passed, 0 failed |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 1 |
| time | 15 min writing, 7 min reading prompts, 0 min running tools |
| start-up | 1m03s per session until the first answer |
| speed | 6.4 tokens/s while writing; by context: 6.8 at 0–16K, 6.4 at 16–24K, 6.4 at 24–32K |
| tokens | 5.7K written, 23.2K read and 271.3K from the cache |
| context | at most 28.9K of 48K |
| thinking | 88% of the text outside tool calls; the reasoning budget cut off 0 of 15 steps, the output limit 0 |
| tool calls | 17, 0 failed |
| memory | wired at most 12.3 GB, available at least 0.8 GB, swap +0.0 GB (at most 0.3 GB), model server 1.4 GB, worst pressure normal |
| power, whole Mac | peak 39 W, average 38 W, 14 Wh |

## Files

- changed by the agent: parson.c, parson.h, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
