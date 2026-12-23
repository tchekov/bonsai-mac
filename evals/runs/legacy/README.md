# Older eval runs

<!-- bonsai writes this page after every run, from every run.json and benchmark file: don't edit it. -->

168 runs and 63 benchmarks on 1 machine, 2026-12-01 to 2026-12-23. What a run is and how to make one: [evals/README.md](../../README.md). What the passes through a suite found: `../../passes/legacy/<suite>/<pass>/analysis.md`.

From before the current version of the problems (evals/problems/CHANGELOG.md). Up to 14 December 2026 bonsai and the suites were still changing too, so a setup's runs may differ in more than the setup. The runs since: [runs/README.md](../README.md).

*all checks*: runs that passed every check, of the finished ones (complete, timeout or stopped). *hidden tests*: the median count of the problem's hidden tests passed. *setup*: model and profile (bonsai · fast) or a cloud model, harness, and the reasoning effort when it isn't high. Times, sessions, speed (output tokens per second over the whole run) and wired memory are medians, except the peak. *unfinished*: failed or interrupted runs, left out of the other columns.

## By machine

### Apple M1 Pro · 16 GB (`m1pro-16g`)

168 runs, 63 benchmarks · macOS 26.7.3 · bonsai 0.2.0, 0.3.0, 0.4.0, 0.5.0, 0.5.1, 0.6.0, 0.7.0, 0.7.1, 1.0.

**Agent runs** by problem, mode and setup

| problem | mode | setup | runs | all checks | hidden tests | time | sessions | tok/s | peak wired GB | unfinished |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| ledger-import-vague | multi | bonsai PTQ1_0 · fast · pi | 2 | 0/2 | 13.5/20 | 1.1 h | 6 | 13.3 | 11.1 |  |
| ledger-import-vague | multi | bonsai Q2_0 · fast · pi | 1 | 0/1 | 13/20 | 1.4 h | 7 | 8.5 | 12.8 |  |
| ledger-import-vague | multi | glimmer UD-IQ2_XXS · fast · pi | 1 | 0/1 | 16/20 | 1.9 h | 8 | 7.0 | 12.4 |  |
| ledger-import-vague | multi | qwen-35b UD-IQ2_XXS · fast · pi | 2 | 0/2 | 16/20 | 44 min | 7.5 | 18.4 | 12.2 | 1 |
| ledger-import-vague | single | qwen-35b UD-IQ2_XXS · long · pi · no compaction | 1 | 0/1 | 18/20 | 24 min | 1 | 18.4 | 10.8 |  |
| orderdesk-refactor | multi | bonsai PTQ1_0 · fast · pi | 1 | 1/1 | 71/71 | 2.8 h | 9 | 12.5 | 10.8 | 1 |
| orderdesk-refactor | multi | bonsai Q2_0 · fast · pi | 1 | 0/1 | 69/71 | 3.8 h | 11 | 8.2 | 12.8 |  |
| orderdesk-refactor | multi | qwen-35b UD-IQ2_XXS · fast · pi | 3 | 2/3 | 71/71 | 2.4 h | 18 | 17.1 | 12.3 | 1 |
| orderdesk-refactor | single | qwen-35b UD-IQ2_XXS · long · pi · no compaction | 1 | 1/1 | 71/71 | 43 min | 1 | 19.2 | 10.4 |  |
| parson-array-find | multi | bonsai PTQ1_0 · fast · pi | 1 | 1/1 | 15/15 | 30 min | 3 | 13.4 | 11.2 |  |
| parson-array-find | multi | bonsai Q2_0 · fast · kilo | 0 | – | – | – | – | – | – | 1 |
| parson-array-find | multi | bonsai Q2_0 · fast · pi | 2 | 2/2 | 15/15 | 46 min | 4 | 8.6 | 12.7 |  |
| parson-array-find | multi | bonsai Q2_0 · lite · pi | 1 | 1/1 | 15/15 | 46 min | 3 | 7.2 | 11.4 |  |
| parson-array-find | multi | bonsai Q2_0 · long · kilo | 3 | 3/3 | 15/15 | 2.2 h | 9 | 5.8 | 12.7 |  |
| parson-array-find | multi | bonsai Q2_0 · long · pi | 1 | 1/1 | 15/15 | 1.6 h | 8 | 7.3 | 12.2 | 2 |
| parson-array-find | multi | glimmer UD-IQ2_XXS · fast · pi | 1 | 1/1 | 15/15 | 57 min | 4 | 6.9 | 12.6 |  |
| parson-array-find | multi | qwen-35b UD-IQ2_XXS · fast · pi | 1 | 1/1 | 15/15 | 17 min | 3 | 17.2 | 12.1 |  |
| parson-array-find | multi | qwen-35b UD-IQ2_XXS · mtp-qwen-35b · pi | 1 | 1/1 | 15/15 | 24 min | 5 | 15.7 | 12.8 |  |
| parson-array-find | multi | qwen-35b UD-IQ2_XXS · qwen-35b · pi | 1 | 1/1 | 15/15 | 13 min | 4 | 18.7 | 12.2 |  |
| parson-array-find | single | bonsai PTQ1_0 · fast · pi · no compaction | 1 | 1/1 | 15/15 | 21 min | 1 | 12.2 | 10.9 |  |
| parson-array-find | single | bonsai PTQ1_0 · lite · pi · no compaction | 1 | 1/1 | 15/15 | 16 min | 1 | 10.1 | 9.0 |  |
| parson-array-find | single | bonsai Q2_0 · lite · pi | 1 | 1/1 | 15/15 | 60 min | 1 | 5.9 | 10.8 |  |
| parson-array-find | single | bonsai Q2_0 · long · kilo | 2 | 2/2 | 15/15 | 38 min | 1 | 4.8 | 12.3 | 1 |
| parson-array-find | single | bonsai Q2_0 · long · pi | 1 | 1/1 | 15/15 | 49 min | 1 | 5.8 | 12.4 |  |
| parson-array-find | single | glimmer UD-IQ2_XXS · fast · pi · no compaction | 1 | 1/1 | 15/15 | 22 min | 1 | 7.2 | 12.3 |  |
| parson-array-find | single | glimmer UD-IQ2_XXS · lite · pi · no compaction | 1 | 1/1 | 15/15 | 15 min | 1 | 6.6 | 11.5 |  |
| parson-array-find | single | kilo/qwen/qwen3.8-27b · kilo | 1 | 1/1 | 15/15 | 3 min | 1 | 81.5 | 2.3 |  |
| parson-array-find | single | qwen-35b UD-IQ2_XXS · fast · pi · no compaction | 1 | 1/1 | 15/15 | 7 min | 1 | 16.2 | 12.0 |  |
| parson-array-find | single | qwen-35b UD-IQ2_XXS · lite · pi · no compaction | 2 | 2/2 | 15/15 | 12 min | 1 | 16.8 | 10.6 |  |
| parson-json-patch | multi | bonsai PTQ1_0 · fast · pi | 1 | 1/1 | 124/124 | 6.5 h | 10 | 12.1 | 11.2 | 2 |
| parson-json-patch | multi | bonsai PTQ1_0 · fast64-ptq1 · pi | 0 | – | – | – | – | – | – | 1 |
| parson-json-patch | multi | bonsai Q2_0 · fast · pi | 2 | 1/2 | 123.5/124 | 6.3 h | 9.5 | 8.1 | 15.1 | 2 |
| parson-json-patch | multi | bonsai Q2_0 · fast64 · pi | 0 | – | – | – | – | – | – | 1 |
| parson-json-patch | multi | bonsai Q2_0 · long · pi | 1 | 0/1 | 123/124 | 11.2 h | 9 | 5.9 | 12.8 |  |
| parson-json-patch | multi | glimmer UD-IQ2_XXS · fast · pi | 0 | – | – | – | – | – | – | 1 |
| parson-json-patch | multi | qwen-35b UD-IQ2_XXS · fast · pi | 3 | 1/3 | 123/124 | 4.1 h | 10 | 16.9 | 12.2 |  |
| parson-json-patch | multi | qwen-35b UD-IQ2_XXS · fast-qwen-35b · pi | 0 | – | – | – | – | – | – | 2 |
| parson-json-patch | multi | qwen-35b UD-IQ2_XXS · qwen-35b · pi | 1 | 1/1 | 124/124 | 1.8 h | 10 | 16.6 | 12.0 |  |
| parson-json-patch | single | kilo/qwen/qwen3.8-27b · kilo | 1 | 1/1 | 124/124 | 21 min | 1 | 98.9 | 3.2 |  |
| parson-json-patch | single | qwen-35b UD-IQ2_XXS · long · pi · no compaction | 1 | 0/1 | 123/124 | 1.1 h | 1 | 18.0 | 10.4 |  |
| parson-json-pointer | multi | aitherzeal · fast · pi | 0 | – | – | – | – | – | – | 1 |
| parson-json-pointer | multi | bonsai PQ2_0 · fast-pq2 · pi | 1 | 1/1 | 44/44 | 1.9 h | 5 | 13.3 | 12.0 |  |
| parson-json-pointer | multi | bonsai PTQ1_0 · fast · pi | 2 | 1/2 | 43.5/44 | 1.5 h | 6 | 13.0 | 11.6 |  |
| parson-json-pointer | multi | bonsai PTQ1_0 · fast-ptq1 · pi | 0 | – | – | – | – | – | – | 4 |
| parson-json-pointer | multi | bonsai PTQ1_0 · fast64-ptq1 · pi | 1 | 1/1 | 44/44 | 4.2 h | 6 | 12.1 | 12.4 |  |
| parson-json-pointer | multi | bonsai PTQ1_0 · lite48-ptq1 · pi | 1 | 1/1 | 44/44 | 1.7 h | 5 | 12.8 | 11.5 |  |
| parson-json-pointer | multi | bonsai Q2_0 · fast · kilo | 1 | 0/1 | 42/44 | 4.2 h | 13 | 7.6 | 12.8 | 2 |
| parson-json-pointer | multi | bonsai Q2_0 · fast · pi | 3 | 3/3 | 44/44 | 2.2 h | 7 | 8.4 | 13.2 | 1 |
| parson-json-pointer | multi | bonsai Q2_0 · fast · pi · effort low | 1 | 0/1 | 43/44 | 4.7 h | 9 | 8.2 | 13.1 |  |
| parson-json-pointer | multi | bonsai Q2_0 · fast-b1k · pi | 1 | 0/1 | 43/44 | 4.0 h | 7 | 8.1 | 12.5 |  |
| parson-json-pointer | multi | bonsai Q2_0 · fast48b · pi | 1 | 1/1 | 44/44 | 3.9 h | 11 | 8.2 | 13.3 | 2 |
| parson-json-pointer | multi | bonsai Q2_0 · fast64 · pi | 1 | 0/1 | 40/44 | 2.9 h | 7 | 7.1 | 13.5 | 1 |
| parson-json-pointer | multi | bonsai Q2_0 · lite · kilo | 0 | – | – | – | – | – | – | 1 |
| parson-json-pointer | multi | bonsai Q2_0 · lite · pi | 1 | 0/1 | 43/44 | 3.3 h | 7 | 6.7 | 11.0 |  |
| parson-json-pointer | multi | bonsai Q2_0 · long · kilo | 5 | 3/5 | 44/44 | 6.8 h | 12 | 5.4 | 12.8 |  |
| parson-json-pointer | multi | bonsai Q2_0 · long · kilo · effort medium | 1 | 1/1 | 44/44 | 4.3 h | 9 | 5.6 | 12.0 | 4 |
| parson-json-pointer | multi | bonsai Q2_0 · long · pi | 2 | 2/2 | 44/44 | 7.2 h | 13.5 | 6.6 | 12.1 | 1 |
| parson-json-pointer | multi | bonsai Q2_0 · max · kilo | 1 | 1/1 | 44/44 | 5.3 h | 10 | 5.4 | 12.7 |  |
| parson-json-pointer | multi | glimmer UD-IQ2_XXS · fast · pi | 2 | 2/2 | 44/44 | 1.5 h | 6 | 6.9 | 13.8 | 1 |
| parson-json-pointer | multi | qwen-35b UD-IQ2_XXS · fast · pi | 2 | 0/2 | 43/44 | 48 min | 5.5 | 17.9 | 12.2 |  |
| parson-json-pointer | multi | qwen-35b UD-IQ2_XXS · lite · pi | 1 | 0/1 | – | 1.2 h | 6 | 16.2 | 11.1 |  |
| parson-json-pointer | multi | qwen-35b UD-IQ2_XXS · qwen-35b · pi | 1 | 0/1 | 43/44 | 58 min | 7 | 17.4 | 12.2 | 1 |
| parson-json-pointer | single | bonsai Q2_0 · max · kilo | 2 | 2/2 | 44/44 | 3.5 h | 0.5 | 3.5 | 13.5 | 3 |
| parson-json-pointer | single | kilo/qwen/qwen3.8-27b · kilo | 1 | 1/1 | 44/44 | 6 min | 1 | 91.1 | 2.6 |  |
| parson-json-pointer | single | qwen-35b UD-IQ2_XXS · long · pi · no compaction | 1 | 1/1 | 44/44 | 54 min | 1 | 18.1 | 10.4 |  |
| sales-report | multi | bonsai PTQ1_0 · fast · pi | 2 | 2/2 | 25/25 | 2.2 h | 7.5 | 12.8 | 11.2 | 2 |
| sales-report | multi | bonsai Q2_0 · fast · pi | 1 | 1/1 | 25/25 | 1.7 h | 7 | 8.4 | 12.3 |  |
| sales-report | multi | glimmer UD-IQ2_XXS · fast · pi | 1 | 1/1 | 25/25 | 2.6 h | 9 | 7.0 | 13.0 |  |
| sales-report | multi | qwen-35b UD-IQ2_XXS · fast · pi | 1 | 1/1 | 25/25 | 1.1 h | 9 | 16.3 | 12.1 |  |
| sales-report | single | bonsai PTQ1_0 · fast · pi · no compaction | 1 | 1/1 | 25/25 | 26 min | 1 | 13.0 | 10.9 |  |
| sales-report | single | glimmer UD-IQ2_XXS · fast · pi · no compaction | 1 | 0/1 | 14/25 | 34 min | 1 | 6.9 | 12.5 |  |
| sales-report | single | qwen-35b UD-IQ2_XXS · fast · pi · no compaction | 2 | 1/2 | 19.5/25 | 21 min | 1 | 18.1 | 12.1 |  |
| semver-tests | multi | bonsai PTQ1_0 · fast · pi | 1 | 0/1 | 47/50 | 2.4 h | 10 | 13.0 | 11.7 | 2 |
| semver-tests | multi | bonsai Q2_0 · fast · pi | 1 | 0/1 | 48/50 | 3.1 h | 9 | 8.4 | 12.3 | 1 |
| semver-tests | multi | glimmer UD-IQ2_XXS · fast · pi | 1 | 1/1 | 50/50 | 5.4 h | 13 | 6.9 | 12.7 |  |
| semver-tests | multi | qwen-35b UD-IQ2_XXS · fast · pi | 1 | 0/1 | 48/50 | 2.1 h | 17 | 16.9 | 12.3 |  |
| semver-tests | single | bonsai PTQ1_0 · fast · pi · no compaction | 1 | 0/1 | 24/50 | 53 min | 1 | 12.2 | 10.9 |  |
| semver-tests | single | bonsai Q2_0 · fast · pi · no compaction | 0 | – | – | – | – | – | – | 1 |
| semver-tests | single | glimmer UD-IQ2_XXS · fast · pi · no compaction | 1 | 0/1 | 0/50 | 60 min | 1 | 6.6 | 12.4 |  |
| semver-tests | single | qwen-35b UD-IQ2_XXS · fast · pi · no compaction | 1 | 1/1 | 50/50 | 36 min | 1 | 16.0 | 12.0 |  |
| signup-a11y | multi | bonsai PTQ1_0 · fast · pi | 1 | 1/1 | 35/35 | 2.6 h | 9 | 12.8 | 11.6 |  |
| signup-a11y | multi | bonsai Q2_0 · fast · pi | 3 | 2/3 | 35/35 | 3.5 h | 12 | 8.3 | 13.2 |  |
| signup-a11y | multi | glimmer UD-IQ2_XXS · fast · pi | 1 | 1/1 | 35/35 | 2.5 h | 12 | 7.0 | 12.5 | 1 |
| signup-a11y | multi | qwen-35b UD-IQ2_XXS · fast · pi | 1 | 1/1 | 35/35 | 1.6 h | 12 | 17.4 | 12.5 |  |
| signup-a11y | single | bonsai PTQ1_0 · fast · pi · no compaction | 1 | 1/1 | 35/35 | 29 min | 1 | 12.7 | 10.9 |  |
| signup-a11y | single | bonsai Q2_0 · fast · pi · no compaction | 1 | 1/1 | 35/35 | 1.2 h | 1 | 7.8 | 12.6 |  |
| signup-a11y | single | glimmer UD-IQ2_XXS · fast · pi · no compaction | 1 | 1/1 | 35/35 | 39 min | 1 | 7.0 | 12.4 |  |
| signup-a11y | single | qwen-35b UD-IQ2_XXS · fast · pi · no compaction | 1 | 1/1 | 35/35 | 21 min | 1 | 16.4 | 12.1 |  |
| sqlite-reports | multi | bonsai PTQ1_0 · fast · pi | 1 | 0/1 | 30/32 | 2.6 h | 15 | 12.8 | 11.0 |  |
| sqlite-reports | multi | bonsai Q2_0 · fast · pi | 2 | 1/2 | 31/32 | 2.4 h | 15 | 8.4 | 12.7 |  |
| sqlite-reports | multi | glimmer UD-IQ2_XXS · fast · pi | 1 | 1/1 | 32/32 | 2.6 h | 15 | 6.8 | 12.8 |  |
| sqlite-reports | multi | qwen-35b UD-IQ2_XXS · fast · pi | 3 | 3/3 | 32/32 | 1.3 h | 15 | 16.8 | 12.6 | 4 |
| sqlite-reports | single | bonsai PTQ1_0 · fast · pi · no compaction | 1 | 0/1 | 0/32 | 22 min | 1 | 12.3 | 10.9 |  |
| sqlite-reports | single | bonsai PTQ1_0 · long · pi · no compaction | 1 | 1/1 | 32/32 | 2.1 h | 1 | 4.9 | 10.9 |  |
| sqlite-reports | single | bonsai Q2_0 · fast · pi · no compaction | 2 | 1/2 | 16/32 | 36 min | 1 | 8.0 | 12.7 |  |
| sqlite-reports | single | glimmer UD-IQ2_XXS · fast · pi · no compaction | 1 | 1/1 | 32/32 | 33 min | 1 | 6.3 | 12.5 |  |
| sqlite-reports | single | qwen-35b UD-IQ2_XXS · fast · pi · no compaction | 1 | 1/1 | 32/32 | 12 min | 1 | 17.1 | 12.0 |  |

**Benchmarks** by model and profile: decode speed (tokens per second, median) at each prompt size, prefill at the smallest

| model · profile | window | KV | benchmarks | decode 4K | decode 8K | decode 14K | decode 15K | decode 16K | decode 24K | decode 30K | decode 32K | decode 43K | decode 46K | decode 58K | decode 62K | decode 64K | decode 90K | decode 94K | decode 120K | decode 128K | decode 190K | prefill (smallest) | peak wired GB |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| qwen-35b UD-IQ2_XXS · experts6 | 16K | f16 | 1 | 24.5 | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | 266 | 11.9 |
| qwen-35b UD-IQ2_XXS · qwen-35b-cpu6 | 16K | f16 | 1 | 26.1 | – | 26.7 | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | 261 | 12.1 |
| aitherzeal · fast | 48K | f16 | 2 | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – |
| bonsai PQ2_0 · fast-pq2 | 48K | f16 | 1 | 15.5 | – | – | – | 13.5 | – | – | 11.8 | – | – | – | – | – | – | – | – | – | – | 66 | 12.1 |
| bonsai PQ2_0 · lite-pq2 | 48K | q4_0 | 1 | 13.5 | – | – | – | 9.8 | – | – | 7.2 | – | 5.8 | – | – | – | – | – | – | – | – | 66 | 10.8 |
| bonsai PTQ1_0 · fast | 48K | f16 | 1 | 14.5 | – | – | – | – | – | – | 11.3 | – | – | – | – | – | – | – | – | – | – | 55 | 11.8 |
| bonsai PTQ1_0 · fast-mtp | 48K | f16 | 1 | 13.2 | – | – | – | 12.0 | – | – | 10.4 | – | – | – | – | – | – | – | – | – | – | 53 | 11.8 |
| bonsai PTQ1_0 · fast-ngram | 48K | f16 | 1 | 10.8 | – | – | – | 7.9 | – | – | 12.3 | – | – | – | – | – | – | – | – | – | – | 54 | 11.7 |
| bonsai PTQ1_0 · fast-ptq1 | 48K | f16 | 2 | 14.4 | – | – | – | 12.8 | – | – | 11.2 | – | – | – | – | – | – | – | – | – | – | 54 | 11.8 |
| bonsai PTQ1_0 · lite | 48K | q4_0 | 1 | 13.0 | – | – | – | – | – | – | 7.0 | – | – | – | – | – | – | – | – | – | – | 55 | 9.1 |
| bonsai PTQ1_0 · lite48-ptq1 | 48K | f16 | 1 | 14.6 | – | – | – | 12.8 | – | – | 11.3 | – | 10.2 | – | – | – | – | – | – | – | – | 55 | 11.7 |
| bonsai PTQ1_0 · norot-lite | 48K | q4_0 | 1 | 13.0 | – | – | – | – | – | 7.2 | – | – | – | – | – | – | – | – | – | – | – | 54 | 9.6 |
| bonsai PTQ1_0 · rot-lite | 48K | q4_0 | 1 | 13.0 | – | – | – | – | – | 7.2 | – | – | – | – | – | – | – | – | – | – | – | 55 | 9.7 |
| bonsai Q2_0 · fast | 48K | f16 | 3 | 9.0 | – | – | – | 8.4 | – | – | 7.6 | – | 7.1 | – | – | – | – | – | – | – | – | 65 | 12.9 |
| bonsai Q2_0 · fast-prism | 48K | f16 | 1 | 12.2 | – | – | – | 10.9 | – | – | 9.7 | – | – | – | – | – | – | – | – | – | – | 66 | 12.8 |
| bonsai Q2_0 · fast-ub256 | 48K | f16 | 1 | 9.0 | – | – | – | – | – | – | – | – | 7.1 | – | – | – | – | – | – | – | – | 64 | 12.7 |
| bonsai Q2_0 · lite | 48K | q4_0 | 2 | 8.3 | – | – | – | 6.6 | – | – | 5.3 | – | 4.5 | – | – | – | – | – | – | – | – | 64 | 10.6 |
| glimmer UD-IQ2_XXS · fast | 48K | f16 | 2 | 6.6 | – | – | – | – | 6.4 | – | 6.3 | – | 6.1 | – | – | – | – | – | – | – | – | 58 | 12.8 |
| glimmer UD-IQ2_XXS · lite | 48K | q4_0 | 2 | 6.5 | – | – | – | – | – | – | 5.8 | – | 5.5 | – | – | – | – | – | – | – | – | 58 | 12.1 |
| glimmer UD-IQ2_XXS · m48-f16-ub512 | 48K | f16 | 1 | 6.7 | – | – | – | – | 6.4 | – | – | – | – | – | – | – | – | – | – | – | – | 57 | 13.8 |
| glimmer UD-IQ2_XXS · m48-q8 | 48K | q8_0 | 1 | 6.5 | – | – | – | – | – | – | – | – | 5.6 | – | – | – | – | – | – | – | – | 58 | 13.3 |
| qwen-35b UD-IQ2_XXS · experts8 | 48K | f16 | 1 | 22.6 | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | 248 | 12.2 |
| qwen-35b UD-IQ2_XXS · fast | 48K | f16 | 3 | 20.3 | – | – | – | – | 22.4 | – | 15.6 | – | 20.5 | – | – | – | – | – | – | – | – | 230 | 12.1 |
| qwen-35b UD-IQ2_XXS · fast-qwen-35b | 48K | f16 | 1 | 16.8 | – | – | – | 17.8 | – | – | 17.1 | – | 15.3 | – | – | – | – | – | – | – | – | 224 | 12.4 |
| qwen-35b UD-IQ2_XXS · lite | 48K | f16 | 3 | 19.4 | – | – | – | 18.1 | – | – | 17.3 | – | 13.4 | – | – | – | – | – | – | – | – | 208 | 10.6 |
| qwen-35b UD-IQ2_XXS · mtp-qwen-35b | 48K | f16 | 1 | 16.9 | – | – | – | – | 18.3 | – | – | – | 14.2 | – | – | – | – | – | – | – | – | 201 | 12.8 |
| qwen-35b UD-IQ2_XXS · mtp1-qwen-35b | 48K | f16 | 1 | 12.7 | – | – | – | – | 17.8 | – | – | – | 15.9 | – | – | – | – | – | – | – | – | 179 | 12.8 |
| qwen-35b UD-IQ2_XXS · qwen-35b | 48K | f16 | 2 | 21.4 | – | – | – | 22.3 | – | – | 20.5 | – | 20.8 | – | – | – | – | – | – | – | – | 229 | 12.4 |
| bonsai PQ2_0 · q8-pq2 | 64K | q8_0 | 1 | 10.9 | – | – | 6.2 | – | – | 3.9 | – | 3.0 | – | 2.3 | – | – | – | – | – | – | – | 66 | 12.2 |
| bonsai PTQ1_0 · fast64-ptq1 | 64K | f16 | 1 | 14.5 | – | – | – | 12.9 | – | – | 11.3 | – | – | – | 9.1 | – | – | – | – | – | – | 55 | 12.0 |
| bonsai PTQ1_0 · lite-ptq1 | 64K | q4_0 | 1 | 13.0 | – | – | – | – | – | – | 7.0 | – | – | – | 4.7 | – | – | – | – | – | – | 55 | 10.0 |
| bonsai Q2_0 · fast64 | 64K | f16 | 1 | 8.5 | – | – | – | – | – | – | 7.1 | – | – | – | 6.2 | – | – | – | – | – | – | 63 | 13.3 |
| bonsai Q2_0 · kf16-vq4 | 64K | f16/q4_0 | 1 | 6.1 | 3.8 | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | 30 | 11.9 |
| bonsai Q2_0 · kq4-vf16 | 64K | q4_0/f16 | 1 | 7.2 | 5.2 | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | 44 | 11.8 |
| bonsai Q2_0 · q8-64k | 64K | q8_0 | 1 | 7.2 | – | – | – | 4.7 | – | – | 3.2 | – | 2.5 | – | 2.0 | – | – | – | – | – | – | 64 | 11.6 |
| bonsai PQ2_0 · long-pq2 | 96K | q4_0 | 1 | 13.6 | – | – | – | – | – | – | – | – | – | – | – | 4.6 | – | – | – | – | – | 66 | 11.8 |
| bonsai Q2_0 · long | 96K | q4_0 | 1 | 8.4 | – | – | – | 6.7 | – | – | 5.3 | – | 4.5 | – | 3.8 | – | 3.1 | – | – | – | – | 65 | 12.2 |
| qwen-35b UD-IQ2_XXS · long | 96K | q4_0 | 1 | 18.3 | – | – | – | – | – | – | – | – | – | – | – | 16.0 | – | – | – | – | – | 207 | 11.0 |
| qwen-35b UD-IQ2_XXS · long96-qwen-35b | 96K | q4_0 | 1 | 15.7 | – | – | – | – | – | – | – | – | – | – | – | 14.3 | – | 14.9 | – | – | – | 203 | 11.0 |
| qwen-35b UD-IQ2_XXS · norot-qwen-35b-long | 96K | q4_0 | 1 | 21.2 | – | – | – | – | – | – | – | – | – | – | – | 17.9 | – | – | – | – | – | 212 | 10.9 |
| bonsai PQ2_0 · max-pq2 | 128K | q4_0 | 1 | 13.5 | – | – | – | – | – | – | – | – | – | – | – | – | – | – | 2.9 | – | – | 66 | 12.2 |
| bonsai PTQ1_0 · long-ptq1 | 128K | q4_0 | 1 | 12.9 | – | – | – | – | – | – | – | – | – | – | – | 4.6 | – | – | – | – | – | 55 | 10.7 |
| bonsai Q2_0 · max | 128K | q4_0 | 2 | 8.3 | – | – | – | 6.7 | – | – | 5.3 | – | 4.5 | – | 3.9 | – | 3.0 | – | 2.5 | – | – | 65 | 12.9 |
| bonsai Q2_0 · max-ub256 | 128K | q4_0 | 1 | 8.4 | – | – | – | – | – | – | 5.3 | – | – | – | – | – | – | – | 2.5 | – | – | 65 | 11.9 |
| glimmer UD-IQ2_XXS · long | 128K | q4_0 | 1 | 6.5 | – | – | – | – | – | – | – | – | – | – | – | 5.2 | – | – | 4.4 | – | – | 58 | 12.7 |
| qwen-35b UD-IQ2_XXS · long-qwen-35b | 128K | f16 | 1 | 7.8 | – | – | – | – | – | – | – | – | – | – | – | 8.3 | – | – | – | – | – | 102 | 13.4 |
| bonsai PTQ1_0 · max-ptq1 | 192K | q4_0 | 1 | 12.9 | – | – | – | – | – | – | – | – | – | – | – | – | – | – | 2.8 | – | 1.9 | 55 | 12.6 |
| qwen-35b UD-IQ2_XXS · max192-qwen-35b | 192K | q4_0 | 1 | 12.2 | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | 11.4 | 11.0 | 171 | 11.2 |
| glimmer UD-IQ2_XXS · max | 256K | q4_0 | 1 | 5.6 | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | 57 | 14.1 |
| qwen-35b UD-IQ2_XXS · max-qwen-35b | 256K | q8_0 | 1 | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – |


## All runs

Newest first; the run links to its report.md.

| run | machine | problem | mode | setup | suite | status | checks | hidden tests | time | sessions |
| --- | --- | --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: |
| [2026-12-23-0740](2026-12-23-0740-m1pro-16g-parson-json-patch-multi-pi-glimmer-fast/report.md) | m1pro-16g | parson-json-patch | multi | glimmer UD-IQ2_XXS · fast · pi | 16g-hard | interrupted | 1/2 | – | 39 min | 2 |
| [2026-12-23-0505](2026-12-23-0505-m1pro-16g-sales-report-multi-pi-glimmer-fast/report.md) | m1pro-16g | sales-report | multi | glimmer UD-IQ2_XXS · fast · pi | 16g-variety | complete | 1/1 | 25/25 | 2.6 h | 9 |
| [2026-12-22-2339](2026-12-22-2339-m1pro-16g-semver-tests-multi-pi-glimmer-fast/report.md) | m1pro-16g | semver-tests | multi | glimmer UD-IQ2_XXS · fast · pi | 16g-variety | complete | 2/2 | 50/50 | 5.4 h | 13 |
| [2026-12-22-2107](2026-12-22-2107-m1pro-16g-signup-a11y-multi-pi-glimmer-fast/report.md) | m1pro-16g | signup-a11y | multi | glimmer UD-IQ2_XXS · fast · pi | 16g-variety | complete | 2/2 | 35/35 | 2.5 h | 12 |
| [2026-12-22-0917](2026-12-22-0917-m1pro-16g-signup-a11y-multi-pi-glimmer-fast/report.md) | m1pro-16g | signup-a11y | multi | glimmer UD-IQ2_XXS · fast · pi | 16g-variety | interrupted | 1/2 | – | 50 min | 3 |
| [2026-12-22-0643](2026-12-22-0643-m1pro-16g-sqlite-reports-multi-pi-glimmer-fast/report.md) | m1pro-16g | sqlite-reports | multi | glimmer UD-IQ2_XXS · fast · pi | 16g-variety | complete | 1/1 | 32/32 | 2.6 h | 15 |
| [2026-12-22-0609](2026-12-22-0609-m1pro-16g-sales-report-single-pi-glimmer-fast/report.md) | m1pro-16g | sales-report | single | glimmer UD-IQ2_XXS · fast · pi · no compaction | 16g-single-session | complete | 0/1 | 14/25 | 34 min | 1 |
| [2026-12-22-0509](2026-12-22-0509-m1pro-16g-semver-tests-single-pi-glimmer-fast/report.md) | m1pro-16g | semver-tests | single | glimmer UD-IQ2_XXS · fast · pi · no compaction | 16g-single-session | stopped | 1/2 | 0/50 | 60 min | 1 |
| [2026-12-22-0430](2026-12-22-0430-m1pro-16g-signup-a11y-single-pi-glimmer-fast/report.md) | m1pro-16g | signup-a11y | single | glimmer UD-IQ2_XXS · fast · pi · no compaction | 16g-single-session | complete | 2/2 | 35/35 | 39 min | 1 |
| [2026-12-22-0357](2026-12-22-0357-m1pro-16g-sqlite-reports-single-pi-glimmer-fast/report.md) | m1pro-16g | sqlite-reports | single | glimmer UD-IQ2_XXS · fast · pi · no compaction | 16g-single-session | stopped | 1/1 | 32/32 | 33 min | 1 |
| [2026-12-22-0335](2026-12-22-0335-m1pro-16g-parson-array-find-single-pi-glimmer-fast/report.md) | m1pro-16g | parson-array-find | single | glimmer UD-IQ2_XXS · fast · pi · no compaction | 16g-single-session | complete | 2/2 | 15/15 | 22 min | 1 |
| [2026-12-22-0140](2026-12-22-0140-m1pro-16g-ledger-import-vague-multi-pi-glimmer-fast/report.md) | m1pro-16g | ledger-import-vague | multi | glimmer UD-IQ2_XXS · fast · pi | 16g-vague-prompt | complete | 1/2 | 16/20 | 1.9 h | 8 |
| [2026-12-22-0009](2026-12-22-0009-m1pro-16g-parson-json-pointer-multi-pi-glimmer-fast/report.md) | m1pro-16g | parson-json-pointer | multi | glimmer UD-IQ2_XXS · fast · pi | 16g-defaults | complete | 2/2 | 44/44 | 1.5 h | 6 |
| [2026-12-21-2313](2026-12-21-2313-m1pro-16g-parson-array-find-multi-pi-glimmer-fast/report.md) | m1pro-16g | parson-array-find | multi | glimmer UD-IQ2_XXS · fast · pi | 16g-defaults | complete | 2/2 | 15/15 | 57 min | 4 |
| [2026-12-21-2257](2026-12-21-2257-m1pro-16g-parson-array-find-single-pi-glimmer-lite/report.md) | m1pro-16g | parson-array-find | single | glimmer UD-IQ2_XXS · lite · pi · no compaction | 16g-defaults | complete | 2/2 | 15/15 | 15 min | 1 |
| [2026-12-21-0903](2026-12-21-0903-m1pro-16g-ledger-import-vague-single-pi-qwen-35b-long/report.md) | m1pro-16g | ledger-import-vague | single | qwen-35b UD-IQ2_XXS · long · pi · no compaction | 16g-repeats | complete | 1/2 | 18/20 | 24 min | 1 |
| [2026-12-21-0654](2026-12-21-0654-m1pro-16g-sqlite-reports-single-pi-bonsai-long/report.md) | m1pro-16g | sqlite-reports | single | bonsai PTQ1_0 · long · pi · no compaction | 16g-repeats | complete | 1/1 | 32/32 | 2.1 h | 1 |
| [2026-12-21-0548](2026-12-21-0548-m1pro-16g-parson-json-patch-single-pi-qwen-35b-long/report.md) | m1pro-16g | parson-json-patch | single | qwen-35b UD-IQ2_XXS · long · pi · no compaction | 16g-repeats | stopped | 1/2 | 123/124 | 1.1 h | 1 |
| [2026-12-21-0505](2026-12-21-0505-m1pro-16g-orderdesk-refactor-single-pi-qwen-35b-long/report.md) | m1pro-16g | orderdesk-refactor | single | qwen-35b UD-IQ2_XXS · long · pi · no compaction | 16g-repeats | complete | 2/2 | 71/71 | 43 min | 1 |
| [2026-12-21-0410](2026-12-21-0410-m1pro-16g-parson-json-pointer-single-pi-qwen-35b-long/report.md) | m1pro-16g | parson-json-pointer | single | qwen-35b UD-IQ2_XXS · long · pi · no compaction | 16g-repeats | complete | 2/2 | 44/44 | 54 min | 1 |
| [2026-12-21-0327](2026-12-21-0327-m1pro-16g-parson-json-pointer-multi-pi-qwen-35b-fast/report.md) | m1pro-16g | parson-json-pointer | multi | qwen-35b UD-IQ2_XXS · fast · pi | 16g-repeats | complete | 1/2 | 43/44 | 44 min | 5 |
| [2026-12-21-0153](2026-12-21-0153-m1pro-16g-parson-json-pointer-multi-pi-bonsai-fast/report.md) | m1pro-16g | parson-json-pointer | multi | bonsai PTQ1_0 · fast · pi | 16g-repeats | complete | 2/2 | 44/44 | 1.6 h | 6 |
| [2026-12-21-0132](2026-12-21-0132-m1pro-16g-sales-report-single-pi-qwen-35b-fast/report.md) | m1pro-16g | sales-report | single | qwen-35b UD-IQ2_XXS · fast · pi · no compaction | 16g-repeats | stopped | 1/1 | 25/25 | 20 min | 1 |
| [2026-12-21-0034](2026-12-21-0034-m1pro-16g-ledger-import-vague-multi-pi-bonsai-fast/report.md) | m1pro-16g | ledger-import-vague | multi | bonsai PTQ1_0 · fast · pi | 16g-repeats | complete | 1/2 | 14/20 | 58 min | 6 |
| [2026-12-21-0000](2026-12-21-0000-m1pro-16g-ledger-import-vague-multi-pi-qwen-35b-fast/report.md) | m1pro-16g | ledger-import-vague | multi | qwen-35b UD-IQ2_XXS · fast · pi | 16g-repeats | complete | 1/2 | 15/20 | 34 min | 7 |
| [2026-12-20-1912](2026-12-20-1912-m1pro-16g-parson-json-patch-single-kilo-qwen-qwen3.8-27b/report.md) | m1pro-16g | parson-json-patch | single | kilo/qwen/qwen3.8-27b · kilo | cloud-qwen3.8-27b-kilo | complete | 2/2 | 124/124 | 21 min | 1 |
| [2026-12-20-1905](2026-12-20-1905-m1pro-16g-parson-json-pointer-single-kilo-qwen-qwen3.8-27b/report.md) | m1pro-16g | parson-json-pointer | single | kilo/qwen/qwen3.8-27b · kilo | cloud-qwen3.8-27b-kilo | complete | 2/2 | 44/44 | 6 min | 1 |
| [2026-12-20-1902](2026-12-20-1902-m1pro-16g-parson-array-find-single-kilo-qwen-qwen3.8-27b/report.md) | m1pro-16g | parson-array-find | single | kilo/qwen/qwen3.8-27b · kilo | cloud-qwen3.8-27b-kilo | complete | 2/2 | 15/15 | 3 min | 1 |
| [2026-12-20-1718](2026-12-20-1718-m1pro-16g-ledger-import-vague-multi-pi-qwen-35b-fast/report.md) | m1pro-16g | ledger-import-vague | multi | qwen-35b UD-IQ2_XXS · fast · pi | 16g-repeats | interrupted | 1/2 | – | 7 min | 1 |
| [2026-12-20-1457](2026-12-20-1457-m1pro-16g-sales-report-multi-pi-bonsai-fast/report.md) | m1pro-16g | sales-report | multi | bonsai PTQ1_0 · fast · pi | 16g-repeats | complete | 1/1 | 25/25 | 2.3 h | 8 |
| [2026-12-20-0945](2026-12-20-0945-m1pro-16g-sales-report-multi-pi-bonsai-fast/report.md) | m1pro-16g | sales-report | multi | bonsai PTQ1_0 · fast · pi | 16g-repeats | interrupted | 0/1 | – | 37 min | 2 |
| [2026-12-20-0805](2026-12-20-0805-m1pro-16g-sqlite-reports-multi-pi-qwen-35b-fast/report.md) | m1pro-16g | sqlite-reports | multi | qwen-35b UD-IQ2_XXS · fast · pi | 16g-repeats | complete | 1/1 | 32/32 | 1.7 h | 15 |
| [2026-12-20-0225](2026-12-20-0225-m1pro-16g-parson-json-patch-multi-pi-qwen-35b-fast/report.md) | m1pro-16g | parson-json-patch | multi | qwen-35b UD-IQ2_XXS · fast · pi | 16g-repeats | complete | 1/2 | 123/124 | 5.7 h | 18 |
| [2026-12-19-2359](2026-12-19-2359-m1pro-16g-orderdesk-refactor-multi-pi-qwen-35b-fast/report.md) | m1pro-16g | orderdesk-refactor | multi | qwen-35b UD-IQ2_XXS · fast · pi | 16g-repeats | complete | 2/2 | 71/71 | 2.4 h | 19 |
| [2026-12-19-2353](2026-12-19-2353-m1pro-16g-orderdesk-refactor-multi-pi-qwen-35b-fast/report.md) | m1pro-16g | orderdesk-refactor | multi | qwen-35b UD-IQ2_XXS · fast · pi | 16g-repeats | interrupted | 1/2 | – | 0 min | 1 |
| [2026-12-19-2211](2026-12-19-2211-m1pro-16g-parson-json-pointer-multi-pi-glimmer-fast/report.md) | m1pro-16g | parson-json-pointer | multi | glimmer UD-IQ2_XXS · fast · pi | 16g-glimmer | complete | 2/2 | 44/44 | 1.6 h | 6 |
| [2026-12-19-1716](2026-12-19-1716-m1pro-16g-parson-json-pointer-multi-pi-glimmer-fast/report.md) | m1pro-16g | parson-json-pointer | multi | glimmer UD-IQ2_XXS · fast · pi |  | interrupted | 1/2 | – | 34 min | 3 |
| [2026-12-19-1634](2026-12-19-1634-m1pro-16g-sales-report-multi-pi-bonsai-fast/report.md) | m1pro-16g | sales-report | multi | bonsai PTQ1_0 · fast · pi | 16g-repeats | interrupted | 0/1 | – | 0 min | – |
| [2026-12-19-1516](2026-12-19-1516-m1pro-16g-sqlite-reports-multi-pi-qwen-35b-fast/report.md) | m1pro-16g | sqlite-reports | multi | qwen-35b UD-IQ2_XXS · fast · pi | 16g-repeats | complete | 1/1 | 32/32 | 1.3 h | 16 |
| [2026-12-19-1244](2026-12-19-1244-m1pro-16g-parson-json-patch-multi-pi-qwen-35b-fast/report.md) | m1pro-16g | parson-json-patch | multi | qwen-35b UD-IQ2_XXS · fast · pi | 16g-repeats | complete | 1/2 | 123/124 | 2.5 h | 9 |
| [2026-12-19-1100](2026-12-19-1100-m1pro-16g-orderdesk-refactor-multi-pi-qwen-35b-fast/report.md) | m1pro-16g | orderdesk-refactor | multi | qwen-35b UD-IQ2_XXS · fast · pi | 16g-repeats | complete | 2/2 | 71/71 | 1.7 h | 15 |
| [2026-12-19-0733](2026-12-19-0733-m1pro-16g-orderdesk-refactor-multi-pi-qwen-35b-fast/report.md) | m1pro-16g | orderdesk-refactor | multi | qwen-35b UD-IQ2_XXS · fast · pi | 16g-hard | complete | 1/2 | 53/71 | 2.7 h | 18 |
| [2026-12-19-0325](2026-12-19-0325-m1pro-16g-parson-json-patch-multi-pi-qwen-35b-fast/report.md) | m1pro-16g | parson-json-patch | multi | qwen-35b UD-IQ2_XXS · fast · pi | 16g-hard | complete | 2/2 | 124/124 | 4.1 h | 10 |
| [2026-12-19-0039](2026-12-19-0039-m1pro-16g-orderdesk-refactor-multi-pi-bonsai-fast/report.md) | m1pro-16g | orderdesk-refactor | multi | bonsai PTQ1_0 · fast · pi | 16g-hard | complete | 2/2 | 71/71 | 2.8 h | 9 |
| [2026-12-18-1810](2026-12-18-1810-m1pro-16g-parson-json-patch-multi-pi-bonsai-fast/report.md) | m1pro-16g | parson-json-patch | multi | bonsai PTQ1_0 · fast · pi | 16g-hard | complete | 2/2 | 124/124 | 6.5 h | 10 |
| [2026-12-18-0958](2026-12-18-0958-m1pro-16g-parson-json-patch-multi-pi-bonsai-fast/report.md) | m1pro-16g | parson-json-patch | multi | bonsai PTQ1_0 · fast · pi | 16g-hard | interrupted | 1/2 | – | 0 min | – |
| [2026-12-18-0844](2026-12-18-0844-m1pro-16g-orderdesk-refactor-multi-pi-bonsai-fast/report.md) | m1pro-16g | orderdesk-refactor | multi | bonsai PTQ1_0 · fast · pi | 16g-hard | interrupted | 1/2 | – | 1 min | 1 |
| [2026-12-18-0234](2026-12-18-0234-m1pro-16g-parson-json-patch-multi-pi-bonsai-fast/report.md) | m1pro-16g | parson-json-patch | multi | bonsai PTQ1_0 · fast · pi | 16g-hard | interrupted | 0/2 | – | 6.2 h | 9 |
| [2026-12-18-0127](2026-12-18-0127-m1pro-16g-sales-report-multi-pi-qwen-35b-fast/report.md) | m1pro-16g | sales-report | multi | qwen-35b UD-IQ2_XXS · fast · pi | 16g-variety | complete | 1/1 | 25/25 | 1.1 h | 9 |
| [2026-12-17-2319](2026-12-17-2319-m1pro-16g-semver-tests-multi-pi-qwen-35b-fast/report.md) | m1pro-16g | semver-tests | multi | qwen-35b UD-IQ2_XXS · fast · pi | 16g-variety | complete | 1/2 | 48/50 | 2.1 h | 17 |
| [2026-12-17-2144](2026-12-17-2144-m1pro-16g-signup-a11y-multi-pi-qwen-35b-fast/report.md) | m1pro-16g | signup-a11y | multi | qwen-35b UD-IQ2_XXS · fast · pi | 16g-variety | complete | 2/2 | 35/35 | 1.6 h | 12 |
| [2026-12-17-2036](2026-12-17-2036-m1pro-16g-sqlite-reports-multi-pi-qwen-35b-fast/report.md) | m1pro-16g | sqlite-reports | multi | qwen-35b UD-IQ2_XXS · fast · pi | 16g-variety | complete | 1/1 | 32/32 | 1.1 h | 15 |
| [2026-12-17-1945](2026-12-17-1945-m1pro-16g-sqlite-reports-multi-pi-qwen-35b-fast/report.md) | m1pro-16g | sqlite-reports | multi | qwen-35b UD-IQ2_XXS · fast · pi | 16g-variety | interrupted | 0/1 | – | 24 min | 4 |
| [2026-12-17-1859](2026-12-17-1859-m1pro-16g-sqlite-reports-multi-pi-qwen-35b-fast/report.md) | m1pro-16g | sqlite-reports | multi | qwen-35b UD-IQ2_XXS · fast · pi | 16g-variety | interrupted | 0/1 | – | 10 min | 1 |
| [2026-12-17-1855](2026-12-17-1855-m1pro-16g-sqlite-reports-multi-pi-qwen-35b-fast/report.md) | m1pro-16g | sqlite-reports | multi | qwen-35b UD-IQ2_XXS · fast · pi | 16g-variety | interrupted | 0/1 | – | 2 min | 1 |
| [2026-12-17-1703](2026-12-17-1703-m1pro-16g-sqlite-reports-multi-pi-qwen-35b-fast/report.md) | m1pro-16g | sqlite-reports | multi | qwen-35b UD-IQ2_XXS · fast · pi | 16g-variety | interrupted | 0/1 | – | 17 min | 4 |
| [2026-12-17-1504](2026-12-17-1504-m1pro-16g-sales-report-multi-pi-bonsai-fast/report.md) | m1pro-16g | sales-report | multi | bonsai PTQ1_0 · fast · pi | 16g-variety | complete | 1/1 | 25/25 | 2.0 h | 7 |
| [2026-12-17-1238](2026-12-17-1238-m1pro-16g-semver-tests-multi-pi-bonsai-fast/report.md) | m1pro-16g | semver-tests | multi | bonsai PTQ1_0 · fast · pi | 16g-variety | complete | 1/2 | 47/50 | 2.4 h | 10 |
| [2026-12-17-1223](2026-12-17-1223-m1pro-16g-semver-tests-multi-pi-bonsai-fast/report.md) | m1pro-16g | semver-tests | multi | bonsai PTQ1_0 · fast · pi | 16g-variety | interrupted | 1/2 | – | 0 min | 1 |
| [2026-12-17-1219](2026-12-17-1219-m1pro-16g-semver-tests-multi-pi-bonsai-fast/report.md) | m1pro-16g | semver-tests | multi | bonsai PTQ1_0 · fast · pi | 16g-variety | interrupted | 1/2 | – | 0 min | 1 |
| [2026-12-17-0941](2026-12-17-0941-m1pro-16g-signup-a11y-multi-pi-bonsai-fast/report.md) | m1pro-16g | signup-a11y | multi | bonsai PTQ1_0 · fast · pi | 16g-variety | complete | 2/2 | 35/35 | 2.6 h | 9 |
| [2026-12-17-0703](2026-12-17-0703-m1pro-16g-sqlite-reports-multi-pi-bonsai-fast/report.md) | m1pro-16g | sqlite-reports | multi | bonsai PTQ1_0 · fast · pi | 16g-variety | complete | 0/1 | 30/32 | 2.6 h | 15 |
| [2026-12-17-0642](2026-12-17-0642-m1pro-16g-sales-report-single-pi-qwen-35b-fast/report.md) | m1pro-16g | sales-report | single | qwen-35b UD-IQ2_XXS · fast · pi · no compaction | 16g-single-session | complete | 0/1 | 14/25 | 21 min | 1 |
| [2026-12-17-0606](2026-12-17-0606-m1pro-16g-semver-tests-single-pi-qwen-35b-fast/report.md) | m1pro-16g | semver-tests | single | qwen-35b UD-IQ2_XXS · fast · pi · no compaction | 16g-single-session | stopped | 2/2 | 50/50 | 36 min | 1 |
| [2026-12-17-0545](2026-12-17-0545-m1pro-16g-signup-a11y-single-pi-qwen-35b-fast/report.md) | m1pro-16g | signup-a11y | single | qwen-35b UD-IQ2_XXS · fast · pi · no compaction | 16g-single-session | complete | 2/2 | 35/35 | 21 min | 1 |
| [2026-12-17-0533](2026-12-17-0533-m1pro-16g-sqlite-reports-single-pi-qwen-35b-fast/report.md) | m1pro-16g | sqlite-reports | single | qwen-35b UD-IQ2_XXS · fast · pi · no compaction | 16g-single-session | complete | 1/1 | 32/32 | 12 min | 1 |
| [2026-12-17-0526](2026-12-17-0526-m1pro-16g-parson-array-find-single-pi-qwen-35b-fast/report.md) | m1pro-16g | parson-array-find | single | qwen-35b UD-IQ2_XXS · fast · pi · no compaction | 16g-single-session | complete | 2/2 | 15/15 | 7 min | 1 |
| [2026-12-17-0500](2026-12-17-0500-m1pro-16g-sales-report-single-pi-bonsai-fast/report.md) | m1pro-16g | sales-report | single | bonsai PTQ1_0 · fast · pi · no compaction | 16g-single-session | complete | 1/1 | 25/25 | 26 min | 1 |
| [2026-12-17-0407](2026-12-17-0407-m1pro-16g-semver-tests-single-pi-bonsai-fast/report.md) | m1pro-16g | semver-tests | single | bonsai PTQ1_0 · fast · pi · no compaction | 16g-single-session | stopped | 0/2 | 24/50 | 53 min | 1 |
| [2026-12-17-0338](2026-12-17-0338-m1pro-16g-signup-a11y-single-pi-bonsai-fast/report.md) | m1pro-16g | signup-a11y | single | bonsai PTQ1_0 · fast · pi · no compaction | 16g-single-session | complete | 2/2 | 35/35 | 29 min | 1 |
| [2026-12-17-0317](2026-12-17-0317-m1pro-16g-sqlite-reports-single-pi-bonsai-fast/report.md) | m1pro-16g | sqlite-reports | single | bonsai PTQ1_0 · fast · pi · no compaction | 16g-single-session | stopped | 0/1 | 0/32 | 22 min | 1 |
| [2026-12-17-0256](2026-12-17-0256-m1pro-16g-parson-array-find-single-pi-bonsai-fast/report.md) | m1pro-16g | parson-array-find | single | bonsai PTQ1_0 · fast · pi · no compaction | 16g-single-session | complete | 2/2 | 15/15 | 21 min | 1 |
| [2026-12-17-0200](2026-12-17-0200-m1pro-16g-ledger-import-vague-multi-pi-qwen-35b-fast/report.md) | m1pro-16g | ledger-import-vague | multi | qwen-35b UD-IQ2_XXS · fast · pi | 16g-vague-prompt | complete | 1/2 | 17/20 | 55 min | 8 |
| [2026-12-17-0046](2026-12-17-0046-m1pro-16g-ledger-import-vague-multi-pi-bonsai-fast/report.md) | m1pro-16g | ledger-import-vague | multi | bonsai PTQ1_0 · fast · pi | 16g-vague-prompt | complete | 1/2 | 13/20 | 1.2 h | 6 |
| [2026-12-16-2353](2026-12-16-2353-m1pro-16g-parson-json-pointer-multi-pi-qwen-35b-fast/report.md) | m1pro-16g | parson-json-pointer | multi | qwen-35b UD-IQ2_XXS · fast · pi | 16g-defaults | complete | 1/2 | 43/44 | 53 min | 6 |
| [2026-12-16-2336](2026-12-16-2336-m1pro-16g-parson-array-find-multi-pi-qwen-35b-fast/report.md) | m1pro-16g | parson-array-find | multi | qwen-35b UD-IQ2_XXS · fast · pi | 16g-defaults | complete | 2/2 | 15/15 | 17 min | 3 |
| [2026-12-16-2325](2026-12-16-2325-m1pro-16g-parson-array-find-single-pi-qwen-35b-lite/report.md) | m1pro-16g | parson-array-find | single | qwen-35b UD-IQ2_XXS · lite · pi · no compaction | 16g-defaults | complete | 2/2 | 15/15 | 12 min | 1 |
| [2026-12-16-2156](2026-12-16-2156-m1pro-16g-parson-json-pointer-multi-pi-bonsai-fast/report.md) | m1pro-16g | parson-json-pointer | multi | bonsai PTQ1_0 · fast · pi | 16g-defaults | complete | 1/2 | 43/44 | 1.4 h | 6 |
| [2026-12-16-2126](2026-12-16-2126-m1pro-16g-parson-array-find-multi-pi-bonsai-fast/report.md) | m1pro-16g | parson-array-find | multi | bonsai PTQ1_0 · fast · pi | 16g-defaults | complete | 2/2 | 15/15 | 30 min | 3 |
| [2026-12-16-2110](2026-12-16-2110-m1pro-16g-parson-array-find-single-pi-bonsai-lite/report.md) | m1pro-16g | parson-array-find | single | bonsai PTQ1_0 · lite · pi · no compaction | 16g-defaults | complete | 2/2 | 15/15 | 16 min | 1 |
| 2026-12-16-1947 | m1pro-16g | parson-json-pointer | multi | aitherzeal · fast · pi | 16g-showdown-candidates | failed | – | – | – | – |
| [2026-12-16-1923](2026-12-16-1923-m1pro-16g-parson-array-find-multi-pi-mtp-qwen-35b/report.md) | m1pro-16g | parson-array-find | multi | qwen-35b UD-IQ2_XXS · mtp-qwen-35b · pi | 16g-showdown-candidates | complete | 2/2 | 15/15 | 24 min | 5 |
| [2026-12-16-1605](2026-12-16-1605-m1pro-16g-parson-json-patch-multi-pi-fast64-ptq1/report.md) | m1pro-16g | parson-json-patch | multi | bonsai PTQ1_0 · fast64-ptq1 · pi | 16g-profile-design | interrupted | 1/2 | – | 24 min | 2 |
| [2026-12-16-1452](2026-12-16-1452-m1pro-16g-parson-json-pointer-multi-pi-qwen-35b-lite/report.md) | m1pro-16g | parson-json-pointer | multi | qwen-35b UD-IQ2_XXS · lite · pi | 16g-profile-design | complete | 1/2 | 0/44 | 1.2 h | 6 |
| [2026-12-16-1309](2026-12-16-1309-m1pro-16g-parson-json-pointer-multi-pi-lite48-ptq1/report.md) | m1pro-16g | parson-json-pointer | multi | bonsai PTQ1_0 · lite48-ptq1 · pi | 16g-profile-design | complete | 2/2 | 44/44 | 1.7 h | 5 |
| [2026-12-16-0854](2026-12-16-0854-m1pro-16g-parson-json-pointer-multi-pi-fast64-ptq1/report.md) | m1pro-16g | parson-json-pointer | multi | bonsai PTQ1_0 · fast64-ptq1 · pi | 16g-profile-design | complete | 2/2 | 44/44 | 4.2 h | 6 |
| [2026-12-16-0647](2026-12-16-0647-m1pro-16g-parson-json-patch-multi-pi-fast-qwen-35b/report.md) | m1pro-16g | parson-json-patch | multi | qwen-35b UD-IQ2_XXS · fast-qwen-35b · pi | 16g-profile-design | interrupted | 0/2 | – | 51 min | 5 |
| [2026-12-16-0629](2026-12-16-0629-m1pro-16g-parson-json-patch-multi-pi-fast-qwen-35b/report.md) | m1pro-16g | parson-json-patch | multi | qwen-35b UD-IQ2_XXS · fast-qwen-35b · pi | 16g-profile-design | interrupted | 1/2 | – | 16 min | 2 |
| [2026-12-16-0435](2026-12-16-0435-m1pro-16g-parson-json-pointer-multi-pi-fast-pq2/report.md) | m1pro-16g | parson-json-pointer | multi | bonsai PQ2_0 · fast-pq2 · pi | 16g-profile-design | complete | 2/2 | 44/44 | 1.9 h | 5 |
| [2026-12-15-1909](2026-12-15-1909-m1pro-16g-parson-json-pointer-multi-pi-fast-ptq1/report.md) | m1pro-16g | parson-json-pointer | multi | bonsai PTQ1_0 · fast-ptq1 · pi | 16g-prismml | interrupted | 2/2 | – | 1.5 h | 5 |
| [2026-12-15-1848](2026-12-15-1848-m1pro-16g-parson-json-pointer-multi-pi-fast-ptq1/report.md) | m1pro-16g | parson-json-pointer | multi | bonsai PTQ1_0 · fast-ptq1 · pi | 16g-prismml | interrupted | 1/2 | – | 0 min | 1 |
| [2026-12-15-1010](2026-12-15-1010-m1pro-16g-parson-json-pointer-multi-pi-fast-ptq1/report.md) | m1pro-16g | parson-json-pointer | multi | bonsai PTQ1_0 · fast-ptq1 · pi | 16g-prismml | interrupted | 1/2 | – | 4 min | 1 |
| [2026-12-15-0949](2026-12-15-0949-m1pro-16g-parson-json-pointer-multi-pi-fast-ptq1/report.md) | m1pro-16g | parson-json-pointer | multi | bonsai PTQ1_0 · fast-ptq1 · pi | 16g-prismml | interrupted | 1/2 | – | 6 min | 1 |
| [2026-12-15-0059](2026-12-15-0059-m1pro-16g-parson-json-patch-multi-pi-qwen-35b/report.md) | m1pro-16g | parson-json-patch | multi | qwen-35b UD-IQ2_XXS · qwen-35b · pi | 16g-qwen-35b | complete | 2/2 | 124/124 | 1.8 h | 10 |
| [2026-12-15-0001](2026-12-15-0001-m1pro-16g-parson-json-pointer-multi-pi-qwen-35b/report.md) | m1pro-16g | parson-json-pointer | multi | qwen-35b UD-IQ2_XXS · qwen-35b · pi | 16g-qwen-35b | complete | 1/2 | 43/44 | 58 min | 7 |
| [2026-12-14-2348](2026-12-14-2348-m1pro-16g-parson-array-find-multi-pi-qwen-35b/report.md) | m1pro-16g | parson-array-find | multi | qwen-35b UD-IQ2_XXS · qwen-35b · pi | 16g-qwen-35b | complete | 2/2 | 15/15 | 13 min | 4 |
| [2026-12-14-2335](2026-12-14-2335-m1pro-16g-parson-array-find-single-pi-qwen-35b-lite/report.md) | m1pro-16g | parson-array-find | single | qwen-35b UD-IQ2_XXS · lite · pi · no compaction | 16g-qwen-35b | complete | 2/2 | 15/15 | 13 min | 1 |
| [2026-12-14-2244](2026-12-14-2244-m1pro-16g-parson-json-pointer-multi-pi-qwen-35b/report.md) | m1pro-16g | parson-json-pointer | multi | qwen-35b UD-IQ2_XXS · qwen-35b · pi | 16g-new-models | interrupted | 1/2 | – | 25 min | 3 |
| [2026-12-14-0745](2026-12-14-0745-m1pro-16g-parson-array-find-multi-long/report.md) | m1pro-16g | parson-array-find | multi | bonsai Q2_0 · long · kilo |  | complete | 2/2 | 15/15 | 1.0 h | 4 |
| [2026-12-14-0655](2026-12-14-0655-m1pro-16g-sqlite-reports-single-pi-fast/report.md) | m1pro-16g | sqlite-reports | single | bonsai Q2_0 · fast · pi · no compaction |  | stopped | 1/1 | 32/32 | 51 min | 1 |
| [2026-12-14-0529](2026-12-14-0529-m1pro-16g-ledger-import-vague-multi-pi-fast/report.md) | m1pro-16g | ledger-import-vague | multi | bonsai Q2_0 · fast · pi |  | complete | 1/2 | 13/20 | 1.4 h | 7 |
| [2026-12-13-2327](2026-12-13-2327-m1pro-16g-parson-json-patch-multi-pi-fast/report.md) | m1pro-16g | parson-json-patch | multi | bonsai Q2_0 · fast · pi |  | failed | 0/2 | – | 6.0 h | 7 |
| [2026-12-13-1959](2026-12-13-1959-m1pro-16g-signup-a11y-multi-pi-fast/report.md) | m1pro-16g | signup-a11y | multi | bonsai Q2_0 · fast · pi |  | complete | 2/2 | 35/35 | 3.5 h | 10 |
| [2026-12-13-1809](2026-12-13-1809-m1pro-16g-parson-json-pointer-multi-pi-fast/report.md) | m1pro-16g | parson-json-pointer | multi | bonsai Q2_0 · fast · pi |  | complete | 2/2 | 44/44 | 1.8 h | 6 |
| 2026-12-12-1156 | m1pro-16g | semver-tests | multi | bonsai Q2_0 · fast · pi | 16g-all | interrupted | – | – | 0 min | 1 |
| [2026-12-12-0823](2026-12-12-0823-m1pro-16g-signup-a11y-multi-pi-fast/report.md) | m1pro-16g | signup-a11y | multi | bonsai Q2_0 · fast · pi | 16g-all | complete | 1/2 | 33/35 | 3.5 h | 14 |
| [2026-12-12-0617](2026-12-12-0617-m1pro-16g-sqlite-reports-multi-pi-fast/report.md) | m1pro-16g | sqlite-reports | multi | bonsai Q2_0 · fast · pi | 16g-all | complete | 0/1 | 30/32 | 2.1 h | 15 |
| [2026-12-12-0230](2026-12-12-0230-m1pro-16g-orderdesk-refactor-multi-pi-fast/report.md) | m1pro-16g | orderdesk-refactor | multi | bonsai Q2_0 · fast · pi | 16g-all | complete | 1/2 | 69/71 | 3.8 h | 11 |
| [2026-12-11-1919](2026-12-11-1919-m1pro-16g-parson-json-patch-multi-pi-fast/report.md) | m1pro-16g | parson-json-patch | multi | bonsai Q2_0 · fast · pi | 16g-all | complete | 1/2 | 123/124 | 7.2 h | 10 |
| [2026-12-11-0309](2026-12-11-0309-m1pro-16g-parson-json-patch-multi-pi-fast/report.md) | m1pro-16g | parson-json-patch | multi | bonsai Q2_0 · fast · pi | 16g-all | interrupted | 1/2 | – | 9.5 h | 13 |
| [2026-12-10-2333](2026-12-10-2333-m1pro-16g-parson-json-pointer-multi-pi-fast/report.md) | m1pro-16g | parson-json-pointer | multi | bonsai Q2_0 · fast · pi | 16g-all | complete | 2/2 | 44/44 | 3.6 h | 9 |
| [2026-12-10-2241](2026-12-10-2241-m1pro-16g-parson-array-find-multi-pi-fast/report.md) | m1pro-16g | parson-array-find | multi | bonsai Q2_0 · fast · pi | 16g-all | complete | 2/2 | 15/15 | 52 min | 4 |
| [2026-12-10-0959](2026-12-10-0959-m1pro-16g-semver-tests-single-pi-fast/report.md) | m1pro-16g | semver-tests | single | bonsai Q2_0 · fast · pi · no compaction | 16g-breadth | interrupted | 0/2 | – | 39 min | 1 |
| [2026-12-10-0847](2026-12-10-0847-m1pro-16g-signup-a11y-single-pi-fast/report.md) | m1pro-16g | signup-a11y | single | bonsai Q2_0 · fast · pi · no compaction | 16g-breadth | complete | 2/2 | 35/35 | 1.2 h | 1 |
| [2026-12-10-0826](2026-12-10-0826-m1pro-16g-sqlite-reports-single-pi-fast/report.md) | m1pro-16g | sqlite-reports | single | bonsai Q2_0 · fast · pi · no compaction | 16g-breadth | stopped | 0/1 | 0/32 | 21 min | 1 |
| [2026-12-10-0646](2026-12-10-0646-m1pro-16g-sales-report-multi-pi-fast/report.md) | m1pro-16g | sales-report | multi | bonsai Q2_0 · fast · pi | 16g-breadth | complete | 1/1 | 25/25 | 1.7 h | 7 |
| [2026-12-10-0341](2026-12-10-0341-m1pro-16g-semver-tests-multi-pi-fast/report.md) | m1pro-16g | semver-tests | multi | bonsai Q2_0 · fast · pi | 16g-breadth | complete | 1/2 | 48/50 | 3.1 h | 9 |
| [2026-12-10-0023](2026-12-10-0023-m1pro-16g-signup-a11y-multi-pi-fast/report.md) | m1pro-16g | signup-a11y | multi | bonsai Q2_0 · fast · pi | 16g-breadth | complete | 2/2 | 35/35 | 3.3 h | 12 |
| [2026-12-09-2136](2026-12-09-2136-m1pro-16g-sqlite-reports-multi-pi-fast/report.md) | m1pro-16g | sqlite-reports | multi | bonsai Q2_0 · fast · pi | 16g-breadth | complete | 1/1 | 32/32 | 2.8 h | 15 |
| [2026-12-09-1647](2026-12-09-1647-m1pro-16g-parson-array-find-multi-fast/report.md) | m1pro-16g | parson-array-find | multi | bonsai Q2_0 · fast · kilo |  | interrupted | 1/2 | – | 20 min | 1 |
| 2026-12-09-1402 | m1pro-16g | parson-json-patch | multi | bonsai Q2_0 · fast64 · pi | hard-16g | failed | – | – | – | – |
| [2026-12-09-0247](2026-12-09-0247-m1pro-16g-parson-json-patch-multi-pi-long/report.md) | m1pro-16g | parson-json-patch | multi | bonsai Q2_0 · long · pi | hard-16g | complete | 1/2 | 123/124 | 11.2 h | 9 |
| [2026-12-08-2122](2026-12-08-2122-m1pro-16g-parson-json-patch-multi-pi-fast/report.md) | m1pro-16g | parson-json-patch | multi | bonsai Q2_0 · fast · pi | hard-16g | stopped | 2/2 | 124/124 | 5.4 h | 9 |
| [2026-12-08-1847](2026-12-08-1847-m1pro-16g-parson-json-pointer-multi-pi-fast/report.md) | m1pro-16g | parson-json-pointer | multi | bonsai Q2_0 · fast · pi | local-16g | complete | 2/2 | 44/44 | 2.2 h | 7 |
| [2026-12-08-1513](2026-12-08-1513-m1pro-16g-parson-array-find-multi-pi-lite/report.md) | m1pro-16g | parson-array-find | multi | bonsai Q2_0 · lite · pi |  | complete | 2/2 | 15/15 | 46 min | 3 |
| [2026-12-08-1501](2026-12-08-1501-m1pro-16g-parson-json-pointer-multi-pi-fast/report.md) | m1pro-16g | parson-json-pointer | multi | bonsai Q2_0 · fast · pi | local-16g | interrupted | 1/2 | – | 12 min | 1 |
| [2026-12-08-1421](2026-12-08-1421-m1pro-16g-parson-array-find-multi-pi-fast/report.md) | m1pro-16g | parson-array-find | multi | bonsai Q2_0 · fast · pi | local-16g | complete | 2/2 | 15/15 | 39 min | 4 |
| [2026-12-08-1321](2026-12-08-1321-m1pro-16g-parson-array-find-single-pi-lite/report.md) | m1pro-16g | parson-array-find | single | bonsai Q2_0 · lite · pi | local-16g | timeout | 2/2 | 15/15 | 60 min | 1 |
| [2026-12-08-0950](2026-12-08-0950-m1pro-16g-parson-json-pointer-multi-pi-fast64/report.md) | m1pro-16g | parson-json-pointer | multi | bonsai Q2_0 · fast64 · pi | next-16g | complete | 1/2 | 40/44 | 2.9 h | 7 |
| [2026-12-08-0946](2026-12-08-0946-m1pro-16g-parson-json-pointer-multi-pi-fast64/report.md) | m1pro-16g | parson-json-pointer | multi | bonsai Q2_0 · fast64 · pi | next-16g | interrupted | 1/2 | – | 0 min | – |
| [2026-12-08-0504](2026-12-08-0504-m1pro-16g-parson-json-pointer-multi-pi-fast/report.md) | m1pro-16g | parson-json-pointer | multi | bonsai Q2_0 · fast · pi · effort low | next-16g | stopped | 1/2 | 43/44 | 4.7 h | 9 |
| [2026-12-08-0103](2026-12-08-0103-m1pro-16g-parson-json-pointer-multi-pi-fast-b1k/report.md) | m1pro-16g | parson-json-pointer | multi | bonsai Q2_0 · fast-b1k · pi | next-16g | complete | 1/2 | 43/44 | 4.0 h | 7 |
| [2026-12-07-2145](2026-12-07-2145-m1pro-16g-parson-json-pointer-multi-pi-lite/report.md) | m1pro-16g | parson-json-pointer | multi | bonsai Q2_0 · lite · pi | next-16g | complete | 1/2 | 43/44 | 3.3 h | 7 |
| [2026-12-07-1711](2026-12-07-1711-m1pro-16g-parson-array-find-single-pi-long/report.md) | m1pro-16g | parson-array-find | single | bonsai Q2_0 · long · pi | harness-16g | complete | 2/2 | 15/15 | 49 min | 1 |
| [2026-12-07-1535](2026-12-07-1535-m1pro-16g-parson-array-find-multi-pi-long/report.md) | m1pro-16g | parson-array-find | multi | bonsai Q2_0 · long · pi | harness-16g | complete | 2/2 | 15/15 | 1.6 h | 8 |
| [2026-12-07-1447](2026-12-07-1447-m1pro-16g-parson-array-find-single-long/report.md) | m1pro-16g | parson-array-find | single | bonsai Q2_0 · long · kilo | harness-16g | complete | 2/2 | 15/15 | 48 min | 1 |
| [2026-12-07-1444](2026-12-07-1444-m1pro-16g-parson-array-find-multi-pi-long/report.md) | m1pro-16g | parson-array-find | multi | bonsai Q2_0 · long · pi |  | interrupted | 1/2 | – | 2 min | 1 |
| [2026-12-07-1443](2026-12-07-1443-m1pro-16g-parson-array-find-single-long/report.md) | m1pro-16g | parson-array-find | single | bonsai Q2_0 · long · kilo | harness-16g | interrupted | 1/2 | – | 0 min | – |
| [2026-12-07-1348](2026-12-07-1348-m1pro-16g-parson-array-find-multi-pi-long/report.md) | m1pro-16g | parson-array-find | multi | bonsai Q2_0 · long · pi | harness-16g | interrupted | 2/2 | – | 29 min | 4 |
| [2026-12-07-1132](2026-12-07-1132-m1pro-16g-parson-array-find-multi-long/report.md) | m1pro-16g | parson-array-find | multi | bonsai Q2_0 · long · kilo | harness-16g | complete | 2/2 | 15/15 | 2.2 h | 10 |
| [2026-12-07-0440](2026-12-07-0440-m1pro-16g-parson-json-pointer-multi-long/report.md) | m1pro-16g | parson-json-pointer | multi | bonsai Q2_0 · long · kilo | harness-16g | complete | 2/2 | 44/44 | 6.8 h | 9 |
| [2026-12-06-2012](2026-12-06-2012-m1pro-16g-parson-json-pointer-multi-pi-long/report.md) | m1pro-16g | parson-json-pointer | multi | bonsai Q2_0 · long · pi | harness-16g | complete | 2/2 | 44/44 | 8.5 h | 16 |
| [2026-12-06-1802](2026-12-06-1802-m1pro-16g-parson-json-pointer-multi-pi-long/report.md) | m1pro-16g | parson-json-pointer | multi | bonsai Q2_0 · long · pi | harness-16g | interrupted | 1/2 | – | 1 min | 1 |
| [2026-12-06-1405](2026-12-06-1405-m1pro-16g-parson-json-pointer-multi-pi-fast48b-2/report.md) | m1pro-16g | parson-json-pointer | multi | bonsai Q2_0 · fast48b · pi | harness-16g | complete | 2/2 | 44/44 | 3.9 h | 11 |
| [2026-12-06-1405](2026-12-06-1405-m1pro-16g-parson-json-pointer-multi-pi-fast48b/report.md) | m1pro-16g | parson-json-pointer | multi | bonsai Q2_0 · fast48b · pi | harness-16g | interrupted | 1/2 | – | 0 min | 1 |
| [2026-12-06-1311](2026-12-06-1311-m1pro-16g-parson-json-pointer-multi-pi-fast48b/report.md) | m1pro-16g | parson-json-pointer | multi | bonsai Q2_0 · fast48b · pi | harness-16g | interrupted | 1/2 | – | 37 min | 3 |
| [2026-12-06-0718](2026-12-06-0718-m1pro-16g-parson-json-pointer-multi-pi-long/report.md) | m1pro-16g | parson-json-pointer | multi | bonsai Q2_0 · long · pi | harness-16g | complete | 2/2 | 44/44 | 5.9 h | 11 |
| [2026-12-05-2227](2026-12-05-2227-m1pro-16g-parson-json-pointer-multi-long/report.md) | m1pro-16g | parson-json-pointer | multi | bonsai Q2_0 · long · kilo | harness-16g | complete | 1/2 | 42/44 | 8.8 h | 12 |
| [2026-12-05-0639](2026-12-05-0639-m1pro-16g-parson-json-pointer-single-max/report.md) | m1pro-16g | parson-json-pointer | single | bonsai Q2_0 · max · kilo | debug-16g | complete | 2/2 | 44/44 | 6.9 h | 1 |
| [2026-12-05-0021](2026-12-05-0021-m1pro-16g-parson-json-pointer-multi-lite/report.md) | m1pro-16g | parson-json-pointer | multi | bonsai Q2_0 · lite · kilo | debug-16g | failed | 0/2 | – | 6.3 h | 13 |
| [2026-12-04-2006](2026-12-04-2006-m1pro-16g-parson-json-pointer-multi-fast/report.md) | m1pro-16g | parson-json-pointer | multi | bonsai Q2_0 · fast · kilo | debug-16g | complete | 1/2 | 42/44 | 4.2 h | 13 |
| [2026-12-04-1540](2026-12-04-1540-m1pro-16g-parson-json-pointer-multi-long/report.md) | m1pro-16g | parson-json-pointer | multi | bonsai Q2_0 · long · kilo | debug-16g | complete | 2/2 | 44/44 | 4.4 h | 10 |
| [2026-12-04-1122](2026-12-04-1122-m1pro-16g-parson-json-pointer-multi-long/report.md) | m1pro-16g | parson-json-pointer | multi | bonsai Q2_0 · long · kilo · effort medium | debug-16g | complete | 2/2 | 44/44 | 4.3 h | 9 |
| [2026-12-04-1117](2026-12-04-1117-m1pro-16g-parson-json-pointer-multi-long/report.md) | m1pro-16g | parson-json-pointer | multi | bonsai Q2_0 · long · kilo · effort medium | debug-16g | interrupted | 1/2 | – | 3 min | 1 |
| [2026-12-04-1110](2026-12-04-1110-m1pro-16g-parson-json-pointer-multi-long/report.md) | m1pro-16g | parson-json-pointer | multi | bonsai Q2_0 · long · kilo · effort medium | debug-16g | interrupted | 1/2 | – | 6 min | 1 |
| [2026-12-04-1102](2026-12-04-1102-m1pro-16g-parson-json-pointer-multi-long/report.md) | m1pro-16g | parson-json-pointer | multi | bonsai Q2_0 · long · kilo · effort medium | debug-16g | interrupted | 1/2 | – | 6 min | 1 |
| [2026-12-04-1038](2026-12-04-1038-m1pro-16g-parson-json-pointer-multi-long/report.md) | m1pro-16g | parson-json-pointer | multi | bonsai Q2_0 · long · kilo · effort medium | debug-16g | interrupted | 1/2 | – | 0 min | – |
| [2026-12-04-0824](2026-12-04-0824-m1pro-16g-parson-json-pointer-multi-fast/report.md) | m1pro-16g | parson-json-pointer | multi | bonsai Q2_0 · fast · kilo | debug-16g | interrupted | 2/2 | – | 2.1 h | 9 |
| [2026-12-04-0307](2026-12-04-0307-m1pro-16g-parson-json-pointer-multi-max/report.md) | m1pro-16g | parson-json-pointer | multi | bonsai Q2_0 · max · kilo | debug-16g | complete | 2/2 | 44/44 | 5.3 h | 10 |
| [2026-12-03-2252](2026-12-03-2252-m1pro-16g-parson-json-pointer-multi-long/report.md) | m1pro-16g | parson-json-pointer | multi | bonsai Q2_0 · long · kilo | debug-16g | complete | 1/2 | 43/44 | 4.2 h | 13 |
| [2026-12-03-1757](2026-12-03-1757-m1pro-16g-parson-json-pointer-single-max/report.md) | m1pro-16g | parson-json-pointer | single | bonsai Q2_0 · max · kilo | local | interrupted | 1/2 | – | 13 min | 1 |
| [2026-12-03-1014](2026-12-03-1014-parson-json-pointer-single-max/report.md) | m1pro-16g | parson-json-pointer | single | bonsai Q2_0 · max · kilo | local | interrupted | 0/2 | – | 1.4 h | 1 |
| [2026-12-02-2019](2026-12-02-2019-parson-json-pointer-multi-long/report.md) | m1pro-16g | parson-json-pointer | multi | bonsai Q2_0 · long · kilo | local | complete | 2/2 | 44/44 | 13.9 h | 12 |
| 2026-12-02-1943 | m1pro-16g | parson-json-pointer | single | bonsai Q2_0 · max · kilo | local | failed | – | – | – | – |
| 2026-12-02-1943 | m1pro-16g | parson-json-pointer | multi | bonsai Q2_0 · fast · kilo | local | failed | – | – | – | – |
| [2026-12-02-1411](2026-12-02-1411-parson-array-find-multi-long/report.md) | m1pro-16g | parson-array-find | multi | bonsai Q2_0 · long · kilo | local | complete | 2/2 | 15/15 | 2.4 h | 9 |
| [2026-12-02-1324](2026-12-02-1324-parson-array-find-single-long/report.md) | m1pro-16g | parson-array-find | single | bonsai Q2_0 · long · kilo | local | complete | 2/2 | 15/15 | 29 min | 1 |
| [2026-12-01-pars](2026-12-01-parson-json-pointer-single-max/report.md) | m1pro-16g | parson-json-pointer | single | bonsai Q2_0 · max · kilo |  | complete | 2/2 | 44/44 | – | – |
