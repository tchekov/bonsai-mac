# waterbook · qwen-35b UD-IQ2_XXS · fast

**0 of 8 milestones and 0% of the hidden tests in 14 min.** The agent said it was finished.

- missing: plots (0 of 8 tests), leases (0 of 9 tests), duties (0 of 10 tests), usage (0 of 11 tests), monthly (0 of 11 tests), losses (0 of 11 tests), shares (0 of 12 tests), credit (0 of 12 tests)

> ⚠ The final state doesn't work, nor does any copy made during the run. Scored: the final state.

- run: `2026-12-30-1350-m1pro-16g-waterbook-multi-pi-qwen-35b-fast`, from suite `16g-small`
- model: Qwen4 35B-A3B · UD-IQ2_XXS, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `waterbook` v2.1, from source @ `ebbfff9`
- versions: bonsai 0.9.0, pi 1.11.0, llama-server 13580 (5e6424ef9), Apple M1 Pro · 16 GB, macOS 26.7.3

## Milestones

| milestone | reached | tests |
| --- | --- | --- |
| plots | no | 0/8 |
| leases | no | 0/9 |
| duties | no | 0/10 |
| usage | no | 0/11 |
| monthly | no | 0/11 |
| losses | no | 0/11 |
| shares | no | 0/12 |
| credit | no | 0/12 |

The percentage in the result weighs every milestone the same, and leaves out tests that passed before the agent started.

## Numbers

| what | numbers |
| --- | --- |
| sessions | 1; 1/1 tasks done |
| time | 10 min writing, 4 min reading prompts, 0 min running tools |
| start-up | 1m22s per session until the first answer |
| speed | 18.1 tokens/s while writing; by context: 17.8 at 16–24K, 19.0 at 24–32K; without a step in which the Mac slept for 20 min |
| tokens | 9.9K written, 19.3K read and 139.9K from the cache |
| context | at most 27.0K of 48K; full in 0 sessions |
| thinking | 98% of the text outside tool calls; the reasoning budget cut off 4 of 10 steps, the output limit 0 |
| tool calls | 14, 0 failed |
| memory | wired at most 11.9 GB, available at least 0.8 GB, swap +0.0 GB (at most 0.2 GB), model server 1.9 GB, worst pressure warn |
| power, whole Mac | peak 35 W, average 11 W, 2.48 Wh |

## Files

- changed by the agent: none
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
