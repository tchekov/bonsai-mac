# 16g-small, pass `2026-12-30-1833-m1pro-16g-qwen-35b`

- status: stopped; started 2026-12-30T18:33:49, finished 2026-12-30T20:15:39
- model: Qwen4 35B-A3B (`qwen-35b`): the lines without -m ran on it
- written by bonsai after every run; interpretation goes in `analysis.md` next to this file

## Benchmarks

| # | model · profile | KV | batch | prompt | reading t/s | writing t/s | wired GB | server GB | pressure |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 1 | qwen-35b UD-IQ2_XXS · fast | q4_0 | 512 | 4K | 122.9 | 19.95 | 11.8 | 1.6 | normal |
| 1 | qwen-35b UD-IQ2_XXS · fast | q4_0 | 512 | 31K | 110.3 | 18.66 | 11.9 | 1.6 | normal |

## Not run

- line 2 (waterbook, multi, qwen-35b · fast): not run
- line 3 (sightings, single · no compaction, qwen-35b · fast): not run
