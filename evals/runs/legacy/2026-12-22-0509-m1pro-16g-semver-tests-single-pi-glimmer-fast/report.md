# semver-tests · glimmer UD-IQ2_XXS · fast

**0 of 50 hidden tests passed after 60 min.** It was stopped: the context is nearly full (43.4K).

- run: `2026-12-22-0509-m1pro-16g-semver-tests-single-pi-glimmer-fast`, from suite `16g-single-session`
- model: Muse Glimmer 1.5 30B · UD-IQ2_XXS, profile `fast` (48K window, f16 KV cache, effort high)
- mode: one session (`single`), ends at a full context
- problem: `semver-tests` v1.0, from source @ `523c9df`
- versions: bonsai 0.7.1, pi 1.8.0, llama-server 13368 (7b923e60a), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Ran 0 tests in 0.000s |
| hidden bugs caught | **fail** (exit 1) | semver checks: 0 passed, 50 failed |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 1, 1 failed |
| time | 52 min writing, 8 min reading prompts, 0 min running tools |
| start-up | 1m24s per session until the first answer |
| speed | 6.4 tokens/s while writing; by context: 6.6 at 0–16K, 6.5 at 16–24K, 6.3 at 24–32K, 6.2 at 32–40K, 6.1 at 40–48K |
| tokens | 19.9K written, 23.5K read and 451.9K from the cache |
| context | at most 43.4K of 48K |
| thinking | 97% of the text outside tool calls; the reasoning budget cut off 0 of 22 steps, the output limit 0 |
| tool calls | 23, 0 failed |
| memory | wired at most 12.4 GB, available at least 0.8 GB, swap +0.0 GB (at most 0.3 GB), model server 1.4 GB, worst pressure warn |
| power, whole Mac | peak 40 W, average 39 W, 39 Wh |

## Files

- changed by the agent: none
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
