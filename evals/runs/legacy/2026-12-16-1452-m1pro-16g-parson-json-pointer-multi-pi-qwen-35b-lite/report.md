# parson-json-pointer · qwen-35b UD-IQ2_XXS · lite

**Failed: hidden pointer tests after 1.2 h.** The agent said it was finished.

- run: `2026-12-16-1452-m1pro-16g-parson-json-pointer-multi-pi-qwen-35b-lite`, from suite `16g-profile-design`
- model: Qwen4 35B-A3B · UD-IQ2_XXS, profile `lite` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `parson-json-pointer` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.6.0, pi 1.8.0, llama-server 12977 (1579b0254), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 448 |
| hidden pointer tests | **fail** (exit 133) | ~/s/bonsai/evals/problems/parson-json-pointer/check/run.sh: line 16: 40031 Trac… |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `▃▅▃▄█▂` | 2m39s | 12m13s | 26m28s |
| peak ctx | `▂▅▃▅█▁` | 10.0K | 21.0K | 35.0K |
| speed | `▂▁▃▃▅█` | 15.0 t/s | 16.2 t/s | 17.9 t/s |
| wired | `▂▁█▂▆▂` | 10.4 GB | 10.6 GB | 11.1 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 14:52 | T0 | done | 8m06s | 11 | 14.8K  30% | 15.4 | 10.5 GB |
| 02 | 15:00 | T1 | done | 15m11s | 21 | 25.6K  52% | 15.0 | 10.4 GB |
| 03 | 15:15 | T2 | done | 8m24s | 12 | 16.2K  33% | 15.9 | 11.1 GB |
| 04 | 15:24 | T3 | done | 12m31s | 26 | 24.5K  49% | 16.0 | 10.5 GB |
| 05 | 15:36 | T4 | done | 26m28s | 27 (1✗) | 35.0K  71% | 16.8 | 10.9 GB |
| 06 | 16:03 | T5 | done | 2m39s | 5 | 10.0K  20% | 17.9 | 10.5 GB |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 6; 6/6 tasks done |
| time | 48 min writing, 25 min reading prompts, 0 min running tools |
| start-up | 26s per session until the first answer |
| speed | 17.2 tokens/s while writing; by context: 16.3 at 0–16K, 18.0 at 16–24K, 17.1 at 24–32K, 18.2 at 32–40K |
| tokens | 49.4K written, 87.2K read and 1.4M from the cache |
| context | at most 35.0K of 48K; full in 0 sessions |
| thinking | 92% of the text outside tool calls; the reasoning budget cut off 4 of 96 steps, the output limit 0 |
| tool calls | 102, 1 failed |
| memory | wired at most 11.1 GB, available at least 1.5 GB, swap +0.0 GB (at most 0.5 GB), model server 1.9 GB, worst pressure normal |

## Files

- changed by the agent: parson.c, parson.h, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
