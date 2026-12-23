# 2026-12-23-1535-m1pro-16g-parson-array-find-single-pi-qwen-35b-lite

- problem: `parson-array-find` (single-session)
- model: Qwen4 35B-A3B · UD-IQ2_XXS (`qwen-35b`), profile `lite` (48K, f16 KV, variant high)
- harness: pi
- source: https://github.com/kgabis/parson.git @ `ec53fb6`, problems v2.0
- status: **interrupted**, 1m48s wall clock
- bonsai 0.7.1, pi 1.11.0, Apple M1 Pro · 16 GB
- waiting: its suite continues it, and the checks run once it has ended

## Checks

Not checked yet: the run was interrupted.

## Numbers

- sessions: 1 (0 failed); tasks done: n/a
- tool calls: 3 (0 errors)
- tokens processed: 2,646 in (+5,161 from cache), 130 out; peak context 2,774
- compactions: 0
- session start-up (until the first answer, mostly prefill of the agent's prompt): 50s in total, 50s per session
- generation speed: 16.1 tokens/s on average
- model time: 0 min generating (130 tokens at 14.4 t/s), 1 min reading prompts (2,646 tokens) over 3 requests; tools ran 0 min
- thinking: 44% of the generated text was reasoning; 0 of 3 steps hit the reasoning budget, 0 stopped at the output limit
- memory: wired peak 10.8 GB, available at least 1.6 GB, swap +0.0 GB (peak 0.4 GB in use), model server footprint 1.9 GB, worst pressure normal
- power (the whole Mac): peak 28 W, average 28 W, 0.71 Wh
- files changed: none

Artifacts: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`.
