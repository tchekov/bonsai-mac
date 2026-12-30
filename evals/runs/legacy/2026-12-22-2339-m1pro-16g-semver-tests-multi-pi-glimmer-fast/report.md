# semver-tests · glimmer UD-IQ2_XXS · fast

**50 of 50 hidden tests passed after 5.4 h.** The agent said it was finished.

- run: `2026-12-22-2339-m1pro-16g-semver-tests-multi-pi-glimmer-fast`, from suite `16g-variety`
- model: Muse Glimmer 1.5 30B · UD-IQ2_XXS, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `semver-tests` v1.0, from source @ `523c9df`
- versions: bonsai 0.7.1, pi 1.11.0, llama-server 13368 (7b923e60a), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Ran 250 tests in 0.043s |
| hidden bugs caught | pass | semver checks: 50 passed, 0 failed |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `▄▅▇▇▅▆▆█▇▅█▆▇` | 16m01s | 25m04s | 33m14s |
| peak ctx | `▁▂▇█▃▆▇█▇▆█▅▇` | 14.2K | 24.7K | 29.2K |
| speed | `▄█▃█▆▅▄▄▁▄▅▅▂` | 6.6 t/s | 6.9 t/s | 7.3 t/s |
| wired | `▅▂▂▆▁▇▂▅▆▆█▆█` | 12.5 GB | 12.6 GB | 12.7 GB |
| swap | `█▁▆▃▁▃▁▅▂▁▆▁▁` | +0.0 GB | +0.1 GB | +0.2 GB |

| # | started | task | result | time | tools | peak ctx | t/s | wired | swap |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | Tue 23:39 | T0 | done | 16m01s | 12 | 14.2K  28% | 6.8 | 12.6 GB | +0.2 |
| 02 | Tue 23:55 | T1 | done | 19m12s | 13 | 16.7K  34% | 7.3 | 12.5 GB |  |
| 03 | Wed 00:14 | T2 | done | 27m33s | 15 (1✗) | 26.6K  54% | 6.8 | 12.5 GB | +0.1 |
| 04 | Wed 00:41 | T3 | done | 29m37s | 14 (1✗) | 29.1K  59% | 7.3 | 12.6 GB |  |
| 05 | Wed 01:11 | T4 | done | 16m59s | 10 | 19.3K  39% | 7.1 | 12.5 GB |  |
| 06 | Wed 01:28 | T5 | done | 24m17s | 13 | 25.9K  52% | 7.0 | 12.7 GB |  |
| 07 | Wed 01:52 | T6 | done | 25m12s | 11 | 26.4K  53% | 6.9 | 12.5 GB |  |
| 08 | Wed 02:18 | T7 | done | 32m42s | 13 | 29.2K  59% | 6.9 | 12.6 GB | +0.1 |
| 09 | Wed 02:50 | T8 | done | 28m27s | 11 | 27.7K  56% | 6.6 | 12.6 GB |  |
| 10 | Wed 03:19 | T9 | done | 20m48s | 14 | 25.1K  51% | 6.9 | 12.6 GB |  |
| 11 | Wed 03:40 | T10 | done | 33m14s | 18 (2✗) | 29.1K  59% | 6.9 | 12.7 GB | +0.1 |
| 12 | Wed 04:13 | T11 | done | 24m50s | 12 | 23.4K  47% | 7.0 | 12.6 GB |  |
| 13 | Wed 04:38 | T12 | done | 27m07s | 18 | 27.9K  56% | 6.7 | 12.7 GB |  |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 13; 13/13 tasks done |
| time | 4.2 h writing, 1.2 h reading prompts, 0 min running tools |
| start-up | 1m48s per session until the first answer |
| speed | 6.4 tokens/s while writing; by context: 6.6 at 0–16K, 6.4 at 16–24K, 6.4 at 24–32K |
| tokens | 96.6K written, 246.1K read and 2.2M from the cache |
| context | at most 29.2K of 48K; full in 0 sessions |
| thinking | 91% of the text outside tool calls; the reasoning budget cut off 0 of 133 steps, the output limit 0 |
| tool calls | 174, 4 failed |
| memory | wired at most 12.7 GB, available at least 0.6 GB, swap +0.2 GB (at most 1.5 GB), model server 1.4 GB, worst pressure warn |
| power, whole Mac | peak 42 W, average 39 W, 210 Wh |

## Files

- changed by the agent: tests/test_range_basic.py, tests/test_range_hyphen.py, tests/test_range_malformed.py, tests/test_range_partial.py, tests/test_range_prerelease.py, tests/test_range_tilde_caret.py, tests/test_readme_examples.py, tests/test_satisfying.py, tests/test_version_bump.py, tests/test_version_compare.py, tests/test_version_parse.py, tests/test_version_parse_reject.py
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
