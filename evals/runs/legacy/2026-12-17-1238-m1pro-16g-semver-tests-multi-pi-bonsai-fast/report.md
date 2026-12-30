# semver-tests · bonsai PTQ1_0 · fast

**47 of 50 hidden tests passed after 2.4 h.** The agent said it was finished.

- run: `2026-12-17-1238-m1pro-16g-semver-tests-multi-pi-bonsai-fast`, from suite `16g-variety`
- model: Ternary Bonsai 2.5 27B · PTQ1_0, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `semver-tests` v1.0, from source @ `523c9df`
- versions: bonsai 0.6.0, pi 1.8.0, llama-server prismml 12368 (cefef7c9d), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Ran 226 tests in 0.008s |
| hidden bugs caught | **fail** (exit 1) | semver checks: 47 passed, 3 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `▄▄▄▃█▆▅█▄▂` | 3m46s | 14m36s | 27m21s |
| peak ctx | `▃▃▃▂▇▅▄█▄▁` | 11.5K | 20.9K | 32.9K |
| speed | `▆▅▆▇▁▄▄▁▅█` | 12.3 t/s | 13.0 t/s | 13.6 t/s |
| wired | `▂▂▃▆▂▁▂█▅▁` | 10.8 GB | 11.1 GB | 11.7 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 12:38 | T0 | done | 12m05s | 10 | 18.6K  37% | 13.3 | 10.9 GB |
| 02 | 12:50 | T1 | done | 12m20s | 17 | 18.7K  38% | 13.0 | 10.9 GB |
| 03 | 13:03 | T2 | done | 11m53s | 15 | 17.2K  35% | 13.1 | 11.0 GB |
| 04 | 13:14 | T3 | done | 6m54s | 9 | 14.2K  28% | 13.4 | 11.4 GB |
| 05 | 13:21 | T4 | done | 26m09s | 19 (1✗) | 30.0K  61% | 12.3 | 11.0 GB |
| 06 | 13:48 | T5 | done | 17m46s | 18 | 23.6K  48% | 12.8 | 10.9 GB |
| 07 | 14:05 | T6 | done | 14m25s | 15 | 21.5K  43% | 12.9 | 11.0 GB |
| 08 | 14:20 | T7 | done | 27m21s | 18 | 32.9K  66% | 12.3 | 11.7 GB |
| 09 | 14:47 | T8 | done | 13m17s | 12 | 21.0K  42% | 13.0 | 11.3 GB |
| 10 | 15:00 | T9 | done | 3m46s | 8 | 11.5K  23% | 13.6 | 10.8 GB |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 10; 10/10 tasks done |
| time | 1.8 h writing, 39 min reading prompts, 0 min running tools |
| start-up | 21s per session until the first answer |
| speed | 12.6 tokens/s while writing; by context: 13.3 at 0–16K, 12.5 at 16–24K, 11.7 at 24–32K, 11.1 at 32–40K |
| tokens | 80.7K written, 113.2K read and 1.6M from the cache |
| context | at most 32.9K of 48K; full in 0 sessions |
| thinking | 91% of the text outside tool calls; the reasoning budget cut off 10 of 110 steps, the output limit 0 |
| tool calls | 141, 1 failed |
| memory | wired at most 11.7 GB, available at least 1.1 GB, swap +0.0 GB (at most 0.3 GB), model server 4.3 GB, worst pressure warn |

## Files

- changed by the agent: tests/test_bump.py, tests/test_precedence.py, tests/test_range_comparators.py, tests/test_range_hyphen.py, tests/test_range_prerelease.py, tests/test_range_tilde_caret.py, tests/test_satisfying.py, tests/test_version.py
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
