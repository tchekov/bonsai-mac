# parson-array-find · glimmer UD-IQ2_XXS · fast

**15 of 15 hidden tests passed after 57 min.** The agent said it was finished.

- run: `2026-12-21-2313-m1pro-16g-parson-array-find-multi-pi-glimmer-fast`, from suite `16g-defaults`
- model: Muse Glimmer 1.5 30B · UD-IQ2_XXS, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `parson-array-find` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.7.1, pi 1.8.0, llama-server 13368 (7b923e60a), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 419 |
| hidden find tests | pass | find tests: 15 passed, 0 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `▆▅▅█` | 10m55s | 14m08s | 19m59s |
| peak ctx | `▂▁▂█` | 17.1K | 18.2K | 20.3K |
| speed | `▃▁█▁` | 6.8 t/s | 6.9 t/s | 7.2 t/s |
| wired | `▂▁▁█` | 11.9 GB | 12.1 GB | 12.6 GB |
| swap | `▁▁▁█` | +0.0 GB | +0.0 GB | +0.1 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired | swap |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 23:13 | T0 | done | 14m32s | 14 | 17.6K  35% | 6.9 | 12.0 GB |  |
| 02 | 23:27 | T1 | done | 10m55s | 17 | 17.1K  34% | 6.8 | 11.9 GB |  |
| 03 | 23:38 | T2 | done | 11m06s | 10 | 17.8K  36% | 7.2 | 11.9 GB |  |
| 04 | 23:49 | T3 | done | 19m59s | 15 | 20.3K  41% | 6.8 | 12.6 GB | +0.1 |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 4; 4/4 tasks done |
| time | 32 min writing, 24 min reading prompts, 0 min running tools |
| start-up | 1m45s per session until the first answer |
| speed | 6.5 tokens/s while writing; by context: 6.6 at 0–16K, 6.4 at 16–24K |
| tokens | 12.5K written, 79.9K read and 420.1K from the cache |
| context | at most 20.3K of 48K; full in 0 sessions |
| thinking | 87% of the text outside tool calls; the reasoning budget cut off 0 of 38 steps, the output limit 0 |
| tool calls | 56, 0 failed |
| memory | wired at most 12.6 GB, available at least 0.6 GB, swap +0.1 GB (at most 0.1 GB), model server 1.4 GB, worst pressure warn |
| power, whole Mac | peak 47 W, average 39 W, 36 Wh |

## Files

- changed by the agent: parson.c, parson.h, tests.c
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
