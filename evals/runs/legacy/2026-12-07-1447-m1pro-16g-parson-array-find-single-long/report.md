# parson-array-find · bonsai Q2_0 · long

**15 of 15 hidden tests passed after 48 min.** The agent said it was finished.

- run: `2026-12-07-1447-m1pro-16g-parson-array-find-single-long`, from suite `harness-16g`
- model: Ternary Bonsai 2.5 27B · Q2_0, profile `long` (96K window, q4_0 KV cache, effort high)
- mode: one session (`single`)
- problem: `parson-array-find` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.4.0, kilo 7.8.40, Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 384 |
| hidden find tests | pass | find tests: 15 passed, 0 failed |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 1 |
| time | 34 min writing, 14 min reading prompts, 0 min running tools |
| start-up | 4m57s per session until the first answer |
| speed | 4.6 tokens/s while writing; by context: 5.8 at 16–24K, 5.5 at 24–32K, 4.7 at 32–40K, 4.4 at 40–48K, 4.2 at 48–64K |
| tokens | 9.2K written, 40.3K read and 721.6K from the cache |
| context | at most 49.5K of 96K |
| thinking | 90% of the text outside tool calls; the reasoning budget cut off 1 of 20 steps, the output limit 0 |
| tool calls | 25, 0 failed |
| memory | wired at most 12.3 GB, available at least 0.7 GB, swap +2.3 GB (at most 2.8 GB), model server 3.0 GB, worst pressure warn |

## Files

- changed by the agent: parson.c, parson.h, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
