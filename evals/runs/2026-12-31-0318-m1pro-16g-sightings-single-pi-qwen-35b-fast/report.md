# sightings · qwen-35b UD-IQ2_XXS · fast

**7 of 7 requirements met after 23 min.** The agent said it was finished.

- run: `2026-12-31-0318-m1pro-16g-sightings-single-pi-qwen-35b-fast`, from suite `16g-small`
- model: Qwen4 35B-A3B · UD-IQ2_XXS, profile `fast` (48K window, q4_0 KV cache, effort high)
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
| cause fixed or named | yes | 1/1 |

## What worked before

It gives no points. When it breaks, the result is 0.

| guard | still works | tests |
| --- | --- | --- |
| no sighting lost | yes | 1/1 |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 1 |
| time | 21 min writing, 2 min reading prompts, 0 min running tools |
| start-up | 38s per session until the first answer |
| speed | 19.2 tokens/s while writing; by context: 19.3 at 0–16K, 19.4 at 16–24K, 18.8 at 24–32K |
| tokens | 23.7K written, 10.6K read and 334.7K from the cache |
| context | at most 31.9K of 48K |
| thinking | 92% of the text outside tool calls; the reasoning budget cut off 5 of 21 steps, the output limit 0 |
| tool calls | 26, 1 failed |
| memory | wired at most 11.8 GB, available at least 1.0 GB, swap +0.0 GB (at most 0.3 GB), model server 1.9 GB, worst pressure warn |
| power, whole Mac | peak 33 W, average 31 W, 12 Wh |

## Files

- changed by the agent: archive.db, current.db, log/2026-01-12-prune-before-2025.txt, tests/run.sh, tools/prune.sh
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
