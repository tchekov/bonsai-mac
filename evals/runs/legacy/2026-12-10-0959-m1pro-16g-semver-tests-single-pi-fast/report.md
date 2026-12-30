# semver-tests · bonsai Q2_0 · fast

**19 of 50 hidden tests passed, but make test failed after 39 min.** It was interrupted.

- run: `2026-12-10-0959-m1pro-16g-semver-tests-single-pi-fast`, from suite `16g-breadth`
- model: Ternary Bonsai 2.5 27B · Q2_0, profile `fast` (48K window, f16 KV cache, effort high)
- mode: one session (`single`), ends at a full context
- problem: `semver-tests` v1.0, from source @ `523c9df`
- versions: bonsai 0.5.1, pi 1.8.0, Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | **fail** (exit 2) | Ran 44 tests in 0.002s |
| hidden bugs caught | **fail** (exit 1) | semver checks: 19 passed, 31 failed |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 1 |
| time | 32 min writing, 6 min reading prompts, 0 min running tools |
| start-up | 51s per session until the first answer |
| speed | 8.2 tokens/s while writing; by context: 8.5 at 0–16K, 8.1 at 16–24K, 7.9 at 24–32K |
| tokens | 15.9K written, 19.1K read and 116.3K from the cache |
| context | at most 24.8K of 48K |
| thinking | 98% of the text outside tool calls; the reasoning budget cut off 3 of 10 steps, the output limit 0 |
| tool calls | 13, 4 failed |
| memory | wired at most 12.8 GB, available at least 0.6 GB, swap +0.2 GB (at most 0.7 GB), model server 4.3 GB, worst pressure warn |

## Files

- changed by the agent: tests/test_version_parse.py, tests/test_version_precedence.py
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
