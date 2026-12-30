# parson-json-pointer · bonsai PTQ1_0 · fast-ptq1

**Failed: hidden pointer tests after 5 min.** It was interrupted.

- run: `2026-12-15-1010-m1pro-16g-parson-json-pointer-multi-pi-fast-ptq1`, from suite `16g-prismml`
- model: Ternary Bonsai 2.5 27B · PTQ1_0, profile `fast-ptq1` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `parson-json-pointer` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.6.0, pi 1.8.0, llama-server prismml 12368 (cefef7c9d), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 362 |
| hidden pointer tests | **fail** (exit 1) | FAIL: pointer tests do not link (missing or misdeclared API?) |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 1; 0/1 tasks done |
| time | 1 min writing, 3 min reading prompts, 0 min running tools |
| start-up | 1m27s per session until the first answer |
| speed | 14.1 tokens/s while writing |
| tokens | 829 written, 8.2K read and 10.9K from the cache |
| context | at most 9.0K of 48K; full in 0 sessions |
| thinking | 93% of the text outside tool calls; the reasoning budget cut off 0 of 3 steps, the output limit 0 |
| tool calls | 7, 0 failed |
| memory | wired at most 11.0 GB, available at least 1.6 GB, swap +0.0 GB (at most 0.0 GB), model server 4.1 GB, worst pressure normal |

## Files

- changed by the agent: none
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
