# 16g-qwen-prompts, pass `2026-12-30-1602-m1pro-16g`

- status: complete; started 2026-12-30T16:02:36, finished 2026-12-30T18:18:37
- written by bonsai after every run; interpretation goes in `analysis.md` next to this file

## Benchmarks

| # | model · profile | KV | batch | prompt | reading t/s | writing t/s | wired GB | server GB | pressure |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 1 | qwen-35b UD-IQ2_XXS · fast | f16 | 512 | 4K | 91.5 | 16.9 | 11.8 | 1.6 | normal |
| 1 | qwen-35b UD-IQ2_XXS · fast | f16 | 512 | 31K | 96.5 | 17.28 | 11.7 | 1.6 | normal |
| 2 | qwen-35b UD-IQ2_XXS · ub2048 | f16 | 2048 | 4K | 162.8 | 17.33 | 12.0 | 1.7 | normal |
| 2 | qwen-35b UD-IQ2_XXS · ub2048 | f16 | 2048 | 31K | 160.2 | 16.2 | 12.0 | 1.8 | warn |
| 3 | qwen-35b UD-IQ2_XXS · cpu4 | q4_0 | 512 | 4K | 223.2 | 26.54 | 12.0 | 0.8 | normal |
| 3 | qwen-35b UD-IQ2_XXS · cpu4 | q4_0 | 512 | 31K | 223.9 | 25.62 | 12.0 | 0.8 | normal |
| 4 | qwen-35b UD-IQ2_XXS · cpu0 | q4_0 | 512 | 4K | 266.2 | 28.63 | 12.7 | 0.8 | warn |
| 4 | qwen-35b UD-IQ2_XXS · cpu0 | q4_0 | 512 | 31K | 249.4 | 27.34 | 12.7 | 0.8 | warn |
| 5 | qwen-35b UD-IQ2_XXS · fast | f16 | 512 | 4K | 146.9 | 20.36 | 11.6 | 1.6 | normal |
| 5 | qwen-35b UD-IQ2_XXS · fast | f16 | 512 | 31K | 139.3 | 16.34 | 11.8 | 1.6 | normal |
