# parson-array-find · glimmer UD-IQ2_XXS · lite

**15 of 15 hidden tests passed after 27 min.** The agent said it was finished.

- run: `2026-12-24-0619-m1pro-16g-parson-array-find-single-pi-glimmer-lite`, from suite `16g-probes`
- model: Muse Glimmer 1.5 30B · UD-IQ2_XXS, profile `lite` (48K window, q4_0 KV cache, effort high)
- mode: one session (`single`), ends at a full context
- problem: `parson-array-find` v2.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.8.0, pi 1.11.0, llama-server 13368 (7b923e60a), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 429 |
| hidden find tests | pass | find tests: 15 passed, 0 failed |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 1 |
| time | 19 min writing, 8 min reading prompts, 0 min running tools |
| start-up | 1m08s per session until the first answer |
| speed | 6.0 tokens/s while writing; by context: 6.4 at 0–16K, 6.1 at 16–24K, 5.9 at 24–32K |
| tokens | 6.8K written, 24.6K read and 331.0K from the cache |
| context | at most 31.3K of 48K |
| thinking | 88% of the text outside tool calls; the reasoning budget cut off 0 of 17 steps, the output limit 0 |
| tool calls | 22, 0 failed |
| memory | wired at most 11.4 GB, available at least 1.2 GB, swap +0.0 GB (at most 0.0 GB), model server 0.6 GB, worst pressure normal |
| power, whole Mac | peak 38 W, average 37 W, 16 Wh |

## Files

- changed by the agent: parson.c, parson.h, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
