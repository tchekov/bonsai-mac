# parson-json-pointer · bonsai Q2_0 · max

**Failed: hidden pointer tests after 14 min.** It was interrupted.

- run: `2026-12-03-1757-m1pro-16g-parson-json-pointer-single-max`, from suite `local`
- model: Ternary Bonsai 2.5 27B · Q2_0, profile `max` (128K window, q4_0 KV cache, effort high)
- mode: one session (`single`)
- problem: `parson-json-pointer` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.3.0, kilo 7.8.40, Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 362 |
| hidden pointer tests | **fail** (exit 1) | FAIL: pointer tests do not link (missing or misdeclared API?) |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 1, 1 failed |
| start-up | 4m54s per session until the first answer |
| speed | 6.3 tokens/s on average |
| tokens | 377 written, 21.5K read and 33.3K from the cache |
| context | at most 21.8K of 128K |
| tool calls | 4, 0 failed |
| memory | wired at most 12.9 GB, available at least 0.5 GB, swap +1.2 GB (at most 2.7 GB), model server 3.4 GB, worst pressure warn |

## Files

- changed by the agent: none
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
