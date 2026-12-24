# kennel · bonsai PTQ1_0 · fast

**Not solved: 1 of 3 critical requirements met after 30 min.** It was stopped: the context is nearly full (43.6K).

- missing: every dog on the sheet (16 of 36 tests), runs taken and free (6 of 52 tests)

- run: `2026-12-24-0350-m1pro-16g-kennel-single-pi-bonsai-fast`, from suite `16g-probes`
- model: Ternary Bonsai 2.5 27B · PTQ1_0, profile `fast` (48K window, f16 KV cache, effort high)
- mode: one session (`single`), ends at a full context
- problem: `kennel` v2.0, from source @ `ee02edd`
- versions: bonsai 0.8.0, pi 1.11.0, llama-server prismml 12368 (cefef7c9d), Apple M1 Pro · 16 GB, macOS 26.7.3

## Critical requirements

| requirement | met | tests |
| --- | --- | --- |
| every dog on the sheet | no | 16/36 |
| runs taken and free | no | 6/52 |
| everything else as before | yes | 148/148 |

## Other checks

They don't count towards the result.

| check | result | summary |
| --- | --- | --- |
| departures and hand-over notes | **fail** (exit 1) | 26 passed, 43 failed |
| added test | **fail** (exit 1) | 0 passed, 1 failed |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 1, 1 failed |
| time | 18 min writing, 11 min reading prompts, 0 min running tools |
| start-up | 56s per session until the first answer |
| speed | 10.8 tokens/s while writing; by context: 11.6 at 24–32K, 10.8 at 32–40K, 10.3 at 40–48K |
| tokens | 11.7K written, 31.9K read and 466.4K from the cache |
| context | at most 43.6K of 48K |
| thinking | 97% of the text; the reasoning budget cut off 3 of 18 steps, the output limit 0 |
| tool calls | 29, 0 failed |
| memory | wired at most 10.5 GB, available at least 1.8 GB, swap +0.0 GB (at most 0.0 GB), model server 4.3 GB, worst pressure normal |
| power, whole Mac | peak 44 W, average 39 W, 19 Wh |

## Files

- changed by the agent: none
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
