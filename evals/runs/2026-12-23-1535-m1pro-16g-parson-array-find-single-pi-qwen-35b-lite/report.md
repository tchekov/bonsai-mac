# parson-array-find · qwen-35b UD-IQ2_XXS · lite

**Not checked yet after 2 min.** It was interrupted, and its suite continues it. The checks run once it has ended.

- run: `2026-12-23-1535-m1pro-16g-parson-array-find-single-pi-qwen-35b-lite`, from suite `16g-probes`
- model: Qwen4 35B-A3B · UD-IQ2_XXS, profile `lite` (48K window, f16 KV cache, effort high)
- mode: one session (`single`), ends at a full context
- problem: `parson-array-find` v2.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.7.1, pi 1.11.0, llama-server 13368 (7b923e60a), Apple M1 Pro · 16 GB, macOS 26.7.3

## Numbers

| what | numbers |
| --- | --- |
| sessions | 1 |
| time | 0 min writing, 1 min reading prompts, 0 min running tools |
| start-up | 50s per session until the first answer |
| speed | 14.4 tokens/s while writing |
| tokens | 130 written, 2.6K read and 5.2K from the cache |
| context | at most 2.8K of 48K |
| thinking | 44% of the text; the reasoning budget cut off 0 of 3 steps, the output limit 0 |
| tool calls | 3, 0 failed |
| memory | wired at most 10.8 GB, available at least 1.6 GB, swap +0.0 GB (at most 0.4 GB), model server 1.9 GB, worst pressure normal |
| power, whole Mac | peak 28 W, average 28 W, 0.71 Wh |

## Files

- changed by the agent: none
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
