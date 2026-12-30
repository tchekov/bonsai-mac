# parson-array-find · bonsai PTQ1_0 · lite

**15 of 15 hidden tests passed, but make test failed after 59 min.** It was stopped: the context is nearly full (43.1K).

- run: `2026-12-24-0251-m1pro-16g-parson-array-find-single-pi-bonsai-lite`, from suite `16g-probes`
- model: Ternary Bonsai 2.5 27B · PTQ1_0, profile `lite` (48K window, q4_0 KV cache, effort high)
- mode: one session (`single`), ends at a full context
- problem: `parson-array-find` v2.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.8.0, pi 1.11.0, llama-server prismml 12368 (cefef7c9d), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | **fail** (exit 1) | make: *** [test] Abort trap: 6 |
| hidden find tests | pass | find tests: 15 passed, 0 failed |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 1, 1 failed |
| time | 49 min writing, 10 min reading prompts, 0 min running tools |
| start-up | 54s per session until the first answer |
| speed | 6.9 tokens/s while writing; by context: 8.5 at 16–24K, 7.3 at 24–32K, 6.4 at 32–40K, 5.8 at 40–48K |
| tokens | 20.3K written, 26.2K read and 857.3K from the cache |
| context | at most 43.1K of 48K |
| thinking | 95% of the text outside tool calls; the reasoning budget cut off 1 of 32 steps, the output limit 0 |
| tool calls | 36, 0 failed |
| memory | wired at most 8.3 GB, available at least 3.2 GB, swap +0.0 GB (at most 0.0 GB), model server 2.1 GB, worst pressure normal |
| power, whole Mac | peak 35 W, average 31 W, 31 Wh |

## Files

- changed by the agent: parson.c, parson.h, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
