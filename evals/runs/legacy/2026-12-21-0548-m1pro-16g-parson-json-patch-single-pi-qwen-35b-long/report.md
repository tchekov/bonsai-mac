# parson-json-patch · qwen-35b UD-IQ2_XXS · long

**123 of 124 hidden tests passed after 1.1 h.** It was stopped: the context is nearly full (93.3K).

> ⚠ The agent changed files outside the allowed ones: parson-51f61143.o.tmp, parson-f0f60eec.o.tmp.

- run: `2026-12-21-0548-m1pro-16g-parson-json-patch-single-pi-qwen-35b-long`, from suite `16g-repeats`
- model: Qwen4 35B-A3B · UD-IQ2_XXS, profile `long` (96K window, q4_0 KV cache, effort high)
- mode: one session (`single`), ends at a full context
- problem: `parson-json-patch` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.7.1, pi 1.8.0, llama-server 13368 (7b923e60a), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 376 |
| hidden patch tests | **fail** (exit 1) | patch tests: 123 passed, 1 failed |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 1, 1 failed |
| time | 58 min writing, 8 min reading prompts, 0 min running tools |
| start-up | 32s per session until the first answer |
| speed | 19.2 tokens/s while writing; by context: 16.7 at 0–16K, 19.4 at 16–24K, 20.2 at 24–32K, 20.5 at 32–40K, 19.6 at 40–48K, 18.6 at 48–64K, 18.7 at 64–96K |
| tokens | 67.2K written, 34.1K read and 3.8M from the cache |
| context | at most 93.3K of 96K |
| thinking | 96% of the text outside tool calls; the reasoning budget cut off 13 of 73 steps, the output limit 0 |
| tool calls | 75, 0 failed |
| memory | wired at most 10.4 GB, available at least 1.4 GB, swap +0.0 GB (at most 0.1 GB), model server 1.5 GB, worst pressure normal |
| power, whole Mac | peak 34 W, average 31 W, 34 Wh |

## Files

- changed by the agent: parson-51f61143.o.tmp, parson-f0f60eec.o.tmp, parson.c, parson.h, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
