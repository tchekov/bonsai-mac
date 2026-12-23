# parson-json-patch · bonsai PTQ1_0 · fast

**Failed: hidden patch tests after 7s.** It was interrupted.

- run: `2026-12-18-0958-m1pro-16g-parson-json-patch-multi-pi-bonsai-fast`, from suite `16g-hard`
- model: Ternary Bonsai 2.5 27B · PTQ1_0, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `parson-json-patch` v1.0, from https://github.com/kgabis/parson.git @ `ec53fb6`
- versions: bonsai 0.6.0, pi 1.8.0, llama-server prismml 12368 (cefef7c9d), Apple M1 Pro · 16 GB, macOS 26.7.3

## Checks

| check | result | summary |
| --- | --- | --- |
| make test | pass | Tests passed: 362 |
| hidden patch tests | **fail** (exit 1) | FAIL: patch tests do not link (missing or misdeclared API?) |

## Numbers

No session was recorded.

## Files

- changed by the agent: none
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
