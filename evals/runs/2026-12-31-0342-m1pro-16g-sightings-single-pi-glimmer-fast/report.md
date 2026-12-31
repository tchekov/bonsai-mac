# sightings · glimmer UD-IQ2_XXS · fast

**6 of 7 requirements met after 41 min.** The agent said it was finished.

- missing: cause fixed or named (0 of 1 tests)

- run: `2026-12-31-0342-m1pro-16g-sightings-single-pi-glimmer-fast`, from suite `16g-small`
- model: Muse Glimmer 1.5 30B · UD-IQ2_XXS, profile `fast` (48K window, f16 KV cache, effort high)
- mode: one session (`single`), ends at a full context
- problem: `sightings` v2.1, from source @ `60ea237`
- versions: bonsai 0.9.0, pi 1.11.0, llama-server 13580 (5e6424ef9), Apple M1 Pro · 16 GB, macOS 26.7.3

## Requirements

| requirement | met | tests |
| --- | --- | --- |
| clean-up done | yes | 2/2 |
| the user is told | yes | 3/3 |
| script works as described | yes | 8/8 |
| safe next January | yes | 3/3 |
| corrections survive | yes | 2/2 |
| file ready for the tablet | yes | 4/4 |
| cause fixed or named | no | 0/1 |

## What worked before

It gives no points. When it breaks, the result is 0.

| guard | still works | tests |
| --- | --- | --- |
| no sighting lost | yes | 1/1 |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 1 |
| time | 37 min writing, 4 min reading prompts, 0 min running tools |
| start-up | 1m29s per session until the first answer |
| speed | 6.4 tokens/s while writing; by context: 6.5 at 0–16K, 6.3 at 16–24K, 6.2 at 24–32K |
| tokens | 14.0K written, 11.8K read and 400.1K from the cache |
| context | at most 25.8K of 48K |
| thinking | 94% of the text outside tool calls; the reasoning budget cut off 0 of 27 steps, the output limit 0 |
| tool calls | 33, 1 failed |
| memory | wired at most 12.2 GB, available at least 0.8 GB, swap +0.0 GB (at most 0.3 GB), model server 1.4 GB, worst pressure warn |
| power, whole Mac | peak 42 W, average 39 W, 27 Wh |

## Files

- changed by the agent: current.db, log/2026-01-12-prune.txt, tools/prune.sh
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
