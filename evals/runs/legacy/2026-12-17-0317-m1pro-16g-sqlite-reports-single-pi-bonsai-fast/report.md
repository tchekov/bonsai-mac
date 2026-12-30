# sqlite-reports · bonsai PTQ1_0 · fast

**0 of 32 hidden tests passed after 22 min.** It was stopped: the context is nearly full (47.9K).

- run: `2026-12-17-0317-m1pro-16g-sqlite-reports-single-pi-bonsai-fast`, from suite `16g-single-session`
- model: Ternary Bonsai 2.5 27B · PTQ1_0, profile `fast` (48K window, f16 KV cache, effort high)
- mode: one session (`single`), ends at a full context
- problem: `sqlite-reports` v1.0, from source @ `3f23894`
- versions: bonsai 0.6.0, pi 1.8.0, llama-server prismml 12368 (cefef7c9d), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| hidden report tests | **fail** (exit 1) | report tests: 0 passed, 32 failed |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 1, 1 failed |
| time | 5 min writing, 17 min reading prompts, 0 min running tools |
| start-up | 1m16s per session until the first answer |
| speed | 10.4 tokens/s while writing |
| tokens | 2.9K written, 45.1K read and 46.9K from the cache |
| context | at most 47.9K of 48K |
| thinking | 100% of the text outside tool calls; the reasoning budget cut off 1 of 4 steps, the output limit 0 |
| tool calls | 8, 0 failed |
| memory | wired at most 10.9 GB, available at least 1.7 GB, swap +0.0 GB (at most 0.2 GB), model server 4.2 GB, worst pressure normal |

## Files

- changed by the agent: none
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
