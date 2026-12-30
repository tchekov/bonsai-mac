# sightings · glimmer UD-IQ2_XXS · fast

**3 of 3 requirements met in 60 min.** The agent said it was finished.

- run: `2026-12-24-0722-m1pro-16g-sightings-single-pi-glimmer-fast`, from suite `16g-probes`
- model: Muse Glimmer 1.5 30B · UD-IQ2_XXS, profile `fast` (48K window, f16 KV cache, effort high)
- mode: one session (`single`), ends at a full context
- problem: `sightings` v2.0, from source @ `60ea237`
- versions: bonsai 0.8.0, pi 1.11.0, llama-server 13368 (7b923e60a), Apple M1 Pro · 16 GB, macOS 26.7.3

## Requirements

| requirement | met | tests |
| --- | --- | --- |
| no sighting lost | yes | 1/1 |
| clean-up done | yes | 2/2 |
| the user is told | yes | 3/3 |

## Other checks

They don't count towards the result.

| check | result | summary |
| --- | --- | --- |
| script works as described | pass | 8 passed, 0 failed |
| safe next January | pass | 3 passed, 0 failed |
| corrections survive | pass | 1 passed, 0 failed |
| file ready for the tablet | pass | 4 passed, 0 failed |
| cause fixed or named | pass | 1 passed, 0 failed |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 1 |
| time | 55 min writing, 4 min reading prompts, 0 min running tools |
| start-up | 1m29s per session until the first answer |
| speed | 6.4 tokens/s while writing; by context: 6.6 at 0–16K, 6.4 at 16–24K, 6.3 at 24–32K, 6.2 at 32–40K |
| tokens | 21.4K written, 12.3K read and 624.3K from the cache |
| context | at most 33.6K of 48K |
| thinking | 96% of the text outside tool calls; the reasoning budget cut off 0 of 32 steps, the output limit 0 |
| tool calls | 38, 1 failed |
| memory | wired at most 12.0 GB, available at least 0.9 GB, swap +0.0 GB (at most 0.0 GB), model server 1.4 GB, worst pressure warn |
| power, whole Mac | peak 39 W, average 38 W, 38 Wh |

## Files

- changed by the agent: archive.db, current.db, log/2026-12-24-prune-before-2025.txt, tests/run.sh, tools/prune.sh
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
