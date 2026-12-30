# parson-array-find · bonsai Q2_0 · long

**15 of 15 hidden tests passed after 49 min.** The agent said it was finished.

- run: `2026-12-07-1711-m1pro-16g-parson-array-find-single-pi-long`, from suite `harness-16g`
- model: Ternary Bonsai 2.5 27B · Q2_0, profile `long` (96K window, q4_0 KV cache, effort high)
- mode: one session (`single`)
- problem: `parson-array-find` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.4.0, pi 1.8.0, Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 386 |
| hidden find tests | pass | find tests: 15 passed, 0 failed |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 1 |
| time | 42 min writing, 8 min reading prompts, 0 min running tools |
| start-up | 52s per session until the first answer |
| speed | 5.6 tokens/s while writing; by context: 7.5 at 0–16K, 6.0 at 16–24K, 5.6 at 24–32K, 5.1 at 32–40K |
| tokens | 13.9K written, 24.2K read and 509.6K from the cache |
| context | at most 37.7K of 96K |
| thinking | 86% of the text outside tool calls; the reasoning budget cut off 1 of 22 steps, the output limit 0 |
| tool calls | 25, 2 failed |
| memory | wired at most 12.4 GB, available at least 0.7 GB, swap +2.2 GB (at most 3.0 GB), model server 2.9 GB, worst pressure warn |

## Files

- changed by the agent: parson.c, parson.h, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
