# ledger-import · glimmer UD-IQ2_XXS · fast

**17 of 20 hidden tests passed after 55 min.** The agent said it was finished.

- run: `2026-12-24-0822-m1pro-16g-ledger-import-single-pi-glimmer-fast`, from suite `16g-probes`
- model: Muse Glimmer 1.5 30B · UD-IQ2_XXS, profile `fast` (48K window, f16 KV cache, effort high)
- mode: one session (`single`), ends at a full context
- problem: `ledger-import` v2.0, from source @ `456aa5b`
- versions: bonsai 0.8.0, pi 1.11.0, llama-server 13368 (7b923e60a), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Ran 8 tests in 0.009s |
| hidden import checks | **fail** (exit 1) | ledger checks: 17 passed, 3 failed |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 1 |
| time | 50 min writing, 5 min reading prompts, 0 min running tools |
| start-up | 57s per session until the first answer |
| speed | 6.4 tokens/s while writing; by context: 6.6 at 0–16K, 6.4 at 16–24K, 6.3 at 24–32K |
| tokens | 19.3K written, 16.6K read and 259.6K from the cache |
| context | at most 27.6K of 48K |
| thinking | 95% of the text outside tool calls; the reasoning budget cut off 0 of 17 steps, the output limit 0 |
| tool calls | 21, 1 failed |
| memory | wired at most 12.0 GB, available at least 0.9 GB, swap +0.0 GB (at most 0.0 GB), model server 1.4 GB, worst pressure warn |
| power, whole Mac | peak 40 W, average 38 W, 35 Wh |

## Files

- changed by the agent: README.md, ledger.py, tests/test_ledger.py
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
