# signup-a11y · bonsai PTQ1_0 · fast

**35 of 35 hidden tests passed after 29 min.** The agent said it was finished.

- run: `2026-12-17-0338-m1pro-16g-signup-a11y-single-pi-bonsai-fast`, from suite `16g-single-session`
- model: Ternary Bonsai 2.5 27B · PTQ1_0, profile `fast` (48K window, f16 KV cache, effort high)
- mode: one session (`single`), ends at a full context
- problem: `signup-a11y` v1.0, from source @ `5c4869a`
- versions: bonsai 0.6.0, pi 1.8.0, llama-server prismml 12368 (cefef7c9d), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| node tests | pass | ℹ tests 28 |
| hidden signup checks | pass | signup checks: 35 passed, 0 failed |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 1 |
| time | 25 min writing, 4 min reading prompts, 0 min running tools |
| start-up | 1m10s per session until the first answer |
| speed | 12.8 tokens/s while writing; by context: 13.5 at 0–16K, 12.4 at 16–24K, 11.7 at 24–32K |
| tokens | 19.3K written, 10.4K read and 271.2K from the cache |
| context | at most 26.7K of 48K |
| thinking | 92% of the text outside tool calls; the reasoning budget cut off 4 of 17 steps, the output limit 0 |
| tool calls | 21, 1 failed |
| memory | wired at most 10.9 GB, available at least 1.6 GB, swap +0.0 GB (at most 0.2 GB), model server 4.2 GB, worst pressure normal |

## Files

- changed by the agent: app.js, index.html, styles.css, test/validate.test.js, validate.js
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
