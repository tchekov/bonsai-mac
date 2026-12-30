# parson-json-pointer · bonsai Q2_0 · fast

**Failed: hidden pointer tests after 12 min.** It was interrupted.

- run: `2026-12-08-1501-m1pro-16g-parson-json-pointer-multi-pi-fast`, from suite `local-16g`
- model: Ternary Bonsai 2.5 27B · Q2_0, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `parson-json-pointer` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.5.0, pi 1.8.0, Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 362 |
| hidden pointer tests | **fail** (exit 1) | FAIL: pointer tests do not link (missing or misdeclared API?) |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 1; 0/1 tasks done |
| time | 6 min writing, 2 min reading prompts, 0 min running tools |
| start-up | 23s per session until the first answer |
| speed | 8.5 tokens/s while writing |
| tokens | 3.3K written, 7.4K read and 33.1K from the cache |
| context | at most 14.3K of 48K; full in 0 sessions |
| thinking | 98% of the text outside tool calls; the reasoning budget cut off 0 of 5 steps, the output limit 0 |
| tool calls | 11, 0 failed |
| memory | wired at most 12.3 GB, available at least 1.0 GB, swap +0.0 GB (at most 0.2 GB), model server 4.1 GB, worst pressure normal |

## Files

- changed by the agent: none
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
