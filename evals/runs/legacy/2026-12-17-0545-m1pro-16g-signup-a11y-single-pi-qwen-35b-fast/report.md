# signup-a11y · qwen-35b UD-IQ2_XXS · fast

**35 of 35 hidden tests passed after 21 min.** The agent said it was finished.

- run: `2026-12-17-0545-m1pro-16g-signup-a11y-single-pi-qwen-35b-fast`, from suite `16g-single-session`
- model: Qwen4 35B-A3B · UD-IQ2_XXS, profile `fast` (48K window, f16 KV cache, effort high)
- mode: one session (`single`), ends at a full context
- problem: `signup-a11y` v1.0, from source @ `5c4869a`
- versions: bonsai 0.6.0, pi 1.8.0, llama-server 13368 (7b923e60a), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| node tests | pass | ℹ tests 13 |
| hidden signup checks | pass | signup checks: 35 passed, 0 failed |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 1 |
| time | 19 min writing, 2 min reading prompts, 0 min running tools |
| start-up | 48s per session until the first answer |
| speed | 16.8 tokens/s while writing; by context: 18.1 at 0–16K, 16.0 at 16–24K, 16.2 at 24–32K |
| tokens | 19.3K written, 9.3K read and 386.8K from the cache |
| context | at most 28.6K of 48K |
| thinking | 90% of the text outside tool calls; the reasoning budget cut off 2 of 23 steps, the output limit 0 |
| tool calls | 28, 0 failed |
| memory | wired at most 12.1 GB, available at least 0.7 GB, swap +0.0 GB (at most 0.2 GB), model server 1.9 GB, worst pressure warn |

## Files

- changed by the agent: app.js, index.html, styles.css, test/validate.test.js, validate.js
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
