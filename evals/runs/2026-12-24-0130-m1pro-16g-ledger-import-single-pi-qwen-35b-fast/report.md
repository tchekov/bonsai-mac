# ledger-import · qwen-35b UD-IQ2_XXS · fast

**15 of 20 hidden tests passed after 30 min.** It was stopped: the context is nearly full (43.4K).

- run: `2026-12-24-0130-m1pro-16g-ledger-import-single-pi-qwen-35b-fast`, from suite `16g-probes`
- model: Qwen4 35B-A3B · UD-IQ2_XXS, profile `fast` (48K window, f16 KV cache, effort high)
- mode: one session (`single`), ends at a full context
- problem: `ledger-import` v2.0, from source @ `456aa5b`
- versions: bonsai 0.8.0, pi 1.11.0, llama-server 13368 (7b923e60a), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Ran 11 tests in 0.020s |
| hidden import checks | **fail** (exit 1) | ledger checks: 15 passed, 5 failed |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 1, 1 failed |
| time | 25 min writing, 5 min reading prompts, 0 min running tools |
| start-up | 30s per session until the first answer |
| speed | 20.9 tokens/s while writing; by context: 21.2 at 0–16K, 21.3 at 16–24K, 20.9 at 24–32K, 20.7 at 32–40K, 19.9 at 40–48K |
| tokens | 31.8K written, 24.2K read and 787.4K from the cache |
| context | at most 43.4K of 48K |
| thinking | 98% of the text outside tool calls; the reasoning budget cut off 4 of 30 steps, the output limit 0 |
| tool calls | 33, 2 failed |
| memory | wired at most 11.3 GB, available at least 1.1 GB, swap +0.0 GB (at most 0.0 GB), model server 1.9 GB, worst pressure warn |
| power, whole Mac | peak 32 W, average 30 W, 15 Wh |

## Files

- changed by the agent: ledger.py, tests/test_ledger.py
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
