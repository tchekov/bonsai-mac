# parson-json-patch · qwen-35b UD-IQ2_XXS · fast-qwen-35b

**Failed: hidden patch tests after 16 min.** It was interrupted.

- run: `2026-12-16-0629-m1pro-16g-parson-json-patch-multi-pi-fast-qwen-35b`, from suite `16g-profile-design`
- model: Qwen4 35B-A3B · UD-IQ2_XXS, profile `fast-qwen-35b` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `parson-json-patch` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.6.0, pi 1.8.0, llama-server 12977 (1579b0254), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 362 |
| hidden patch tests | **fail** (exit 1) | FAIL: patch tests do not link (missing or misdeclared API?) |

## Sessions

| # | started | task | result | time | tools | peak ctx | t/s | wired |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 06:29 | T0 | done | 11m46s | 20 | 27.9K  56% | 19.7 | 12.4 GB |
| 02 | 06:41 | T1 | interrupted | 3m52s | 8 | 14.6K  29% | 17.1 | 12.6 GB |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 2; 1/11 tasks done |
| time | 10 min writing, 5 min reading prompts, 0 min running tools |
| start-up | 30s per session until the first answer |
| speed | 19.5 tokens/s while writing; by context: 18.2 at 0–16K, 19.3 at 16–24K, 20.3 at 24–32K |
| tokens | 11.2K written, 27.9K read and 277.9K from the cache |
| context | at most 27.9K of 48K; full in 0 sessions |
| thinking | 92% of the text outside tool calls; the reasoning budget cut off 2 of 22 steps, the output limit 0 |
| tool calls | 28, 0 failed |
| memory | wired at most 12.6 GB, available at least 0.7 GB, swap +0.0 GB (at most 0.9 GB), model server 1.8 GB, worst pressure warn |

## Files

- changed by the agent: none
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
