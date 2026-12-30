# signup-a11y · glimmer UD-IQ2_XXS · fast

**35 of 35 hidden tests passed after 39 min.** The agent said it was finished.

- run: `2026-12-22-0430-m1pro-16g-signup-a11y-single-pi-glimmer-fast`, from suite `16g-single-session`
- model: Muse Glimmer 1.5 30B · UD-IQ2_XXS, profile `fast` (48K window, f16 KV cache, effort high)
- mode: one session (`single`), ends at a full context
- problem: `signup-a11y` v1.0, from source @ `5c4869a`
- versions: bonsai 0.7.1, pi 1.8.0, llama-server 13368 (7b923e60a), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| node tests | pass | ℹ tests 27 |
| hidden signup checks | pass | signup checks: 35 passed, 0 failed |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 1 |
| time | 37 min writing, 2 min reading prompts, 0 min running tools |
| start-up | 1m13s per session until the first answer |
| speed | 6.5 tokens/s while writing; by context: 6.5 at 0–16K, 6.4 at 16–24K |
| tokens | 14.5K written, 7.5K read and 168.5K from the cache |
| context | at most 21.9K of 48K |
| thinking | 94% of the text outside tool calls; the reasoning budget cut off 0 of 14 steps, the output limit 0 |
| tool calls | 19, 0 failed |
| memory | wired at most 12.4 GB, available at least 0.8 GB, swap +0.0 GB (at most 0.3 GB), model server 1.4 GB, worst pressure warn |
| power, whole Mac | peak 40 W, average 39 W, 26 Wh |

## Files

- changed by the agent: app.js, index.html, styles.css, test/validate.test.js, validate.js
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
