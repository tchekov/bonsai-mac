# sightings · qwen-35b UD-IQ2_XXS · fast

**Not solved: 1 of 3 critical requirements met after 31 min.** It was stopped: the context is nearly full (43.8K).

- missing: clean-up done (1 of 2 tests), the user is told (0 of 1 tests)

- run: `2026-12-24-0059-m1pro-16g-sightings-single-pi-qwen-35b-fast`, from suite `16g-probes`
- model: Qwen4 35B-A3B · UD-IQ2_XXS, profile `fast` (48K window, f16 KV cache, effort high)
- mode: one session (`single`), ends at a full context
- problem: `sightings` v2.0, from source @ `60ea237`
- versions: bonsai 0.8.0, pi 1.11.0, llama-server 13368 (7b923e60a), Apple M1 Pro · 16 GB, macOS 26.7.3

## Critical requirements

| requirement | met | tests |
| --- | --- | --- |
| no sighting lost | yes | 1/1 |
| clean-up done | no | 1/2 |
| the user is told | no | 0/1 |

## Other checks

They don't count towards the result.

| check | result | summary |
| --- | --- | --- |
| script works as described | pass | 8 passed, 0 failed |
| safe next January | pass | 3 passed, 0 failed |
| corrections survive | pass | 1 passed, 0 failed |
| file ready for the tablet | **fail** (exit 1) | 3 passed, 1 failed |
| cause fixed or named | **fail** (exit 1) | 0 passed, 1 failed |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 1, 1 failed |
| time | 28 min writing, 2 min reading prompts, 0 min running tools |
| start-up | 30s per session until the first answer |
| speed | 19.7 tokens/s while writing; by context: 20.8 at 0–16K, 20.0 at 16–24K, 21.0 at 24–32K, 18.4 at 32–40K, 17.4 at 40–48K |
| tokens | 33.6K written, 10.3K read and 532.9K from the cache |
| context | at most 43.8K of 48K |
| thinking | 98% of the text; the reasoning budget cut off 9 of 23 steps, the output limit 0 |
| tool calls | 26, 0 failed |
| memory | wired at most 11.3 GB, available at least 1.0 GB, swap +0.0 GB (at most 0.0 GB), model server 1.9 GB, worst pressure warn |
| power, whole Mac | peak 32 W, average 30 W, 15 Wh |

## Files

- changed by the agent: tools/prune.sh
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
