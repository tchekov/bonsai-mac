# semver-tests · qwen-35b UD-IQ2_XXS · fast

**50 of 50 hidden tests passed after 36 min.** It was stopped: the context is nearly full (43.7K).

- run: `2026-12-17-0606-m1pro-16g-semver-tests-single-pi-qwen-35b-fast`, from suite `16g-single-session`
- model: Qwen4 35B-A3B · UD-IQ2_XXS, profile `fast` (48K window, f16 KV cache, effort high)
- mode: one session (`single`), ends at a full context
- problem: `semver-tests` v1.0, from source @ `523c9df`
- versions: bonsai 0.6.0, pi 1.8.0, llama-server 13368 (7b923e60a), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Ran 98 tests in 0.004s |
| hidden bugs caught | pass | semver checks: 50 passed, 0 failed |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 1, 1 failed |
| time | 32 min writing, 3 min reading prompts, 0 min running tools |
| start-up | 39s per session until the first answer |
| speed | 16.9 tokens/s while writing; by context: 18.4 at 0–16K, 17.1 at 16–24K, 15.7 at 24–32K, 15.7 at 32–40K, 17.5 at 40–48K |
| tokens | 32.9K written, 13.0K read and 649.1K from the cache |
| context | at most 43.7K of 48K |
| thinking | 98% of the text outside tool calls; the reasoning budget cut off 2 of 27 steps, the output limit 0 |
| tool calls | 30, 2 failed |
| memory | wired at most 12.0 GB, available at least 0.7 GB, swap +0.0 GB (at most 0.2 GB), model server 1.9 GB, worst pressure warn |

## Files

- changed by the agent: tests/test_picking.py, tests/test_range.py, tests/test_version.py
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
