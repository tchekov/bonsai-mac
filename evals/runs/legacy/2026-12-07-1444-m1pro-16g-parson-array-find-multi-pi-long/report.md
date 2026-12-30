# parson-array-find · bonsai Q2_0 · long

**Failed: hidden find tests after 2 min.** It was interrupted.

- run: `2026-12-07-1444-m1pro-16g-parson-array-find-multi-pi-long`
- model: Ternary Bonsai 2.5 27B · Q2_0, profile `long` (96K window, q4_0 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `parson-array-find` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.4.0, pi 1.8.0, Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 362 |
| hidden find tests | **fail** (exit 1) | FAIL: find tests do not link (missing or misdeclared API?) |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 1; 0/1 tasks done |
| time | 0 min writing, 1 min reading prompts, 0 min running tools |
| start-up | 1m20s per session until the first answer |
| speed | 7.9 tokens/s while writing |
| tokens | 127 written, 4.0K read |
| context | at most 4.1K of 96K; full in 0 sessions |
| thinking | 100% of the text outside tool calls; the reasoning budget cut off 0 of 1 steps, the output limit 0 |
| tool calls | 3, 0 failed |
| memory | wired at most 11.6 GB, available at least 1.4 GB, swap +0.0 GB (at most 0.4 GB), model server 2.6 GB, worst pressure normal |

## Files

- changed by the agent: none
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
