# parson-json-patch · glimmer UD-IQ2_XXS · fast

**Failed: hidden patch tests after 39 min.** It was interrupted.

- run: `2026-12-23-0740-m1pro-16g-parson-json-patch-multi-pi-glimmer-fast`, from suite `16g-hard`
- model: Muse Glimmer 1.5 30B · UD-IQ2_XXS, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `parson-json-patch` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.7.1, pi 1.11.0, llama-server 13368 (7b923e60a), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 362 |
| hidden patch tests | **fail** (exit 1) | FAIL: patch tests do not link (missing or misdeclared API?) |

## Sessions

| # | started | task | result | time | tools | peak ctx | t/s | wired | swap |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 07:40 | T0 | done | 25m46s | 12 | 23.0K  46% | 6.7 | 13.1 GB | +0.3 |
| 02 | 08:06 | T1 | interrupted | 12m54s | 18 | 18.3K  37% | 6.8 | 12.8 GB |  |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 2; 1/8 tasks done |
| time | 27 min writing, 9 min reading prompts, 0 min running tools |
| start-up | 1m45s per session until the first answer |
| speed | 6.5 tokens/s while writing; by context: 6.6 at 0–16K, 6.4 at 16–24K |
| tokens | 10.6K written, 30.7K read and 214.8K from the cache |
| context | at most 23.0K of 48K; full in 0 sessions |
| thinking | 93% of the text outside tool calls; the reasoning budget cut off 0 of 18 steps, the output limit 0 |
| tool calls | 30, 0 failed |
| memory | wired at most 13.1 GB, available at least 0.5 GB, swap +0.3 GB (at most 1.5 GB), model server 1.4 GB, worst pressure warn |
| power, whole Mac | peak 41 W, average 39 W, 25 Wh |

## Files

- changed by the agent: parson.h
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
