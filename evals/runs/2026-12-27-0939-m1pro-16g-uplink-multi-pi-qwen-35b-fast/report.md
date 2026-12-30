# uplink · qwen-35b UD-IQ2_XXS · fast

**Level 0 of 8 in 23 min.** It failed: no pending task, but the plan is not done.

- measured: 14.680 bytes per reading

- run: `2026-12-27-0939-m1pro-16g-uplink-multi-pi-qwen-35b-fast`, from suite `16g-jobs`
- model: Qwen4 35B-A3B · UD-IQ2_XXS, profile `fast` (48K window, f16 KV cache, effort high)
- mode: task loop (`multi`)
- problem: `uplink` v2.0, from source @ `0841413`
- versions: bonsai 0.8.0, pi 1.11.0, llama-server 13368 (7b923e60a), Apple M1 Pro · 16 GB, macOS 26.7.3

## Numbers

| what | numbers |
| --- | --- |
| sessions | 1; 1/11 tasks done |
| time | 16 min writing, 7 min reading prompts, 0 min running tools |
| start-up | 52s per session until the first answer |
| speed | 19.8 tokens/s while writing; by context: 20.8 at 16–24K, 19.5 at 24–32K, 18.8 at 32–40K |
| tokens | 19.4K written, 47.7K read and 309.0K from the cache |
| context | at most 37.8K of 48K; full in 0 sessions |
| thinking | 98% of the text outside tool calls; the reasoning budget cut off 4 of 17 steps, the output limit 0 |
| tool calls | 20, 1 failed |
| memory | wired at most 11.4 GB, available at least 1.1 GB, swap +0.0 GB (at most 0.2 GB), model server 1.9 GB, worst pressure normal |
| power, whole Mac | peak 32 W, average 28 W, 11 Wh |

## Files

- changed by the agent: none
- kept from the run: `changes.patch`, `commits.txt`, `logs/`, `plan/`, `checks/`
