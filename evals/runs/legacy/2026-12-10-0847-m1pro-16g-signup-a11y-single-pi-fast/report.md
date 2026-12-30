# signup-a11y · bonsai Q2_0 · fast

**35 of 35 hidden tests passed after 1.2 h.** The agent said it was finished.

- run: `2026-12-10-0847-m1pro-16g-signup-a11y-single-pi-fast`, from suite `16g-breadth`
- model: Ternary Bonsai 2.5 27B · Q2_0, profile `fast` (48K window, f16 KV cache, effort high)
- mode: one session (`single`), ends at a full context
- problem: `signup-a11y` v1.0, from source @ `5c4869a`
- versions: bonsai 0.5.1, pi 1.8.0, Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| node tests | pass | ℹ tests 25 |
| hidden signup checks | pass | signup checks: 35 passed, 0 failed |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 1 |
| time | 1.1 h writing, 6 min reading prompts, 0 min running tools |
| start-up | 1m12s per session until the first answer |
| speed | 7.9 tokens/s while writing; by context: 8.5 at 0–16K, 8.1 at 16–24K, 7.7 at 24–32K, 7.4 at 32–40K, 7.2 at 40–48K |
| tokens | 31.7K written, 16.7K read and 832.6K from the cache |
| context | at most 42.7K of 48K |
| thinking | 92% of the text outside tool calls; the reasoning budget cut off 3 of 32 steps, the output limit 0 |
| tool calls | 40, 5 failed |
| memory | wired at most 12.6 GB, available at least 0.6 GB, swap +0.2 GB (at most 0.6 GB), model server 4.3 GB, worst pressure warn |

## Files

- changed by the agent: app.js, index.html, styles.css, test/validate.test.js, validate.js
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
