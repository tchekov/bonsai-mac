# Older eval runs

<!-- bonsai writes this page after every run, from every run.json and benchmark file: don't edit it. -->

168 runs and 63 benchmarks on 1 machine, 2026-12-01 to 2026-12-23. What a run is and how to make one: [evals/README.md](../../README.md). What the passes through a suite found: `../../passes/legacy/<suite>/<pass>/analysis.md`.

From before the current version of the problems (evals/problems/CHANGELOG.md). Up to 14 December 2026 bonsai and the suites were still changing too, so a setup's runs may differ in more than the setup. The runs since: [runs/README.md](../README.md).

## Results

The score and the time of each model; a score links to its run. *Scored by* says what it counts, for example milestones. Several runs show the lowest and highest. *How*: the mode (multi: the task loop, single: one session) and the profile. A run that ended before the agent was finished says why. Runs without a result only show up when there is no other. A cloud model has no profile and may compact its context, whatever its row says.

Version 1.0 of the problems. One run is one sample: identical runs have differed by two hours.

### Apple M1 Pro · 16 GB (`m1pro-16g`)

168 runs, 63 benchmarks · macOS 26.7.3 · bonsai 0.2.0, 0.3.0, 0.4.0, 0.5.0, 0.5.1, 0.6.0, 0.7.0, 0.7.1, 1.0.

| problem | how | scored by | bonsai PQ2_0 | bonsai PTQ1_0 | bonsai Q2_0 | qwen-35b UD-IQ2_XXS | glimmer UD-IQ2_XXS | aitherzeal | kilo/qwen/qwen3.8-27b |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| parson-array-find | multi · fast | tests |  | [15/15](2026-12-16-2126-m1pro-16g-parson-array-find-multi-pi-bonsai-fast/report.md) · 30 min | 15/15 · 39–52 min · 2 runs | [15/15](2026-12-16-2336-m1pro-16g-parson-array-find-multi-pi-qwen-35b-fast/report.md) · 17 min | [15/15](2026-12-21-2313-m1pro-16g-parson-array-find-multi-pi-glimmer-fast/report.md) · 57 min |  |  |
| parson-array-find | multi · fast · kilo | tests |  |  | interrupted |  |  |  |  |
| parson-array-find | multi · lite | tests |  |  | [15/15](2026-12-08-1513-m1pro-16g-parson-array-find-multi-pi-lite/report.md) · 46 min |  |  |  |  |
| parson-array-find | multi · long | tests |  |  | [15/15](2026-12-07-1535-m1pro-16g-parson-array-find-multi-pi-long/report.md) · 1.6 h |  |  |  |  |
| parson-array-find | multi · long · kilo | tests |  |  | 15/15 · 1.0–2.4 h · 3 runs |  |  |  |  |
| parson-array-find | multi · mtp-qwen-35b | tests |  |  |  | [15/15](2026-12-16-1923-m1pro-16g-parson-array-find-multi-pi-mtp-qwen-35b/report.md) · 24 min |  |  |  |
| parson-array-find | multi · qwen-35b | tests |  |  |  | [15/15](2026-12-14-2348-m1pro-16g-parson-array-find-multi-pi-qwen-35b/report.md) · 13 min |  |  |  |
| parson-array-find | single · fast · no compaction | tests |  | [15/15](2026-12-17-0256-m1pro-16g-parson-array-find-single-pi-bonsai-fast/report.md) · 21 min |  | [15/15](2026-12-17-0526-m1pro-16g-parson-array-find-single-pi-qwen-35b-fast/report.md) · 7 min | [15/15](2026-12-22-0335-m1pro-16g-parson-array-find-single-pi-glimmer-fast/report.md) · 22 min |  |  |
| parson-array-find | single · kilo | tests |  |  |  |  |  |  | [15/15](2026-12-20-1902-m1pro-16g-parson-array-find-single-kilo-qwen-qwen3.8-27b/report.md) · 3 min |
| parson-array-find | single · lite | tests |  |  | [15/15](2026-12-08-1321-m1pro-16g-parson-array-find-single-pi-lite/report.md) · 60 min · time limit |  |  |  |  |
| parson-array-find | single · lite · no compaction | tests |  | [15/15](2026-12-16-2110-m1pro-16g-parson-array-find-single-pi-bonsai-lite/report.md) · 16 min |  | 15/15 · 12–13 min · 2 runs | [15/15](2026-12-21-2257-m1pro-16g-parson-array-find-single-pi-glimmer-lite/report.md) · 15 min |  |  |
| parson-array-find | single · long | tests |  |  | [15/15](2026-12-07-1711-m1pro-16g-parson-array-find-single-pi-long/report.md) · 49 min |  |  |  |  |
| parson-array-find | single · long · kilo | tests |  |  | 15/15 · 29–48 min · 2 runs |  |  |  |  |
| ledger-import | multi · fast | tests |  | 13–14/20 · 58 min–1.2 h · 2 runs | [13/20](2026-12-14-0529-m1pro-16g-ledger-import-multi-pi-fast/report.md) · 1.4 h | 15–17/20 · 34–55 min · 2 runs | [16/20](2026-12-22-0140-m1pro-16g-ledger-import-multi-pi-glimmer-fast/report.md) · 1.9 h |  |  |
| ledger-import | single · long · no compaction | tests |  |  |  | [18/20](2026-12-21-0903-m1pro-16g-ledger-import-single-pi-qwen-35b-long/report.md) · 24 min |  |  |  |
| sales-report | multi · fast | tests |  | 25/25 · 2.0–2.3 h · 2 runs | [25/25](2026-12-10-0646-m1pro-16g-sales-report-multi-pi-fast/report.md) · 1.7 h | [25/25](2026-12-18-0127-m1pro-16g-sales-report-multi-pi-qwen-35b-fast/report.md) · 1.1 h | [25/25](2026-12-23-0505-m1pro-16g-sales-report-multi-pi-glimmer-fast/report.md) · 2.6 h |  |  |
| sales-report | single · fast · no compaction | tests |  | [25/25](2026-12-17-0500-m1pro-16g-sales-report-single-pi-bonsai-fast/report.md) · 26 min |  | 14–25/25 · 20–21 min · 2 runs | [14/25](2026-12-22-0609-m1pro-16g-sales-report-single-pi-glimmer-fast/report.md) · 34 min |  |  |
| orderdesk-refactor | multi · fast | tests |  | [71/71](2026-12-19-0039-m1pro-16g-orderdesk-refactor-multi-pi-bonsai-fast/report.md) · 2.8 h | [69/71](2026-12-12-0230-m1pro-16g-orderdesk-refactor-multi-pi-fast/report.md) · 3.8 h | 53–71/71 · 1.7–2.7 h · 3 runs |  |  |  |
| orderdesk-refactor | single · long · no compaction | tests |  |  |  | [71/71](2026-12-21-0505-m1pro-16g-orderdesk-refactor-single-pi-qwen-35b-long/report.md) · 43 min |  |  |  |
| parson-json-patch | multi · fast | tests |  | [124/124](2026-12-18-1810-m1pro-16g-parson-json-patch-multi-pi-bonsai-fast/report.md) · 6.5 h | 123–124/124 · 5.4–7.2 h · 2 runs | 123–124/124 · 2.5–5.7 h · 3 runs | interrupted |  |  |
| parson-json-patch | multi · fast-qwen-35b | tests |  |  |  | interrupted |  |  |  |
| parson-json-patch | multi · fast64 | – |  |  | failed |  |  |  |  |
| parson-json-patch | multi · fast64-ptq1 | tests |  | interrupted |  |  |  |  |  |
| parson-json-patch | multi · long | tests |  |  | [123/124](2026-12-09-0247-m1pro-16g-parson-json-patch-multi-pi-long/report.md) · 11.2 h |  |  |  |  |
| parson-json-patch | multi · qwen-35b | tests |  |  |  | [124/124](2026-12-15-0059-m1pro-16g-parson-json-patch-multi-pi-qwen-35b/report.md) · 1.8 h |  |  |  |
| parson-json-patch | single · kilo | tests |  |  |  |  |  |  | [124/124](2026-12-20-1912-m1pro-16g-parson-json-patch-single-kilo-qwen-qwen3.8-27b/report.md) · 21 min |
| parson-json-patch | single · long · no compaction | tests |  |  |  | [123/124](2026-12-21-0548-m1pro-16g-parson-json-patch-single-pi-qwen-35b-long/report.md) · 1.1 h · context full |  |  |  |
| parson-json-pointer | multi · fast | tests |  | 43–44/44 · 1.4–1.6 h · 2 runs | 44/44 · 1.8–3.6 h · 3 runs | 43/44 · 44–53 min · 2 runs | 44/44 · 1.5–1.6 h · 2 runs | failed |  |
| parson-json-pointer | multi · fast · effort low | tests |  |  | [43/44](2026-12-08-0504-m1pro-16g-parson-json-pointer-multi-pi-fast/report.md) · 4.7 h · stopped |  |  |  |  |
| parson-json-pointer | multi · fast · kilo | tests |  |  | [42/44](2026-12-04-2006-m1pro-16g-parson-json-pointer-multi-fast/report.md) · 4.2 h |  |  |  |  |
| parson-json-pointer | multi · fast-b1k | tests |  |  | [43/44](2026-12-08-0103-m1pro-16g-parson-json-pointer-multi-pi-fast-b1k/report.md) · 4.0 h |  |  |  |  |
| parson-json-pointer | multi · fast-pq2 | tests | [44/44](2026-12-16-0435-m1pro-16g-parson-json-pointer-multi-pi-fast-pq2/report.md) · 1.9 h |  |  |  |  |  |  |
| parson-json-pointer | multi · fast-ptq1 | tests |  | interrupted |  |  |  |  |  |
| parson-json-pointer | multi · fast48b | tests |  |  | [44/44](2026-12-06-1405-m1pro-16g-parson-json-pointer-multi-pi-fast48b-2/report.md) · 3.9 h |  |  |  |  |
| parson-json-pointer | multi · fast64 | tests |  |  | [40/44](2026-12-08-0950-m1pro-16g-parson-json-pointer-multi-pi-fast64/report.md) · 2.9 h |  |  |  |  |
| parson-json-pointer | multi · fast64-ptq1 | tests |  | [44/44](2026-12-16-0854-m1pro-16g-parson-json-pointer-multi-pi-fast64-ptq1/report.md) · 4.2 h |  |  |  |  |  |
| parson-json-pointer | multi · lite | tests |  |  | [43/44](2026-12-07-2145-m1pro-16g-parson-json-pointer-multi-pi-lite/report.md) · 3.3 h | [0/44](2026-12-16-1452-m1pro-16g-parson-json-pointer-multi-pi-qwen-35b-lite/report.md) · 1.2 h |  |  |  |
| parson-json-pointer | multi · lite · kilo | tests |  |  | failed |  |  |  |  |
| parson-json-pointer | multi · lite48-ptq1 | tests |  | [44/44](2026-12-16-1309-m1pro-16g-parson-json-pointer-multi-pi-lite48-ptq1/report.md) · 1.7 h |  |  |  |  |  |
| parson-json-pointer | multi · long | tests |  |  | 44/44 · 5.9–8.5 h · 2 runs |  |  |  |  |
| parson-json-pointer | multi · long · effort medium · kilo | tests |  |  | [44/44](2026-12-04-1122-m1pro-16g-parson-json-pointer-multi-long/report.md) · 4.3 h |  |  |  |  |
| parson-json-pointer | multi · long · kilo | tests |  |  | 42–44/44 · 4.2–13.9 h · 5 runs |  |  |  |  |
| parson-json-pointer | multi · max · kilo | tests |  |  | [44/44](2026-12-04-0307-m1pro-16g-parson-json-pointer-multi-max/report.md) · 5.3 h |  |  |  |  |
| parson-json-pointer | multi · qwen-35b | tests |  |  |  | [43/44](2026-12-15-0001-m1pro-16g-parson-json-pointer-multi-pi-qwen-35b/report.md) · 58 min |  |  |  |
| parson-json-pointer | single · kilo | tests |  |  |  |  |  |  | [44/44](2026-12-20-1905-m1pro-16g-parson-json-pointer-single-kilo-qwen-qwen3.8-27b/report.md) · 6 min |
| parson-json-pointer | single · long · no compaction | tests |  |  |  | [44/44](2026-12-21-0410-m1pro-16g-parson-json-pointer-single-pi-qwen-35b-long/report.md) · 54 min |  |  |  |
| parson-json-pointer | single · max · kilo | tests |  |  | 44/44 · 6.9 h · 2 runs |  |  |  |  |
| semver-tests | multi · fast | tests |  | [47/50](2026-12-17-1238-m1pro-16g-semver-tests-multi-pi-bonsai-fast/report.md) · 2.4 h | [48/50](2026-12-10-0341-m1pro-16g-semver-tests-multi-pi-fast/report.md) · 3.1 h | [48/50](2026-12-17-2319-m1pro-16g-semver-tests-multi-pi-qwen-35b-fast/report.md) · 2.1 h | [50/50](2026-12-22-2339-m1pro-16g-semver-tests-multi-pi-glimmer-fast/report.md) · 5.4 h |  |  |
| semver-tests | single · fast · no compaction | tests |  | [24/50](2026-12-17-0407-m1pro-16g-semver-tests-single-pi-bonsai-fast/report.md) · 53 min · context full | interrupted | [50/50](2026-12-17-0606-m1pro-16g-semver-tests-single-pi-qwen-35b-fast/report.md) · 36 min · context full | [0/50](2026-12-22-0509-m1pro-16g-semver-tests-single-pi-glimmer-fast/report.md) · 60 min · context full |  |  |
| signup-a11y | multi · fast | tests |  | [35/35](2026-12-17-0941-m1pro-16g-signup-a11y-multi-pi-bonsai-fast/report.md) · 2.6 h | 33–35/35 · 3.3–3.5 h · 3 runs | [35/35](2026-12-17-2144-m1pro-16g-signup-a11y-multi-pi-qwen-35b-fast/report.md) · 1.6 h | [35/35](2026-12-22-2107-m1pro-16g-signup-a11y-multi-pi-glimmer-fast/report.md) · 2.5 h |  |  |
| signup-a11y | single · fast · no compaction | tests |  | [35/35](2026-12-17-0338-m1pro-16g-signup-a11y-single-pi-bonsai-fast/report.md) · 29 min | [35/35](2026-12-10-0847-m1pro-16g-signup-a11y-single-pi-fast/report.md) · 1.2 h | [35/35](2026-12-17-0545-m1pro-16g-signup-a11y-single-pi-qwen-35b-fast/report.md) · 21 min | [35/35](2026-12-22-0430-m1pro-16g-signup-a11y-single-pi-glimmer-fast/report.md) · 39 min |  |  |
| sqlite-reports | multi · fast | tests |  | [30/32](2026-12-17-0703-m1pro-16g-sqlite-reports-multi-pi-bonsai-fast/report.md) · 2.6 h | 30–32/32 · 2.1–2.8 h · 2 runs | 32/32 · 1.1–1.7 h · 3 runs | [32/32](2026-12-22-0643-m1pro-16g-sqlite-reports-multi-pi-glimmer-fast/report.md) · 2.6 h |  |  |
| sqlite-reports | single · fast · no compaction | tests |  | [0/32](2026-12-17-0317-m1pro-16g-sqlite-reports-single-pi-bonsai-fast/report.md) · 22 min · context full | 0–32/32 · 21–51 min · 2 runs | [32/32](2026-12-17-0533-m1pro-16g-sqlite-reports-single-pi-qwen-35b-fast/report.md) · 12 min | [32/32](2026-12-22-0357-m1pro-16g-sqlite-reports-single-pi-glimmer-fast/report.md) · 33 min · context full |  |  |
| sqlite-reports | single · long · no compaction | tests |  | [32/32](2026-12-21-0654-m1pro-16g-sqlite-reports-single-pi-bonsai-long/report.md) · 2.1 h |  |  |  |  |  |

## Speed

The benchmarks: tokens per second while writing (median), by the length of the prompt before it, and while reading the shortest prompt.

| model · profile | window | KV | benchmarks | after 4K | after 8K | after 14K | after 15K | after 16K | after 24K | after 30K | after 32K | after 43K | after 46K | after 58K | after 62K | after 64K | after 90K | after 94K | after 120K | after 128K | after 190K | reading | wired GB, peak |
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

Newest first; each links to its report.

| run | problem | how | model | suite | score | ended | time | sessions | tokens/s | wired GB |
| --- | --- | --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: |
| [2026-12-23-0740](2026-12-23-0740-m1pro-16g-parson-json-patch-multi-pi-glimmer-fast/report.md) | parson-json-patch | multi · fast | glimmer UD-IQ2_XXS | 16g-hard | – | interrupted | 39 min | 2 | 6.8 | 13.1 |
| [2026-12-23-0505](2026-12-23-0505-m1pro-16g-sales-report-multi-pi-glimmer-fast/report.md) | sales-report | multi · fast | glimmer UD-IQ2_XXS | 16g-variety | 25/25 tests | finished | 2.6 h | 9 | 7.0 | 13.0 |
| [2026-12-22-2339](2026-12-22-2339-m1pro-16g-semver-tests-multi-pi-glimmer-fast/report.md) | semver-tests | multi · fast | glimmer UD-IQ2_XXS | 16g-variety | 50/50 tests | finished | 5.4 h | 13 | 6.9 | 12.7 |
| [2026-12-22-2107](2026-12-22-2107-m1pro-16g-signup-a11y-multi-pi-glimmer-fast/report.md) | signup-a11y | multi · fast | glimmer UD-IQ2_XXS | 16g-variety | 35/35 tests | finished | 2.5 h | 12 | 7.0 | 12.5 |
| [2026-12-22-0917](2026-12-22-0917-m1pro-16g-signup-a11y-multi-pi-glimmer-fast/report.md) | signup-a11y | multi · fast | glimmer UD-IQ2_XXS | 16g-variety | – | interrupted | 50 min | 3 | 6.9 | 12.8 |
| [2026-12-22-0643](2026-12-22-0643-m1pro-16g-sqlite-reports-multi-pi-glimmer-fast/report.md) | sqlite-reports | multi · fast | glimmer UD-IQ2_XXS | 16g-variety | 32/32 tests | finished | 2.6 h | 15 | 6.8 | 12.8 |
| [2026-12-22-0609](2026-12-22-0609-m1pro-16g-sales-report-single-pi-glimmer-fast/report.md) | sales-report | single · fast · no compaction | glimmer UD-IQ2_XXS | 16g-single-session | 14/25 tests | finished | 34 min | 1 | 6.9 | 12.5 |
| [2026-12-22-0509](2026-12-22-0509-m1pro-16g-semver-tests-single-pi-glimmer-fast/report.md) | semver-tests | single · fast · no compaction | glimmer UD-IQ2_XXS | 16g-single-session | 0/50 tests | context full | 60 min | 1 | 6.6 | 12.4 |
| [2026-12-22-0430](2026-12-22-0430-m1pro-16g-signup-a11y-single-pi-glimmer-fast/report.md) | signup-a11y | single · fast · no compaction | glimmer UD-IQ2_XXS | 16g-single-session | 35/35 tests | finished | 39 min | 1 | 7.0 | 12.4 |
| [2026-12-22-0357](2026-12-22-0357-m1pro-16g-sqlite-reports-single-pi-glimmer-fast/report.md) | sqlite-reports | single · fast · no compaction | glimmer UD-IQ2_XXS | 16g-single-session | 32/32 tests | context full | 33 min | 1 | 6.3 | 12.5 |
| [2026-12-22-0335](2026-12-22-0335-m1pro-16g-parson-array-find-single-pi-glimmer-fast/report.md) | parson-array-find | single · fast · no compaction | glimmer UD-IQ2_XXS | 16g-single-session | 15/15 tests | finished | 22 min | 1 | 7.2 | 12.3 |
| [2026-12-22-0140](2026-12-22-0140-m1pro-16g-ledger-import-multi-pi-glimmer-fast/report.md) | ledger-import | multi · fast | glimmer UD-IQ2_XXS | 16g-vague-prompt | 16/20 tests | finished | 1.9 h | 8 | 7.0 | 12.4 |
| [2026-12-22-0009](2026-12-22-0009-m1pro-16g-parson-json-pointer-multi-pi-glimmer-fast/report.md) | parson-json-pointer | multi · fast | glimmer UD-IQ2_XXS | 16g-defaults | 44/44 tests | finished | 1.5 h | 6 | 7.0 | 12.7 |
| [2026-12-21-2313](2026-12-21-2313-m1pro-16g-parson-array-find-multi-pi-glimmer-fast/report.md) | parson-array-find | multi · fast | glimmer UD-IQ2_XXS | 16g-defaults | 15/15 tests | finished | 57 min | 4 | 6.9 | 12.6 |
| [2026-12-21-2257](2026-12-21-2257-m1pro-16g-parson-array-find-single-pi-glimmer-lite/report.md) | parson-array-find | single · lite · no compaction | glimmer UD-IQ2_XXS | 16g-defaults | 15/15 tests | finished | 15 min | 1 | 6.6 | 11.5 |
| [2026-12-21-0903](2026-12-21-0903-m1pro-16g-ledger-import-single-pi-qwen-35b-long/report.md) | ledger-import | single · long · no compaction | qwen-35b UD-IQ2_XXS | 16g-repeats | 18/20 tests | finished | 24 min | 1 | 18.4 | 10.8 |
| [2026-12-21-0654](2026-12-21-0654-m1pro-16g-sqlite-reports-single-pi-bonsai-long/report.md) | sqlite-reports | single · long · no compaction | bonsai PTQ1_0 | 16g-repeats | 32/32 tests | finished | 2.1 h | 1 | 4.9 | 10.9 |
| [2026-12-21-0548](2026-12-21-0548-m1pro-16g-parson-json-patch-single-pi-qwen-35b-long/report.md) | parson-json-patch | single · long · no compaction | qwen-35b UD-IQ2_XXS | 16g-repeats | 123/124 tests | context full | 1.1 h | 1 | 18.0 | 10.4 |
| [2026-12-21-0505](2026-12-21-0505-m1pro-16g-orderdesk-refactor-single-pi-qwen-35b-long/report.md) | orderdesk-refactor | single · long · no compaction | qwen-35b UD-IQ2_XXS | 16g-repeats | 71/71 tests | finished | 43 min | 1 | 19.2 | 10.4 |
| [2026-12-21-0410](2026-12-21-0410-m1pro-16g-parson-json-pointer-single-pi-qwen-35b-long/report.md) | parson-json-pointer | single · long · no compaction | qwen-35b UD-IQ2_XXS | 16g-repeats | 44/44 tests | finished | 54 min | 1 | 18.1 | 10.4 |
| [2026-12-21-0327](2026-12-21-0327-m1pro-16g-parson-json-pointer-multi-pi-qwen-35b-fast/report.md) | parson-json-pointer | multi · fast | qwen-35b UD-IQ2_XXS | 16g-repeats | 43/44 tests | finished | 44 min | 5 | 19.2 | 11.6 |
| [2026-12-21-0153](2026-12-21-0153-m1pro-16g-parson-json-pointer-multi-pi-bonsai-fast/report.md) | parson-json-pointer | multi · fast | bonsai PTQ1_0 | 16g-repeats | 44/44 tests | finished | 1.6 h | 6 | 13.0 | 10.5 |
| [2026-12-21-0132](2026-12-21-0132-m1pro-16g-sales-report-single-pi-qwen-35b-fast/report.md) | sales-report | single · fast · no compaction | qwen-35b UD-IQ2_XXS | 16g-repeats | 25/25 tests | context full | 20 min | 1 | 19.1 | 11.7 |
| [2026-12-21-0034](2026-12-21-0034-m1pro-16g-ledger-import-multi-pi-bonsai-fast/report.md) | ledger-import | multi · fast | bonsai PTQ1_0 | 16g-repeats | 14/20 tests | finished | 58 min | 6 | 13.4 | 11.1 |
| [2026-12-21-0000](2026-12-21-0000-m1pro-16g-ledger-import-multi-pi-qwen-35b-fast/report.md) | ledger-import | multi · fast | qwen-35b UD-IQ2_XXS | 16g-repeats | 15/20 tests | finished | 34 min | 7 | 19.6 | 12.2 |
| [2026-12-20-1912](2026-12-20-1912-m1pro-16g-parson-json-patch-single-kilo-qwen-qwen3.8-27b/report.md) | parson-json-patch | single · kilo | kilo/qwen/qwen3.8-27b | cloud-qwen3.8-27b-kilo | 124/124 tests | finished | 21 min | 1 | 98.9 | 3.2 |
| [2026-12-20-1905](2026-12-20-1905-m1pro-16g-parson-json-pointer-single-kilo-qwen-qwen3.8-27b/report.md) | parson-json-pointer | single · kilo | kilo/qwen/qwen3.8-27b | cloud-qwen3.8-27b-kilo | 44/44 tests | finished | 6 min | 1 | 91.1 | 2.6 |
| [2026-12-20-1902](2026-12-20-1902-m1pro-16g-parson-array-find-single-kilo-qwen-qwen3.8-27b/report.md) | parson-array-find | single · kilo | kilo/qwen/qwen3.8-27b | cloud-qwen3.8-27b-kilo | 15/15 tests | finished | 3 min | 1 | 81.5 | 2.3 |
| [2026-12-20-1718](2026-12-20-1718-m1pro-16g-ledger-import-multi-pi-qwen-35b-fast/report.md) | ledger-import | multi · fast | qwen-35b UD-IQ2_XXS | 16g-repeats | – | interrupted | 7 min | 1 | 16.8 | 12.2 |
| [2026-12-20-1457](2026-12-20-1457-m1pro-16g-sales-report-multi-pi-bonsai-fast/report.md) | sales-report | multi · fast | bonsai PTQ1_0 | 16g-repeats | 25/25 tests | finished | 2.3 h | 8 | 12.9 | 11.2 |
| [2026-12-20-0945](2026-12-20-0945-m1pro-16g-sales-report-multi-pi-bonsai-fast/report.md) | sales-report | multi · fast | bonsai PTQ1_0 | 16g-repeats | – | interrupted | 37 min | 2 | 12.3 | 11.1 |
| [2026-12-20-0805](2026-12-20-0805-m1pro-16g-sqlite-reports-multi-pi-qwen-35b-fast/report.md) | sqlite-reports | multi · fast | qwen-35b UD-IQ2_XXS | 16g-repeats | 32/32 tests | finished | 1.7 h | 15 | 15.7 | 12.5 |
| [2026-12-20-0225](2026-12-20-0225-m1pro-16g-parson-json-patch-multi-pi-qwen-35b-fast/report.md) | parson-json-patch | multi · fast | qwen-35b UD-IQ2_XXS | 16g-repeats | 123/124 tests | finished | 5.7 h | 18 | 16.1 | 11.9 |
| [2026-12-19-2359](2026-12-19-2359-m1pro-16g-orderdesk-refactor-multi-pi-qwen-35b-fast/report.md) | orderdesk-refactor | multi · fast | qwen-35b UD-IQ2_XXS | 16g-repeats | 71/71 tests | finished | 2.4 h | 19 | 17.1 | 12.3 |
| [2026-12-19-2353](2026-12-19-2353-m1pro-16g-orderdesk-refactor-multi-pi-qwen-35b-fast/report.md) | orderdesk-refactor | multi · fast | qwen-35b UD-IQ2_XXS | 16g-repeats | – | interrupted | 0 min | 1 | – | 11.7 |
| [2026-12-19-2211](2026-12-19-2211-m1pro-16g-parson-json-pointer-multi-pi-glimmer-fast/report.md) | parson-json-pointer | multi · fast | glimmer UD-IQ2_XXS | 16g-glimmer | 44/44 tests | finished | 1.6 h | 6 | 6.9 | 13.8 |
| [2026-12-19-1716](2026-12-19-1716-m1pro-16g-parson-json-pointer-multi-pi-glimmer-fast/report.md) | parson-json-pointer | multi · fast | glimmer UD-IQ2_XXS |  | – | interrupted | 34 min | 3 | 6.8 | 12.4 |
| [2026-12-19-1634](2026-12-19-1634-m1pro-16g-sales-report-multi-pi-bonsai-fast/report.md) | sales-report | multi · fast | bonsai PTQ1_0 | 16g-repeats | – | interrupted | 0 min | – | – | – |
| [2026-12-19-1516](2026-12-19-1516-m1pro-16g-sqlite-reports-multi-pi-qwen-35b-fast/report.md) | sqlite-reports | multi · fast | qwen-35b UD-IQ2_XXS | 16g-repeats | 32/32 tests | finished | 1.3 h | 16 | 18.4 | 12.5 |
| [2026-12-19-1244](2026-12-19-1244-m1pro-16g-parson-json-patch-multi-pi-qwen-35b-fast/report.md) | parson-json-patch | multi · fast | qwen-35b UD-IQ2_XXS | 16g-repeats | 123/124 tests | finished | 2.5 h | 9 | 18.1 | 12.2 |
| [2026-12-19-1100](2026-12-19-1100-m1pro-16g-orderdesk-refactor-multi-pi-qwen-35b-fast/report.md) | orderdesk-refactor | multi · fast | qwen-35b UD-IQ2_XXS | 16g-repeats | 71/71 tests | finished | 1.7 h | 15 | 18.5 | 12.3 |
| [2026-12-19-0733](2026-12-19-0733-m1pro-16g-orderdesk-refactor-multi-pi-qwen-35b-fast/report.md) | orderdesk-refactor | multi · fast | qwen-35b UD-IQ2_XXS | 16g-hard | 53/71 tests | finished | 2.7 h | 18 | 16.9 | 12.3 |
| [2026-12-19-0325](2026-12-19-0325-m1pro-16g-parson-json-patch-multi-pi-qwen-35b-fast/report.md) | parson-json-patch | multi · fast | qwen-35b UD-IQ2_XXS | 16g-hard | 124/124 tests | finished | 4.1 h | 10 | 16.9 | 11.9 |
| [2026-12-19-0039](2026-12-19-0039-m1pro-16g-orderdesk-refactor-multi-pi-bonsai-fast/report.md) | orderdesk-refactor | multi · fast | bonsai PTQ1_0 | 16g-hard | 71/71 tests | finished | 2.8 h | 9 | 12.5 | 10.8 |
| [2026-12-18-1810](2026-12-18-1810-m1pro-16g-parson-json-patch-multi-pi-bonsai-fast/report.md) | parson-json-patch | multi · fast | bonsai PTQ1_0 | 16g-hard | 124/124 tests | finished | 6.5 h | 10 | 12.1 | 11.2 |
| [2026-12-18-0958](2026-12-18-0958-m1pro-16g-parson-json-patch-multi-pi-bonsai-fast/report.md) | parson-json-patch | multi · fast | bonsai PTQ1_0 | 16g-hard | – | interrupted | 0 min | – | – | – |
| [2026-12-18-0844](2026-12-18-0844-m1pro-16g-orderdesk-refactor-multi-pi-bonsai-fast/report.md) | orderdesk-refactor | multi · fast | bonsai PTQ1_0 | 16g-hard | – | interrupted | 1 min | 1 | – | 10.8 |
| [2026-12-18-0234](2026-12-18-0234-m1pro-16g-parson-json-patch-multi-pi-bonsai-fast/report.md) | parson-json-patch | multi · fast | bonsai PTQ1_0 | 16g-hard | – | interrupted | 6.2 h | 9 | 12.0 | 11.6 |
| [2026-12-18-0127](2026-12-18-0127-m1pro-16g-sales-report-multi-pi-qwen-35b-fast/report.md) | sales-report | multi · fast | qwen-35b UD-IQ2_XXS | 16g-variety | 25/25 tests | finished | 1.1 h | 9 | 16.3 | 12.1 |
| [2026-12-17-2319](2026-12-17-2319-m1pro-16g-semver-tests-multi-pi-qwen-35b-fast/report.md) | semver-tests | multi · fast | qwen-35b UD-IQ2_XXS | 16g-variety | 48/50 tests | finished | 2.1 h | 17 | 16.9 | 12.3 |
| [2026-12-17-2144](2026-12-17-2144-m1pro-16g-signup-a11y-multi-pi-qwen-35b-fast/report.md) | signup-a11y | multi · fast | qwen-35b UD-IQ2_XXS | 16g-variety | 35/35 tests | finished | 1.6 h | 12 | 17.4 | 12.5 |
| [2026-12-17-2036](2026-12-17-2036-m1pro-16g-sqlite-reports-multi-pi-qwen-35b-fast/report.md) | sqlite-reports | multi · fast | qwen-35b UD-IQ2_XXS | 16g-variety | 32/32 tests | finished | 1.1 h | 15 | 16.8 | 12.6 |
| [2026-12-17-1945](2026-12-17-1945-m1pro-16g-sqlite-reports-multi-pi-qwen-35b-fast/report.md) | sqlite-reports | multi · fast | qwen-35b UD-IQ2_XXS | 16g-variety | – | interrupted | 24 min | 4 | 18.2 | 12.3 |
| [2026-12-17-1859](2026-12-17-1859-m1pro-16g-sqlite-reports-multi-pi-qwen-35b-fast/report.md) | sqlite-reports | multi · fast | qwen-35b UD-IQ2_XXS | 16g-variety | – | interrupted | 10 min | 1 | 12.4 | 12.8 |
| [2026-12-17-1855](2026-12-17-1855-m1pro-16g-sqlite-reports-multi-pi-qwen-35b-fast/report.md) | sqlite-reports | multi · fast | qwen-35b UD-IQ2_XXS | 16g-variety | – | interrupted | 2 min | 1 | 14.2 | 12.2 |
| [2026-12-17-1703](2026-12-17-1703-m1pro-16g-sqlite-reports-multi-pi-qwen-35b-fast/report.md) | sqlite-reports | multi · fast | qwen-35b UD-IQ2_XXS | 16g-variety | – | interrupted | 17 min | 4 | 16.4 | 12.4 |
| [2026-12-17-1504](2026-12-17-1504-m1pro-16g-sales-report-multi-pi-bonsai-fast/report.md) | sales-report | multi · fast | bonsai PTQ1_0 | 16g-variety | 25/25 tests | finished | 2.0 h | 7 | 12.8 | 11.0 |
| [2026-12-17-1238](2026-12-17-1238-m1pro-16g-semver-tests-multi-pi-bonsai-fast/report.md) | semver-tests | multi · fast | bonsai PTQ1_0 | 16g-variety | 47/50 tests | finished | 2.4 h | 10 | 13.0 | 11.7 |
| [2026-12-17-1223](2026-12-17-1223-m1pro-16g-semver-tests-multi-pi-bonsai-fast/report.md) | semver-tests | multi · fast | bonsai PTQ1_0 | 16g-variety | – | interrupted | 0 min | 1 | – | 11.1 |
| [2026-12-17-1219](2026-12-17-1219-m1pro-16g-semver-tests-multi-pi-bonsai-fast/report.md) | semver-tests | multi · fast | bonsai PTQ1_0 | 16g-variety | – | interrupted | 0 min | 1 | – | 10.7 |
| [2026-12-17-0941](2026-12-17-0941-m1pro-16g-signup-a11y-multi-pi-bonsai-fast/report.md) | signup-a11y | multi · fast | bonsai PTQ1_0 | 16g-variety | 35/35 tests | finished | 2.6 h | 9 | 12.8 | 11.6 |
| [2026-12-17-0703](2026-12-17-0703-m1pro-16g-sqlite-reports-multi-pi-bonsai-fast/report.md) | sqlite-reports | multi · fast | bonsai PTQ1_0 | 16g-variety | 30/32 tests | finished | 2.6 h | 15 | 12.8 | 11.0 |
| [2026-12-17-0642](2026-12-17-0642-m1pro-16g-sales-report-single-pi-qwen-35b-fast/report.md) | sales-report | single · fast · no compaction | qwen-35b UD-IQ2_XXS | 16g-single-session | 14/25 tests | finished | 21 min | 1 | 17.1 | 12.1 |
| [2026-12-17-0606](2026-12-17-0606-m1pro-16g-semver-tests-single-pi-qwen-35b-fast/report.md) | semver-tests | single · fast · no compaction | qwen-35b UD-IQ2_XXS | 16g-single-session | 50/50 tests | context full | 36 min | 1 | 16.0 | 12.0 |
| [2026-12-17-0545](2026-12-17-0545-m1pro-16g-signup-a11y-single-pi-qwen-35b-fast/report.md) | signup-a11y | single · fast · no compaction | qwen-35b UD-IQ2_XXS | 16g-single-session | 35/35 tests | finished | 21 min | 1 | 16.4 | 12.1 |
| [2026-12-17-0533](2026-12-17-0533-m1pro-16g-sqlite-reports-single-pi-qwen-35b-fast/report.md) | sqlite-reports | single · fast · no compaction | qwen-35b UD-IQ2_XXS | 16g-single-session | 32/32 tests | finished | 12 min | 1 | 17.1 | 12.0 |
| [2026-12-17-0526](2026-12-17-0526-m1pro-16g-parson-array-find-single-pi-qwen-35b-fast/report.md) | parson-array-find | single · fast · no compaction | qwen-35b UD-IQ2_XXS | 16g-single-session | 15/15 tests | finished | 7 min | 1 | 16.2 | 12.0 |
| [2026-12-17-0500](2026-12-17-0500-m1pro-16g-sales-report-single-pi-bonsai-fast/report.md) | sales-report | single · fast · no compaction | bonsai PTQ1_0 | 16g-single-session | 25/25 tests | finished | 26 min | 1 | 13.0 | 10.9 |
| [2026-12-17-0407](2026-12-17-0407-m1pro-16g-semver-tests-single-pi-bonsai-fast/report.md) | semver-tests | single · fast · no compaction | bonsai PTQ1_0 | 16g-single-session | 24/50 tests | context full | 53 min | 1 | 12.2 | 10.9 |
| [2026-12-17-0338](2026-12-17-0338-m1pro-16g-signup-a11y-single-pi-bonsai-fast/report.md) | signup-a11y | single · fast · no compaction | bonsai PTQ1_0 | 16g-single-session | 35/35 tests | finished | 29 min | 1 | 12.7 | 10.9 |
| [2026-12-17-0317](2026-12-17-0317-m1pro-16g-sqlite-reports-single-pi-bonsai-fast/report.md) | sqlite-reports | single · fast · no compaction | bonsai PTQ1_0 | 16g-single-session | 0/32 tests | context full | 22 min | 1 | 12.3 | 10.9 |
| [2026-12-17-0256](2026-12-17-0256-m1pro-16g-parson-array-find-single-pi-bonsai-fast/report.md) | parson-array-find | single · fast · no compaction | bonsai PTQ1_0 | 16g-single-session | 15/15 tests | finished | 21 min | 1 | 12.2 | 10.9 |
| [2026-12-17-0200](2026-12-17-0200-m1pro-16g-ledger-import-multi-pi-qwen-35b-fast/report.md) | ledger-import | multi · fast | qwen-35b UD-IQ2_XXS | 16g-vague-prompt | 17/20 tests | finished | 55 min | 8 | 17.2 | 12.1 |
| [2026-12-17-0046](2026-12-17-0046-m1pro-16g-ledger-import-multi-pi-bonsai-fast/report.md) | ledger-import | multi · fast | bonsai PTQ1_0 | 16g-vague-prompt | 13/20 tests | finished | 1.2 h | 6 | 13.2 | 11.0 |
| [2026-12-16-2353](2026-12-16-2353-m1pro-16g-parson-json-pointer-multi-pi-qwen-35b-fast/report.md) | parson-json-pointer | multi · fast | qwen-35b UD-IQ2_XXS | 16g-defaults | 43/44 tests | finished | 53 min | 6 | 16.5 | 12.2 |
| [2026-12-16-2336](2026-12-16-2336-m1pro-16g-parson-array-find-multi-pi-qwen-35b-fast/report.md) | parson-array-find | multi · fast | qwen-35b UD-IQ2_XXS | 16g-defaults | 15/15 tests | finished | 17 min | 3 | 17.2 | 12.1 |
| [2026-12-16-2325](2026-12-16-2325-m1pro-16g-parson-array-find-single-pi-qwen-35b-lite/report.md) | parson-array-find | single · lite · no compaction | qwen-35b UD-IQ2_XXS | 16g-defaults | 15/15 tests | finished | 12 min | 1 | 15.8 | 10.5 |
| [2026-12-16-2156](2026-12-16-2156-m1pro-16g-parson-json-pointer-multi-pi-bonsai-fast/report.md) | parson-json-pointer | multi · fast | bonsai PTQ1_0 | 16g-defaults | 43/44 tests | finished | 1.4 h | 6 | 13.0 | 11.6 |
| [2026-12-16-2126](2026-12-16-2126-m1pro-16g-parson-array-find-multi-pi-bonsai-fast/report.md) | parson-array-find | multi · fast | bonsai PTQ1_0 | 16g-defaults | 15/15 tests | finished | 30 min | 3 | 13.4 | 11.2 |
| [2026-12-16-2110](2026-12-16-2110-m1pro-16g-parson-array-find-single-pi-bonsai-lite/report.md) | parson-array-find | single · lite · no compaction | bonsai PTQ1_0 | 16g-defaults | 15/15 tests | finished | 16 min | 1 | 10.1 | 9.0 |
| 2026-12-16-1947 | parson-json-pointer | multi · fast | aitherzeal | 16g-showdown-candidates | – | failed | – | – | – | – |
| [2026-12-16-1923](2026-12-16-1923-m1pro-16g-parson-array-find-multi-pi-mtp-qwen-35b/report.md) | parson-array-find | multi · mtp-qwen-35b | qwen-35b UD-IQ2_XXS | 16g-showdown-candidates | 15/15 tests | finished | 24 min | 5 | 15.7 | 12.8 |
| [2026-12-16-1605](2026-12-16-1605-m1pro-16g-parson-json-patch-multi-pi-fast64-ptq1/report.md) | parson-json-patch | multi · fast64-ptq1 | bonsai PTQ1_0 | 16g-profile-design | – | interrupted | 24 min | 2 | 13.6 | 12.6 |
| [2026-12-16-1452](2026-12-16-1452-m1pro-16g-parson-json-pointer-multi-pi-qwen-35b-lite/report.md) | parson-json-pointer | multi · lite | qwen-35b UD-IQ2_XXS | 16g-profile-design | 0/44 tests | finished | 1.2 h | 6 | 16.2 | 11.1 |
| [2026-12-16-1309](2026-12-16-1309-m1pro-16g-parson-json-pointer-multi-pi-lite48-ptq1/report.md) | parson-json-pointer | multi · lite48-ptq1 | bonsai PTQ1_0 | 16g-profile-design | 44/44 tests | finished | 1.7 h | 5 | 12.8 | 11.5 |
| [2026-12-16-0854](2026-12-16-0854-m1pro-16g-parson-json-pointer-multi-pi-fast64-ptq1/report.md) | parson-json-pointer | multi · fast64-ptq1 | bonsai PTQ1_0 | 16g-profile-design | 44/44 tests | finished | 4.2 h | 6 | 12.1 | 12.4 |
| [2026-12-16-0647](2026-12-16-0647-m1pro-16g-parson-json-patch-multi-pi-fast-qwen-35b/report.md) | parson-json-patch | multi · fast-qwen-35b | qwen-35b UD-IQ2_XXS | 16g-profile-design | – | interrupted | 51 min | 5 | 18.0 | 12.8 |
| [2026-12-16-0629](2026-12-16-0629-m1pro-16g-parson-json-patch-multi-pi-fast-qwen-35b/report.md) | parson-json-patch | multi · fast-qwen-35b | qwen-35b UD-IQ2_XXS | 16g-profile-design | – | interrupted | 16 min | 2 | 18.4 | 12.6 |
| [2026-12-16-0435](2026-12-16-0435-m1pro-16g-parson-json-pointer-multi-pi-fast-pq2/report.md) | parson-json-pointer | multi · fast-pq2 | bonsai PQ2_0 | 16g-profile-design | 44/44 tests | finished | 1.9 h | 5 | 13.3 | 12.0 |
| [2026-12-15-1909](2026-12-15-1909-m1pro-16g-parson-json-pointer-multi-pi-fast-ptq1/report.md) | parson-json-pointer | multi · fast-ptq1 | bonsai PTQ1_0 | 16g-prismml | – | interrupted | 1.5 h | 5 | 13.0 | 11.4 |
| [2026-12-15-1848](2026-12-15-1848-m1pro-16g-parson-json-pointer-multi-pi-fast-ptq1/report.md) | parson-json-pointer | multi · fast-ptq1 | bonsai PTQ1_0 | 16g-prismml | – | interrupted | 0 min | 1 | – | 10.9 |
| [2026-12-15-1010](2026-12-15-1010-m1pro-16g-parson-json-pointer-multi-pi-fast-ptq1/report.md) | parson-json-pointer | multi · fast-ptq1 | bonsai PTQ1_0 | 16g-prismml | – | interrupted | 4 min | 1 | 14.1 | 11.0 |
| [2026-12-15-0949](2026-12-15-0949-m1pro-16g-parson-json-pointer-multi-pi-fast-ptq1/report.md) | parson-json-pointer | multi · fast-ptq1 | bonsai PTQ1_0 | 16g-prismml | – | interrupted | 6 min | 1 | 13.8 | 11.7 |
| [2026-12-15-0059](2026-12-15-0059-m1pro-16g-parson-json-patch-multi-pi-qwen-35b/report.md) | parson-json-patch | multi · qwen-35b | qwen-35b UD-IQ2_XXS | 16g-qwen-35b | 124/124 tests | finished | 1.8 h | 10 | 16.6 | 12.0 |
| [2026-12-15-0001](2026-12-15-0001-m1pro-16g-parson-json-pointer-multi-pi-qwen-35b/report.md) | parson-json-pointer | multi · qwen-35b | qwen-35b UD-IQ2_XXS | 16g-qwen-35b | 43/44 tests | finished | 58 min | 7 | 17.4 | 12.2 |
| [2026-12-14-2348](2026-12-14-2348-m1pro-16g-parson-array-find-multi-pi-qwen-35b/report.md) | parson-array-find | multi · qwen-35b | qwen-35b UD-IQ2_XXS | 16g-qwen-35b | 15/15 tests | finished | 13 min | 4 | 18.7 | 12.2 |
| [2026-12-14-2335](2026-12-14-2335-m1pro-16g-parson-array-find-single-pi-qwen-35b-lite/report.md) | parson-array-find | single · lite · no compaction | qwen-35b UD-IQ2_XXS | 16g-qwen-35b | 15/15 tests | finished | 13 min | 1 | 17.8 | 10.6 |
| [2026-12-14-2244](2026-12-14-2244-m1pro-16g-parson-json-pointer-multi-pi-qwen-35b/report.md) | parson-json-pointer | multi · qwen-35b | qwen-35b UD-IQ2_XXS | 16g-new-models | – | interrupted | 25 min | 3 | 19.4 | 13.0 |
| [2026-12-14-0745](2026-12-14-0745-m1pro-16g-parson-array-find-multi-long/report.md) | parson-array-find | multi · long · kilo | bonsai Q2_0 |  | 15/15 tests | finished | 1.0 h | 4 | 6.8 | 12.7 |
| [2026-12-14-0655](2026-12-14-0655-m1pro-16g-sqlite-reports-single-pi-fast/report.md) | sqlite-reports | single · fast · no compaction | bonsai Q2_0 |  | 32/32 tests | context full | 51 min | 1 | 8.1 | 12.7 |
| [2026-12-14-0529](2026-12-14-0529-m1pro-16g-ledger-import-multi-pi-fast/report.md) | ledger-import | multi · fast | bonsai Q2_0 |  | 13/20 tests | finished | 1.4 h | 7 | 8.5 | 12.8 |
| [2026-12-13-2327](2026-12-13-2327-m1pro-16g-parson-json-patch-multi-pi-fast/report.md) | parson-json-patch | multi · fast | bonsai Q2_0 |  | – | failed | 6.0 h | 7 | 8.0 | 12.8 |
| [2026-12-13-1959](2026-12-13-1959-m1pro-16g-signup-a11y-multi-pi-fast/report.md) | signup-a11y | multi · fast | bonsai Q2_0 |  | 35/35 tests | finished | 3.5 h | 10 | 8.2 | 12.9 |
| [2026-12-13-1809](2026-12-13-1809-m1pro-16g-parson-json-pointer-multi-pi-fast/report.md) | parson-json-pointer | multi · fast | bonsai Q2_0 |  | 44/44 tests | finished | 1.8 h | 6 | 8.4 | 13.2 |
| 2026-12-12-1156 | semver-tests | multi · fast | bonsai Q2_0 | 16g-all | – | interrupted | 0 min | 1 | – | 12.7 |
| [2026-12-12-0823](2026-12-12-0823-m1pro-16g-signup-a11y-multi-pi-fast/report.md) | signup-a11y | multi · fast | bonsai Q2_0 | 16g-all | 33/35 tests | finished | 3.5 h | 14 | 8.3 | 13.2 |
| [2026-12-12-0617](2026-12-12-0617-m1pro-16g-sqlite-reports-multi-pi-fast/report.md) | sqlite-reports | multi · fast | bonsai Q2_0 | 16g-all | 30/32 tests | finished | 2.1 h | 15 | 8.4 | 12.7 |
| [2026-12-12-0230](2026-12-12-0230-m1pro-16g-orderdesk-refactor-multi-pi-fast/report.md) | orderdesk-refactor | multi · fast | bonsai Q2_0 | 16g-all | 69/71 tests | finished | 3.8 h | 11 | 8.2 | 12.8 |
| [2026-12-11-1919](2026-12-11-1919-m1pro-16g-parson-json-patch-multi-pi-fast/report.md) | parson-json-patch | multi · fast | bonsai Q2_0 | 16g-all | 123/124 tests | finished | 7.2 h | 10 | 8.1 | 12.9 |
| [2026-12-11-0309](2026-12-11-0309-m1pro-16g-parson-json-patch-multi-pi-fast/report.md) | parson-json-patch | multi · fast | bonsai Q2_0 | 16g-all | – | interrupted | 9.5 h | 13 | 8.0 | 12.9 |
| [2026-12-10-2333](2026-12-10-2333-m1pro-16g-parson-json-pointer-multi-pi-fast/report.md) | parson-json-pointer | multi · fast | bonsai Q2_0 | 16g-all | 44/44 tests | finished | 3.6 h | 9 | 8.3 | 12.9 |
| [2026-12-10-2241](2026-12-10-2241-m1pro-16g-parson-array-find-multi-pi-fast/report.md) | parson-array-find | multi · fast | bonsai Q2_0 | 16g-all | 15/15 tests | finished | 52 min | 4 | 8.5 | 12.7 |
| [2026-12-10-0959](2026-12-10-0959-m1pro-16g-semver-tests-single-pi-fast/report.md) | semver-tests | single · fast · no compaction | bonsai Q2_0 | 16g-breadth | – | interrupted | 39 min | 1 | 8.3 | 12.8 |
| [2026-12-10-0847](2026-12-10-0847-m1pro-16g-signup-a11y-single-pi-fast/report.md) | signup-a11y | single · fast · no compaction | bonsai Q2_0 | 16g-breadth | 35/35 tests | finished | 1.2 h | 1 | 7.8 | 12.6 |
| [2026-12-10-0826](2026-12-10-0826-m1pro-16g-sqlite-reports-single-pi-fast/report.md) | sqlite-reports | single · fast · no compaction | bonsai Q2_0 | 16g-breadth | 0/32 tests | context full | 21 min | 1 | 8.0 | 12.6 |
| [2026-12-10-0646](2026-12-10-0646-m1pro-16g-sales-report-multi-pi-fast/report.md) | sales-report | multi · fast | bonsai Q2_0 | 16g-breadth | 25/25 tests | finished | 1.7 h | 7 | 8.4 | 12.3 |
| [2026-12-10-0341](2026-12-10-0341-m1pro-16g-semver-tests-multi-pi-fast/report.md) | semver-tests | multi · fast | bonsai Q2_0 | 16g-breadth | 48/50 tests | finished | 3.1 h | 9 | 8.4 | 12.3 |
| [2026-12-10-0023](2026-12-10-0023-m1pro-16g-signup-a11y-multi-pi-fast/report.md) | signup-a11y | multi · fast | bonsai Q2_0 | 16g-breadth | 35/35 tests | finished | 3.3 h | 12 | 8.3 | 12.3 |
| [2026-12-09-2136](2026-12-09-2136-m1pro-16g-sqlite-reports-multi-pi-fast/report.md) | sqlite-reports | multi · fast | bonsai Q2_0 | 16g-breadth | 32/32 tests | finished | 2.8 h | 15 | 8.4 | 12.7 |
| [2026-12-09-1647](2026-12-09-1647-m1pro-16g-parson-array-find-multi-fast/report.md) | parson-array-find | multi · fast · kilo | bonsai Q2_0 |  | – | interrupted | 20 min | 1 | 8.1 | 12.6 |
| 2026-12-09-1402 | parson-json-patch | multi · fast64 | bonsai Q2_0 | hard-16g | – | failed | – | – | – | – |
| [2026-12-09-0247](2026-12-09-0247-m1pro-16g-parson-json-patch-multi-pi-long/report.md) | parson-json-patch | multi · long | bonsai Q2_0 | hard-16g | 123/124 tests | finished | 11.2 h | 9 | 5.9 | 12.8 |
| [2026-12-08-2122](2026-12-08-2122-m1pro-16g-parson-json-patch-multi-pi-fast/report.md) | parson-json-patch | multi · fast | bonsai Q2_0 | hard-16g | 124/124 tests | stopped | 5.4 h | 9 | 8.1 | 15.1 |
| [2026-12-08-1847](2026-12-08-1847-m1pro-16g-parson-json-pointer-multi-pi-fast/report.md) | parson-json-pointer | multi · fast | bonsai Q2_0 | local-16g | 44/44 tests | finished | 2.2 h | 7 | 8.4 | 13.0 |
| [2026-12-08-1513](2026-12-08-1513-m1pro-16g-parson-array-find-multi-pi-lite/report.md) | parson-array-find | multi · lite | bonsai Q2_0 |  | 15/15 tests | finished | 46 min | 3 | 7.2 | 11.4 |
| [2026-12-08-1501](2026-12-08-1501-m1pro-16g-parson-json-pointer-multi-pi-fast/report.md) | parson-json-pointer | multi · fast | bonsai Q2_0 | local-16g | – | interrupted | 12 min | 1 | 8.7 | 12.3 |
| [2026-12-08-1421](2026-12-08-1421-m1pro-16g-parson-array-find-multi-pi-fast/report.md) | parson-array-find | multi · fast | bonsai Q2_0 | local-16g | 15/15 tests | finished | 39 min | 4 | 8.6 | 12.5 |
| [2026-12-08-1321](2026-12-08-1321-m1pro-16g-parson-array-find-single-pi-lite/report.md) | parson-array-find | single · lite | bonsai Q2_0 | local-16g | 15/15 tests | time limit | 60 min | 1 | 5.9 | 10.8 |
| [2026-12-08-0950](2026-12-08-0950-m1pro-16g-parson-json-pointer-multi-pi-fast64/report.md) | parson-json-pointer | multi · fast64 | bonsai Q2_0 | next-16g | 40/44 tests | finished | 2.9 h | 7 | 7.1 | 13.5 |
| [2026-12-08-0946](2026-12-08-0946-m1pro-16g-parson-json-pointer-multi-pi-fast64/report.md) | parson-json-pointer | multi · fast64 | bonsai Q2_0 | next-16g | – | interrupted | 0 min | – | – | – |
| [2026-12-08-0504](2026-12-08-0504-m1pro-16g-parson-json-pointer-multi-pi-fast/report.md) | parson-json-pointer | multi · fast · effort low | bonsai Q2_0 | next-16g | 43/44 tests | stopped | 4.7 h | 9 | 8.2 | 13.1 |
| [2026-12-08-0103](2026-12-08-0103-m1pro-16g-parson-json-pointer-multi-pi-fast-b1k/report.md) | parson-json-pointer | multi · fast-b1k | bonsai Q2_0 | next-16g | 43/44 tests | finished | 4.0 h | 7 | 8.1 | 12.5 |
| [2026-12-07-2145](2026-12-07-2145-m1pro-16g-parson-json-pointer-multi-pi-lite/report.md) | parson-json-pointer | multi · lite | bonsai Q2_0 | next-16g | 43/44 tests | finished | 3.3 h | 7 | 6.7 | 11.0 |
| [2026-12-07-1711](2026-12-07-1711-m1pro-16g-parson-array-find-single-pi-long/report.md) | parson-array-find | single · long | bonsai Q2_0 | harness-16g | 15/15 tests | finished | 49 min | 1 | 5.8 | 12.4 |
| [2026-12-07-1535](2026-12-07-1535-m1pro-16g-parson-array-find-multi-pi-long/report.md) | parson-array-find | multi · long | bonsai Q2_0 | harness-16g | 15/15 tests | finished | 1.6 h | 8 | 7.3 | 12.2 |
| [2026-12-07-1447](2026-12-07-1447-m1pro-16g-parson-array-find-single-long/report.md) | parson-array-find | single · long · kilo | bonsai Q2_0 | harness-16g | 15/15 tests | finished | 48 min | 1 | 4.8 | 12.3 |
| [2026-12-07-1444](2026-12-07-1444-m1pro-16g-parson-array-find-multi-pi-long/report.md) | parson-array-find | multi · long | bonsai Q2_0 |  | – | interrupted | 2 min | 1 | 8.1 | 11.6 |
| [2026-12-07-1443](2026-12-07-1443-m1pro-16g-parson-array-find-single-long/report.md) | parson-array-find | single · long · kilo | bonsai Q2_0 | harness-16g | – | interrupted | 0 min | – | – | – |
| [2026-12-07-1348](2026-12-07-1348-m1pro-16g-parson-array-find-multi-pi-long/report.md) | parson-array-find | multi · long | bonsai Q2_0 | harness-16g | – | interrupted | 29 min | 4 | 7.7 | 11.7 |
| [2026-12-07-1132](2026-12-07-1132-m1pro-16g-parson-array-find-multi-long/report.md) | parson-array-find | multi · long · kilo | bonsai Q2_0 | harness-16g | 15/15 tests | finished | 2.2 h | 10 | 5.8 | 11.7 |
| [2026-12-07-0440](2026-12-07-0440-m1pro-16g-parson-json-pointer-multi-long/report.md) | parson-json-pointer | multi · long · kilo | bonsai Q2_0 | harness-16g | 44/44 tests | finished | 6.8 h | 9 | 5.4 | 12.2 |
| [2026-12-06-2012](2026-12-06-2012-m1pro-16g-parson-json-pointer-multi-pi-long/report.md) | parson-json-pointer | multi · long | bonsai Q2_0 | harness-16g | 44/44 tests | finished | 8.5 h | 16 | 6.6 | 12.1 |
| [2026-12-06-1802](2026-12-06-1802-m1pro-16g-parson-json-pointer-multi-pi-long/report.md) | parson-json-pointer | multi · long | bonsai Q2_0 | harness-16g | – | interrupted | 1 min | 1 | 8.3 | 14.3 |
| [2026-12-06-1405](2026-12-06-1405-m1pro-16g-parson-json-pointer-multi-pi-fast48b-2/report.md) | parson-json-pointer | multi · fast48b | bonsai Q2_0 | harness-16g | 44/44 tests | finished | 3.9 h | 11 | 8.2 | 13.3 |
| [2026-12-06-1405](2026-12-06-1405-m1pro-16g-parson-json-pointer-multi-pi-fast48b/report.md) | parson-json-pointer | multi · fast48b | bonsai Q2_0 | harness-16g | – | interrupted | 0 min | 1 | – | 2.2 |
| [2026-12-06-1311](2026-12-06-1311-m1pro-16g-parson-json-pointer-multi-pi-fast48b/report.md) | parson-json-pointer | multi · fast48b | bonsai Q2_0 | harness-16g | – | interrupted | 37 min | 3 | – | 13.1 |
| [2026-12-06-0718](2026-12-06-0718-m1pro-16g-parson-json-pointer-multi-pi-long/report.md) | parson-json-pointer | multi · long | bonsai Q2_0 | harness-16g | 44/44 tests | finished | 5.9 h | 11 | – | 11.4 |
| [2026-12-05-2227](2026-12-05-2227-m1pro-16g-parson-json-pointer-multi-long/report.md) | parson-json-pointer | multi · long · kilo | bonsai Q2_0 | harness-16g | 42/44 tests | finished | 8.8 h | 12 | 5.3 | 12.1 |
| [2026-12-05-0639](2026-12-05-0639-m1pro-16g-parson-json-pointer-single-max/report.md) | parson-json-pointer | single · max · kilo | bonsai Q2_0 | debug-16g | 44/44 tests | finished | 6.9 h | 1 | 3.5 | 13.5 |
| [2026-12-05-0021](2026-12-05-0021-m1pro-16g-parson-json-pointer-multi-lite/report.md) | parson-json-pointer | multi · lite · kilo | bonsai Q2_0 | debug-16g | – | failed | 6.3 h | 13 | 5.5 | 10.6 |
| [2026-12-04-2006](2026-12-04-2006-m1pro-16g-parson-json-pointer-multi-fast/report.md) | parson-json-pointer | multi · fast · kilo | bonsai Q2_0 | debug-16g | 42/44 tests | finished | 4.2 h | 13 | 7.6 | 12.8 |
| [2026-12-04-1540](2026-12-04-1540-m1pro-16g-parson-json-pointer-multi-long/report.md) | parson-json-pointer | multi · long · kilo | bonsai Q2_0 | debug-16g | 44/44 tests | finished | 4.4 h | 10 | 5.5 | 12.2 |
| [2026-12-04-1122](2026-12-04-1122-m1pro-16g-parson-json-pointer-multi-long/report.md) | parson-json-pointer | multi · long · effort medium · kilo | bonsai Q2_0 | debug-16g | 44/44 tests | finished | 4.3 h | 9 | 5.6 | 12.0 |
| [2026-12-04-1117](2026-12-04-1117-m1pro-16g-parson-json-pointer-multi-long/report.md) | parson-json-pointer | multi · long · effort medium · kilo | bonsai Q2_0 | debug-16g | – | interrupted | 3 min | 1 | – | 12.0 |
| [2026-12-04-1110](2026-12-04-1110-m1pro-16g-parson-json-pointer-multi-long/report.md) | parson-json-pointer | multi · long · effort medium · kilo | bonsai Q2_0 | debug-16g | – | interrupted | 6 min | 1 | 6.1 | 12.3 |
| [2026-12-04-1102](2026-12-04-1102-m1pro-16g-parson-json-pointer-multi-long/report.md) | parson-json-pointer | multi · long · effort medium · kilo | bonsai Q2_0 | debug-16g | – | interrupted | 6 min | 1 | 6.0 | 12.1 |
| [2026-12-04-1038](2026-12-04-1038-m1pro-16g-parson-json-pointer-multi-long/report.md) | parson-json-pointer | multi · long · effort medium · kilo | bonsai Q2_0 | debug-16g | – | interrupted | 0 min | – | – | – |
| [2026-12-04-0824](2026-12-04-0824-m1pro-16g-parson-json-pointer-multi-fast/report.md) | parson-json-pointer | multi · fast · kilo | bonsai Q2_0 | debug-16g | – | interrupted | 2.1 h | 9 | 7.7 | 13.3 |
| [2026-12-04-0307](2026-12-04-0307-m1pro-16g-parson-json-pointer-multi-max/report.md) | parson-json-pointer | multi · max · kilo | bonsai Q2_0 | debug-16g | 44/44 tests | finished | 5.3 h | 10 | 5.4 | 12.7 |
| [2026-12-03-2252](2026-12-03-2252-m1pro-16g-parson-json-pointer-multi-long/report.md) | parson-json-pointer | multi · long · kilo | bonsai Q2_0 | debug-16g | 43/44 tests | finished | 4.2 h | 13 | 5.5 | 12.0 |
| [2026-12-03-1757](2026-12-03-1757-m1pro-16g-parson-json-pointer-single-max/report.md) | parson-json-pointer | single · max · kilo | bonsai Q2_0 | local | – | interrupted | 13 min | 1 | 6.3 | 12.9 |
| [2026-12-03-1014](2026-12-03-1014-parson-json-pointer-single-max/report.md) | parson-json-pointer | single · max · kilo | bonsai Q2_0 | local | – | interrupted | 1.4 h | 1 | 4.8 | 13.4 |
| [2026-12-02-2019](2026-12-02-2019-parson-json-pointer-multi-long/report.md) | parson-json-pointer | multi · long · kilo | bonsai Q2_0 | local | 44/44 tests | finished | 13.9 h | 12 | 5.1 | 12.8 |
| 2026-12-02-1943 | parson-json-pointer | single · max · kilo | bonsai Q2_0 | local | – | failed | – | – | – | – |
| 2026-12-02-1943 | parson-json-pointer | multi · fast · kilo | bonsai Q2_0 | local | – | failed | – | – | – | – |
| [2026-12-02-1411](2026-12-02-1411-parson-array-find-multi-long/report.md) | parson-array-find | multi · long · kilo | bonsai Q2_0 | local | 15/15 tests | finished | 2.4 h | 9 | 5.8 | 12.2 |
| [2026-12-02-1324](2026-12-02-1324-parson-array-find-single-long/report.md) | parson-array-find | single · long · kilo | bonsai Q2_0 | local | 15/15 tests | finished | 29 min | 1 | – | – |
| [2026-12-01-pars](2026-12-01-parson-json-pointer-single-max/report.md) | parson-json-pointer | single · max · kilo | bonsai Q2_0 |  | 44/44 tests | finished | – | – | – | – |
