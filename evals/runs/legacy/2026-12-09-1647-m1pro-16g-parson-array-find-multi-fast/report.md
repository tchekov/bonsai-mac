# parson-array-find · bonsai Q2_0 · fast

**Failed: hidden find tests after 23 min.** It was interrupted.

- run: `2026-12-09-1647-m1pro-16g-parson-array-find-multi-fast`
- model: Ternary Bonsai 2.5 27B · Q2_0, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `parson-array-find` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.5.0, kilo 7.8.40, Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 362 |
| hidden find tests | **fail** (exit 1) | FAIL: find tests do not link (missing or misdeclared API?) |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 1; 0/1 tasks done |
| time | 1 min writing, 10 min reading prompts, 0 min running tools |
| start-up | 10m56s per session until the first answer |
| speed | 6.2 tokens/s while writing |
| tokens | 171 written, 15.8K read |
| context | at most 16.0K of 48K; full in 0 sessions |
| thinking | 100% of the text outside tool calls; the reasoning budget cut off 0 of 1 steps, the output limit 0 |
| tool calls | 2, 0 failed |
| memory | wired at most 12.6 GB, available at least 0.6 GB, swap +0.0 GB (at most 1.8 GB), model server 3.8 GB, worst pressure warn |

## Files

- changed by the agent: none
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
