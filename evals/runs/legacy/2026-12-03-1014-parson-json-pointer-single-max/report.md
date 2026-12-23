# parson-json-pointer · bonsai Q2_0 · max

**Failed: make test, hidden pointer tests after 1.4 h.** It was interrupted.

- run: `2026-12-03-1014-parson-json-pointer-single-max`, from suite `local`
- model: Ternary Bonsai 2.5 27B · Q2_0, profile `max` (128K window, q4_0 KV cache, effort high)
- mode: one session (`single`)
- problem: `parson-json-pointer` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.2.0, kilo 7.8.32, Apple M1 Pro · 16 GB

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | **fail** (exit 2) | make: *** [test] Error 1 |
| hidden pointer tests | **fail** (exit 1) | FAIL: parson.c does not compile as strict C89 |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 1, 1 failed |
| start-up | 4m56s per session until the first answer |
| speed | 4.8 tokens/s on average |
| tokens | 15.0K written, 47.7K read and 591.8K from the cache |
| context | at most 60.4K of 128K |
| tool calls | 23, 0 failed |
| memory | wired at most 13.4 GB, available at least 0.5 GB, swap +6.3 GB, worst pressure warn |

## Files

- changed by the agent: parson.c, parson.h
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
