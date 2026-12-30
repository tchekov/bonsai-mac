# semver-tests · bonsai PTQ1_0 · fast

**24 of 50 hidden tests passed, but make test failed after 53 min.** It was stopped: the context is nearly full (44.0K).

- run: `2026-12-17-0407-m1pro-16g-semver-tests-single-pi-bonsai-fast`, from suite `16g-single-session`
- model: Ternary Bonsai 2.5 27B · PTQ1_0, profile `fast` (48K window, f16 KV cache, effort high)
- mode: one session (`single`), ends at a full context
- problem: `semver-tests` v1.0, from source @ `523c9df`
- versions: bonsai 0.6.0, pi 1.8.0, llama-server prismml 12368 (cefef7c9d), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | **fail** (exit 2) | Ran 61 tests in 0.002s |
| hidden bugs caught | **fail** (exit 1) | semver checks: 24 passed, 26 failed |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 1, 1 failed |
| time | 47 min writing, 6 min reading prompts, 0 min running tools |
| start-up | 56s per session until the first answer |
| speed | 11.7 tokens/s while writing; by context: 13.5 at 0–16K, 12.5 at 16–24K, 11.6 at 24–32K, 11.0 at 32–40K, 10.4 at 40–48K |
| tokens | 33.0K written, 15.9K read and 300.5K from the cache |
| context | at most 44.0K of 48K |
| thinking | 94% of the text outside tool calls; the reasoning budget cut off 3 of 15 steps, the output limit 0 |
| tool calls | 15, 6 failed |
| memory | wired at most 10.9 GB, available at least 1.3 GB, swap +0.0 GB (at most 0.2 GB), model server 4.3 GB, worst pressure normal |

## Files

- changed by the agent: tests/test_version.py
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
