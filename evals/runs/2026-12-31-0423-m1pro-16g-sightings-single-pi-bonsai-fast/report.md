# sightings · bonsai PTQ1_0 · fast

**6 of 7 requirements met after 44 min.** The agent said it was finished.

- missing: corrections survive (1 of 2 tests)

- run: `2026-12-31-0423-m1pro-16g-sightings-single-pi-bonsai-fast`, from suite `16g-small`
- model: Ternary Bonsai 2.5 27B · PTQ1_0, profile `fast` (48K window, f16 KV cache, effort high)
- mode: one session (`single`), ends at a full context
- problem: `sightings` v2.1, from source @ `60ea237`
- versions: bonsai 0.9.0, pi 1.11.0, llama-server prismml 12368 (cefef7c9d), Apple M1 Pro · 16 GB, macOS 26.7.3

## Requirements

| requirement | met | tests |
| --- | --- | --- |
| clean-up done | yes | 2/2 |
| the user is told | yes | 3/3 |
| script works as described | yes | 8/8 |
| safe next January | yes | 3/3 |
| corrections survive | no | 1/2 |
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
| time | 39 min writing, 5 min reading prompts, 0 min running tools |
| start-up | 1m02s per session until the first answer |
| speed | 12.0 tokens/s while writing; by context: 13.5 at 0–16K, 12.3 at 16–24K, 11.5 at 24–32K, 10.8 at 32–40K, 10.3 at 40–48K |
| tokens | 27.9K written, 12.9K read and 705.9K from the cache |
| context | at most 40.7K of 48K |
| thinking | 94% of the text outside tool calls; the reasoning budget cut off 4 of 33 steps, the output limit 0 |
| tool calls | 45, 1 failed |
| memory | wired at most 10.6 GB, available at least 1.9 GB, swap +0.0 GB (at most 0.3 GB), model server 4.3 GB, worst pressure normal |
| power, whole Mac | peak 45 W, average 43 W, 31 Wh |

## Files

- changed by the agent: README.md, archive.db, current.db, log/2026-12-31-prune-before-2025.txt, tests/run.sh, tools/prune.sh
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
