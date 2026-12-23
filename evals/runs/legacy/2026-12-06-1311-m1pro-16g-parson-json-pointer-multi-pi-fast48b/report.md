# parson-json-pointer · bonsai Q2_0 · fast48b

**Failed: hidden pointer tests after 37 min.** It was interrupted.

- run: `2026-12-06-1311-m1pro-16g-parson-json-pointer-multi-pi-fast48b`, from suite `harness-16g`
- model: Ternary Bonsai 2.5 27B · Q2_0, profile `fast48b` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `parson-json-pointer` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.3.0, pi 1.8.0, Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 362 |
| hidden pointer tests | **fail** (exit 1) | FAIL: pointer tests do not link (missing or misdeclared API?) |

## Sessions

One bar per session, oldest first. Each line has its own scale.

|  | over the run | min | avg | max |
| --- | --- | ---: | ---: | ---: |
| time | `█▃▅` | 6m15s | 12m22s | 20m15s |
| peak ctx | `█▁▃` | 10.9K | 14.5K | 19.4K |
| wired | `▁▁█` | 12.3 GB | 12.6 GB | 13.1 GB |
| swap | `▆▁█` | +0.0 GB | +0.2 GB | +0.4 GB |

| # | started | task | result | time | tools | peak ctx | wired | swap |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 13:11 | T0 | done | 20m15s | 15 (1✗) | 19.4K  39% | 12.4 GB | +0.3 |
| 02 | 13:31 | T1 | done | 6m15s | 11 (1✗) | 10.9K  22% | 12.3 GB |  |
| 03 | 13:37 | T2 | interrupted | 10m37s | 16 (3✗) | 13.3K  27% | 13.1 GB | +0.4 |

## Numbers

| what | numbers |
| --- | --- |
| sessions | 3; 3/10 tasks done |
| time | 29 min writing, 7 min reading prompts |
| start-up | 37s per session until the first answer |
| speed | 8.5 tokens/s while writing; by context: 8.5 at 0–16K, 8.2 at 16–24K |
| tokens | 14.9K written, 25.8K read and 315.6K from the cache |
| context | at most 19.4K of 48K; full in 0 sessions |
| tool calls | 42, 5 failed |
| memory | wired at most 13.1 GB, available at least 0.5 GB, swap +0.4 GB (at most 1.0 GB), model server 4.1 GB, worst pressure warn |

## Files

- changed by the agent: parson.c, parson.h
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
