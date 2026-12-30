# ledger-import · bonsai PTQ1_0 · fast

**14 of 20 hidden tests passed after 29 min.** The agent said it was finished.

- run: `2026-12-24-0451-m1pro-16g-ledger-import-single-pi-bonsai-fast`, from suite `16g-probes`
- model: Ternary Bonsai 2.5 27B · PTQ1_0, profile `fast` (48K window, f16 KV cache, effort high)
- mode: one session (`single`), ends at a full context
- problem: `ledger-import` v2.0, from source @ `456aa5b`
- versions: bonsai 0.8.0, pi 1.11.0, llama-server prismml 12368 (cefef7c9d), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Ran 3 tests in 0.011s |
| hidden import checks | **fail** (exit 1) | ledger checks: 14 passed, 6 failed |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 1 |
| time | 26 min writing, 4 min reading prompts, 0 min running tools |
| start-up | 1m03s per session until the first answer |
| speed | 12.7 tokens/s while writing; by context: 13.6 at 0–16K, 12.4 at 16–24K, 11.5 at 24–32K |
| tokens | 19.5K written, 10.7K read and 342.6K from the cache |
| context | at most 30.1K of 48K |
| thinking | 90% of the text outside tool calls; the reasoning budget cut off 3 of 20 steps, the output limit 0 |
| tool calls | 23, 4 failed |
| memory | wired at most 10.3 GB, available at least 1.9 GB, swap +0.0 GB (at most 0.0 GB), model server 4.3 GB, worst pressure normal |
| power, whole Mac | peak 44 W, average 42 W, 21 Wh |

## Files

- changed by the agent: ledger.py
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
