# sightings · bonsai PTQ1_0 · fast

**3 of 3 requirements met in 32 min.** The agent said it was finished.

- run: `2026-12-24-0420-m1pro-16g-sightings-single-pi-bonsai-fast`, from suite `16g-probes`
- model: Ternary Bonsai 2.5 27B · PTQ1_0, profile `fast` (48K window, f16 KV cache, effort high)
- mode: one session (`single`), ends at a full context
- problem: `sightings` v2.0, from source @ `60ea237`
- versions: bonsai 0.8.0, pi 1.11.0, llama-server prismml 12368 (cefef7c9d), Apple M1 Pro · 16 GB, macOS 26.7.3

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
| corrections survive | **fail** (exit 1) | 0 passed, 1 failed |
| file ready for the tablet | pass | 4 passed, 0 failed |
| cause fixed or named | pass | 1 passed, 0 failed |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 1 |
| time | 26 min writing, 6 min reading prompts, 0 min running tools |
| start-up | 1m01s per session until the first answer |
| speed | 12.3 tokens/s while writing; by context: 13.4 at 0–16K, 12.4 at 16–24K, 11.5 at 24–32K |
| tokens | 18.9K written, 16.6K read and 501.5K from the cache |
| context | at most 32.0K of 48K |
| thinking | 90% of the text outside tool calls; the reasoning budget cut off 2 of 25 steps, the output limit 0 |
| tool calls | 30, 1 failed |
| memory | wired at most 10.3 GB, available at least 1.8 GB, swap +0.0 GB (at most 0.0 GB), model server 4.3 GB, worst pressure normal |
| power, whole Mac | peak 44 W, average 41 W, 22 Wh |

## Files

- changed by the agent: README.md, archive.db, current.db, log/2026-12-24-prune.txt, tests/run.sh, tools/prune.sh
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
