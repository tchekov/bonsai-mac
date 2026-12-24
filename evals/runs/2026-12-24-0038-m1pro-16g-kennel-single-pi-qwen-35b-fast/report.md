# kennel · qwen-35b UD-IQ2_XXS · fast

**Not solved: 1 of 3 critical requirements met after 21 min.** It was stopped: the context is nearly full (43.1K).

- missing: every dog on the sheet (16 of 36 tests), runs taken and free (6 of 52 tests)

- run: `2026-12-24-0038-m1pro-16g-kennel-single-pi-qwen-35b-fast`, from suite `16g-probes`
- model: Qwen4 35B-A3B · UD-IQ2_XXS, profile `fast` (48K window, f16 KV cache, effort high)
- mode: one session (`single`), ends at a full context
- problem: `kennel` v2.0, from source @ `ee02edd`
- versions: bonsai 0.8.0, pi 1.11.0, llama-server 13368 (7b923e60a), Apple M1 Pro · 16 GB, macOS 26.7.3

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
| time | 16 min writing, 5 min reading prompts, 0 min running tools |
| start-up | 36s per session until the first answer |
| speed | 19.3 tokens/s while writing; by context: 18.5 at 0–16K, 18.7 at 16–24K, 18.7 at 24–32K, 19.9 at 32–40K, 20.0 at 40–48K |
| tokens | 18.4K written, 24.7K read and 443.3K from the cache |
| context | at most 43.1K of 48K |
| thinking | 97% of the text; the reasoning budget cut off 1 of 24 steps, the output limit 0 |
| tool calls | 37, 1 failed |
| memory | wired at most 11.7 GB, available at least 1.0 GB, swap +0.0 GB (at most 0.0 GB), model server 1.9 GB, worst pressure warn |
| power, whole Mac | peak 33 W, average 29 W, 10 Wh |

## Files

- changed by the agent: none
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
