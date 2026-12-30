# parson-array-find · bonsai PTQ1_0 · fast

**15 of 15 hidden tests passed after 21 min.** The agent said it was finished.

- run: `2026-12-17-0256-m1pro-16g-parson-array-find-single-pi-bonsai-fast`, from suite `16g-single-session`
- model: Ternary Bonsai 2.5 27B · PTQ1_0, profile `fast` (48K window, f16 KV cache, effort high)
- mode: one session (`single`), ends at a full context
- problem: `parson-array-find` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.6.0, pi 1.8.0, llama-server prismml 12368 (cefef7c9d), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 384 |
| hidden find tests | pass | find tests: 15 passed, 0 failed |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 1 |
| time | 12 min writing, 9 min reading prompts, 0 min running tools |
| start-up | 1m11s per session until the first answer |
| speed | 11.8 tokens/s while writing; by context: 14.4 at 0–16K, 12.2 at 16–24K, 11.6 at 24–32K, 11.1 at 32–40K |
| tokens | 8.3K written, 26.4K read and 277.3K from the cache |
| context | at most 32.8K of 48K |
| thinking | 85% of the text outside tool calls; the reasoning budget cut off 1 of 14 steps, the output limit 0 |
| tool calls | 18, 0 failed |
| memory | wired at most 10.9 GB, available at least 1.6 GB, swap +0.0 GB (at most 0.2 GB), model server 4.1 GB, worst pressure normal |

## Files

- changed by the agent: parson.c, parson.h, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
