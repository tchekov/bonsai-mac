# semver-tests · qwen-35b UD-IQ2_XXS · fast

**48 of 50 hidden tests passed after 2.1 h.** The agent said it was finished.

- run: `2026-12-17-2319-m1pro-16g-semver-tests-multi-pi-qwen-35b-fast`, from suite `16g-variety`
- model: Qwen4 35B-A3B · UD-IQ2_XXS, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `semver-tests` v1.0, from source @ `523c9df`
- versions: bonsai 0.6.0, pi 1.8.0, llama-server 13368 (7b923e60a), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Ran 130 tests in 0.007s |
| hidden bugs caught | **fail** (exit 1) | semver checks: 48 passed, 2 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `█▃▄▅▄▅▆▅▅▅▅▅▇▇▆█▅` | 3m44s | 7m30s | 11m26s |
| peak ctx | `▄▁▂▄▂▅▅▄▅▅▄▆█▇▆█▆` | 11.4K | 18.1K | 23.7K |
| speed | `▇▅▄█▁▅▆█▇▄▅▅█▄▆▃▃` | 15.0 t/s | 16.9 t/s | 18.2 t/s |
| wired | `▂▂█▁▂▃▁▃▄▂▂▁▁▃▄▁▁` | 12.0 GB | 12.1 GB | 12.3 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | Thu 23:19 | T0 | done | 10m52s | 9 | 16.7K  33% | 17.8 | 12.1 GB |
| 02 | Thu 23:30 | T1 | done | 3m44s | 7 | 11.4K  23% | 17.0 | 12.1 GB |
| 03 | Thu 23:34 | T2 | done | 4m46s | 10 | 13.0K  26% | 16.6 | 12.3 GB |
| 04 | Thu 23:39 | T3 | done | 6m07s | 8 | 16.2K  33% | 18.0 | 12.0 GB |
| 05 | Thu 23:45 | T4 | done | 5m36s | 8 | 13.7K  27% | 15.0 | 12.0 GB |
| 06 | Thu 23:50 | T5 | done | 7m11s | 13 | 18.8K  38% | 17.1 | 12.1 GB |
| 07 | Thu 23:58 | T6 | done | 8m28s | 12 | 17.8K  36% | 17.2 | 12.0 GB |
| 08 | Fri 00:06 | T7 | done | 6m29s | 7 | 16.9K  34% | 18.1 | 12.1 GB |
| 09 | Fri 00:13 | T8 | done | 7m20s | 10 | 19.0K  38% | 17.7 | 12.1 GB |
| 10 | Fri 00:20 | T9 | done | 7m07s | 13 (1✗) | 17.7K  35% | 16.4 | 12.1 GB |
| 11 | Fri 00:27 | T10 | done | 7m02s | 10 | 15.9K  32% | 16.7 | 12.0 GB |
| 12 | Fri 00:34 | T11 | done | 7m14s | 13 | 19.6K  39% | 17.0 | 12.0 GB |
| 13 | Fri 00:41 | T12 | done | 9m51s | 14 (1✗) | 23.7K  48% | 18.2 | 12.0 GB |
| 14 | Fri 00:51 | T13 | done | 10m30s | 12 | 22.2K  45% | 16.2 | 12.1 GB |
| 15 | Fri 01:02 | T14 | done | 7m55s | 10 | 21.0K  42% | 17.4 | 12.1 GB |
| 16 | Fri 01:10 | T15 | done | 11m26s | 13 (2✗) | 23.7K  48% | 15.9 | 12.0 GB |
| 17 | Fri 01:21 | T16 | done | 5m45s | 9 | 20.2K  41% | 15.9 | 12.0 GB |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 17; 17/17 tasks done |
| time | 1.3 h writing, 51 min reading prompts, 0 min running tools |
| start-up | 54s per session until the first answer |
| speed | 17.3 tokens/s while writing; by context: 17.3 at 0–16K, 17.4 at 16–24K |
| tokens | 79.5K written, 240.5K read and 2.0M from the cache |
| context | at most 23.7K of 48K; full in 0 sessions |
| thinking | 86% of the text outside tool calls; the reasoning budget cut off 4 of 158 steps, the output limit 0 |
| tool calls | 178, 4 failed |
| memory | wired at most 12.3 GB, available at least 0.8 GB, swap +0.0 GB (at most 0.3 GB), model server 1.9 GB, worst pressure warn |
| power, whole Mac | peak 35 W, average 26 W, 55 Wh |

## Files

- changed by the agent: tests/test_semver.py
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
