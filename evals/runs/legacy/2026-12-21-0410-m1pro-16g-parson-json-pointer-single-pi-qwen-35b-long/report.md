# parson-json-pointer · qwen-35b UD-IQ2_XXS · long

**44 of 44 hidden tests passed after 54 min.** The agent said it was finished.

- run: `2026-12-21-0410-m1pro-16g-parson-json-pointer-single-pi-qwen-35b-long`, from suite `16g-repeats`
- model: Qwen4 35B-A3B · UD-IQ2_XXS, profile `long` (96K window, q4_0 KV cache, effort high)
- mode: one session (`single`), ends at a full context
- problem: `parson-json-pointer` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.7.1, pi 1.8.0, llama-server 13368 (7b923e60a), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 409 |
| hidden pointer tests | pass | pointer tests: 44 passed, 0 failed |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 1 |
| time | 47 min writing, 7 min reading prompts, 0 min running tools |
| start-up | 35s per session until the first answer |
| speed | 19.0 tokens/s while writing; by context: 17.2 at 0–16K, 19.5 at 16–24K, 19.0 at 24–32K, 19.4 at 32–40K, 19.3 at 40–48K, 20.2 at 48–64K, 17.6 at 64–96K |
| tokens | 53.3K written, 31.6K read and 2.7M from the cache |
| context | at most 80.6K of 96K |
| thinking | 96% of the text outside tool calls; the reasoning budget cut off 11 of 61 steps, the output limit 0 |
| tool calls | 61, 4 failed |
| memory | wired at most 10.4 GB, available at least 1.5 GB, swap +0.0 GB (at most 0.1 GB), model server 1.5 GB, worst pressure normal |
| power, whole Mac | peak 34 W, average 30 W, 28 Wh |

## Files

- changed by the agent: parson.c, parson.h, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
