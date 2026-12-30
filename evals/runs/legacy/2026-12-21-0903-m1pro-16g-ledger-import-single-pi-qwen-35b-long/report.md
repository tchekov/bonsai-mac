# ledger-import · qwen-35b UD-IQ2_XXS · long

**18 of 20 hidden tests passed after 24 min.** The agent said it was finished.

- run: `2026-12-21-0903-m1pro-16g-ledger-import-single-pi-qwen-35b-long`, from suite `16g-repeats`
- model: Qwen4 35B-A3B · UD-IQ2_XXS, profile `long` (96K window, q4_0 KV cache, effort high)
- mode: one session (`single`), ends at a full context
- problem: `ledger-import` v1.0, from source @ `456aa5b`
- versions: bonsai 0.7.1, pi 1.8.0, llama-server 13368 (7b923e60a), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Ran 8 tests in 0.016s |
| hidden import checks | **fail** (exit 1) | ledger checks: 18 passed, 2 failed |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 1 |
| time | 20 min writing, 3 min reading prompts, 0 min running tools |
| start-up | 28s per session until the first answer |
| speed | 18.9 tokens/s while writing; by context: 20.5 at 0–16K, 17.9 at 16–24K, 18.6 at 24–32K, 18.2 at 32–40K |
| tokens | 22.9K written, 16.7K read and 414.2K from the cache |
| context | at most 33.0K of 96K |
| thinking | 91% of the text outside tool calls; the reasoning budget cut off 3 of 23 steps, the output limit 0 |
| tool calls | 31, 2 failed |
| memory | wired at most 10.8 GB, available at least 1.4 GB, swap +0.0 GB (at most 0.1 GB), model server 1.4 GB, worst pressure warn |
| power, whole Mac | peak 35 W, average 32 W, 12 Wh |

## Files

- changed by the agent: README.md, ledger.py, tests/test_ledger.py
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
