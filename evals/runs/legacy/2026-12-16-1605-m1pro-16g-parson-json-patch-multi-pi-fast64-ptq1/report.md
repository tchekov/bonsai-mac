# parson-json-patch · bonsai PTQ1_0 · fast64-ptq1

**Failed: hidden patch tests after 24 min.** It was interrupted.

- run: `2026-12-16-1605-m1pro-16g-parson-json-patch-multi-pi-fast64-ptq1`, from suite `16g-profile-design`
- model: Ternary Bonsai 2.5 27B · PTQ1_0, profile `fast64-ptq1` (64K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `parson-json-patch` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.6.0, pi 1.8.0, llama-server prismml 12368 (cefef7c9d), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 362 |
| hidden patch tests | **fail** (exit 1) | FAIL: patch tests do not link (missing or misdeclared API?) |

## Sessions

| # | started | task | result | time | tools | peak ctx | t/s | wired | swap |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 16:06 | T0 | done | 22m06s | 21 | 30.1K  45% | 12.7 | 12.2 GB |  |
| 02 | 16:28 | T1 | interrupted | 1m47s | 2 | 4.3K   6% | 14.4 | 12.6 GB | +0.7 |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 2; 1/8 tasks done |
| time | 16 min writing, 7 min reading prompts, 0 min running tools |
| start-up | 49s per session until the first answer |
| speed | 12.0 tokens/s while writing; by context: 13.6 at 0–16K, 12.3 at 16–24K, 11.6 at 24–32K |
| tokens | 11.3K written, 19.6K read and 236.8K from the cache |
| context | at most 30.1K of 64K; full in 0 sessions |
| thinking | 89% of the text outside tool calls; the reasoning budget cut off 0 of 16 steps, the output limit 0 |
| tool calls | 23, 0 failed |
| memory | wired at most 12.6 GB, available at least 0.6 GB, swap +0.7 GB (at most 1.2 GB), model server 5.3 GB, worst pressure warn |

## Files

- changed by the agent: none
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
