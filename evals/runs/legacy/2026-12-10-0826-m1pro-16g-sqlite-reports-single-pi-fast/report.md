# sqlite-reports · bonsai Q2_0 · fast

**0 of 32 hidden tests passed after 21 min.** It was stopped: the context is nearly full (47.5K).

- run: `2026-12-10-0826-m1pro-16g-sqlite-reports-single-pi-fast`, from suite `16g-breadth`
- model: Ternary Bonsai 2.5 27B · Q2_0, profile `fast` (48K window, f16 KV cache, effort high)
- mode: one session (`single`), ends at a full context
- problem: `sqlite-reports` v1.0, from source @ `3f23894`
- versions: bonsai 0.5.1, pi 1.8.0, Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| hidden report tests | **fail** (exit 1) | report tests: 0 passed, 32 failed |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 1, 1 failed |
| time | 6 min writing, 15 min reading prompts, 0 min running tools |
| start-up | 1m10s per session until the first answer |
| speed | 7.2 tokens/s while writing; by context: 9.0 at 0–16K, 6.9 at 40–48K |
| tokens | 2.8K written, 44.8K read and 46.4K from the cache |
| context | at most 47.5K of 48K |
| thinking | 99% of the text outside tool calls; the reasoning budget cut off 1 of 4 steps, the output limit 0 |
| tool calls | 7, 0 failed |
| memory | wired at most 12.6 GB, available at least 0.7 GB, swap +0.0 GB (at most 0.5 GB), model server 4.2 GB, worst pressure warn |

## Files

- changed by the agent: none
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
