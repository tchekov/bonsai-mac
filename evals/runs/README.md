# Eval runs

<!-- bonsai writes this page after every run, from every run.json and benchmark file: don't edit it. -->

38 runs and 16 benchmarks on 1 machine, 2026-12-23 to 2026-12-31. What a run is and how to make one: [evals/README.md](../README.md). What the passes through a suite found: `../passes/<suite>/<pass>/analysis.md`.

Older results, on earlier versions of the problems: [runs/legacy/README.md](legacy/README.md).

## Results

The score and the time of each model; a score links to its run. *Scored by* says what it counts, for example milestones. A percentage next to it is the share of the hidden tests that pass, every milestone with the same weight, or of the way to the last level. Several runs show the lowest and highest. *How*: the mode (multi: the task loop, single: one session) and the profile. A run that ended before the agent was finished says why. Runs without a result only show up when there is no other.

One run is one sample: identical runs have differed by two hours.

### Apple M1 Pro · 16 GB (`m1pro-16g`)

38 runs, 16 benchmarks · macOS 26.7.3 · bonsai 0.7.1, 0.8.0, 0.9.0.

| problem | how | scored by | bonsai PTQ1_0 | qwen-35b UD-IQ2_XXS | glimmer UD-IQ2_XXS |
| --- | --- | --- | --- | --- | --- |
| waterbook | multi · fast · problems v2.0 | milestones | [3/8](2026-12-24-2231-m1pro-16g-waterbook-multi-pi-bonsai-fast/report.md) · 16.0 h · time limit | [7/8](2026-12-24-0943-m1pro-16g-waterbook-multi-pi-qwen-35b-fast/report.md) · 12.8 h | [7/8](2026-12-25-1432-m1pro-16g-waterbook-multi-pi-glimmer-fast/report.md) · 5.7 h |
| waterbook | multi · fast · problems v2.1 | milestones | [0/8 · 2%](2026-12-31-0102-m1pro-16g-waterbook-multi-pi-bonsai-fast/report.md) · 2.2 h · time limit | 0–2/8 · 0–37% · 14 min–2.2 h · 2 runs | [4/8 · 50%](2026-12-30-2247-m1pro-16g-waterbook-multi-pi-glimmer-fast/report.md) · 2.2 h · time limit |
| sightings | single · fast · no compaction · problems v2.0 | tests | [3/3](2026-12-24-0420-m1pro-16g-sightings-single-pi-bonsai-fast/report.md) · 32 min | [1/3](2026-12-24-0059-m1pro-16g-sightings-single-pi-qwen-35b-fast/report.md) · 31 min · context full | [3/3](2026-12-24-0722-m1pro-16g-sightings-single-pi-glimmer-fast/report.md) · 60 min |
| sightings | single · fast · no compaction · problems v2.1 | requirements | [6/7](2026-12-31-0423-m1pro-16g-sightings-single-pi-bonsai-fast/report.md) · 44 min | [7/7](2026-12-31-0318-m1pro-16g-sightings-single-pi-qwen-35b-fast/report.md) · 23 min | [6/7](2026-12-31-0342-m1pro-16g-sightings-single-pi-glimmer-fast/report.md) · 41 min |
| airtime | multi · fast · problems v2.0 | milestones | [1/8](2026-12-26-0537-m1pro-16g-airtime-multi-pi-bonsai-fast/report.md) · 16.0 h · time limit | [3/8](2026-12-25-2015-m1pro-16g-airtime-multi-pi-qwen-35b-fast/report.md) · 9.3 h | [8/8](2026-12-26-2139-m1pro-16g-airtime-multi-pi-glimmer-fast/report.md) · 12.0 h |
| airtime | multi · fast · problems v2.1 | milestones |  | [0/6 · 23%](2026-12-31-0507-m1pro-16g-airtime-multi-pi-qwen-35b-fast/report.md) · 3.0 h · time limit |  |
| uplink | multi · fast · problems v2.0 | levels | [0/8](2026-12-27-1003-m1pro-16g-uplink-multi-pi-bonsai-fast/report.md) · 16.0 h · time limit | interrupted | [5/8](2026-12-28-0210-m1pro-16g-uplink-multi-pi-glimmer-fast/report.md) · 8.3 h |
| calendar-rules | multi · fast · problems v2.0 | milestones | [0/8](2026-12-29-0241-m1pro-16g-calendar-rules-multi-pi-bonsai-fast/report.md) · 1.9 h · stopped | [2/8](2026-12-28-1035-m1pro-16g-calendar-rules-multi-pi-qwen-35b-fast/report.md) · 16.0 h · time limit | [3/8](2026-12-29-0438-m1pro-16g-calendar-rules-multi-pi-glimmer-fast/report.md) · 16.0 h · time limit |
| ledger-import | single · fast · no compaction · problems v2.0 | tests | [14/20](2026-12-24-0451-m1pro-16g-ledger-import-single-pi-bonsai-fast/report.md) · 29 min | [15/20](2026-12-24-0130-m1pro-16g-ledger-import-single-pi-qwen-35b-fast/report.md) · 30 min · context full | [17/20](2026-12-24-0822-m1pro-16g-ledger-import-single-pi-glimmer-fast/report.md) · 55 min |
| parson-array-find | single · lite · no compaction · problems v2.0 | tests | [15/15](2026-12-24-0251-m1pro-16g-parson-array-find-single-pi-bonsai-lite/report.md) · 59 min · context full | [15/15](2026-12-24-0025-m1pro-16g-parson-array-find-single-pi-qwen-35b-lite/report.md) · 13 min | [15/15](2026-12-24-0619-m1pro-16g-parson-array-find-single-pi-glimmer-lite/report.md) · 27 min |
| kennel | single · fast · no compaction · problems v2.0 | tests | [1/3](2026-12-24-0350-m1pro-16g-kennel-single-pi-bonsai-fast/report.md) · 29 min · context full | [1/3](2026-12-24-0038-m1pro-16g-kennel-single-pi-qwen-35b-fast/report.md) · 21 min · context full | [1/3](2026-12-24-0646-m1pro-16g-kennel-single-pi-glimmer-fast/report.md) · 35 min · context full |
| sales-report | single · fast · no compaction · problems v2.0 | tests | [25/25](2026-12-24-0521-m1pro-16g-sales-report-single-pi-bonsai-fast/report.md) · 36 min | [10/25](2026-12-24-0200-m1pro-16g-sales-report-single-pi-qwen-35b-fast/report.md) · 26 min · context full | [14/25](2026-12-24-0917-m1pro-16g-sales-report-single-pi-glimmer-fast/report.md) · 26 min |

## Speed

The benchmarks: tokens per second while writing (median), by the length of the prompt before it, and while reading the shortest prompt.

| model · profile | window | KV | benchmarks | after 4K | after 32K | reading | wired GB, peak |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| bonsai PTQ1_0 · fast | 48K | f16 | 2 | 14.4 | 11.2 | 54 | 10.8 |
| bonsai PTQ1_0 · lite | 48K | q4_0 | 1 | 13.0 | 7.0 | 55 | 8.1 |
| glimmer UD-IQ2_XXS · fast | 48K | f16 | 2 | 6.6 | 6.2 | 58 | 12.3 |
| glimmer UD-IQ2_XXS · lite | 48K | q4_0 | 1 | 6.5 | 5.8 | 58 | 11.5 |
| qwen-35b UD-IQ2_XXS · cpu0 | 48K | q4_0 | 1 | 28.6 | 27.3 | 266 | 12.7 |
| qwen-35b UD-IQ2_XXS · cpu4 | 48K | q4_0 | 1 | 26.5 | 25.6 | 223 | 12.0 |
| qwen-35b UD-IQ2_XXS · fast | 48K | f16 | 6 | 20.2 | 18.0 | 135 | 11.9 |
| qwen-35b UD-IQ2_XXS · lite | 48K | f16 | 1 | 12.5 | 16.2 | 189 | 10.2 |
| qwen-35b UD-IQ2_XXS · ub2048 | 48K | f16 | 1 | 17.3 | 16.2 | 163 | 12.0 |

## All runs

Newest first; each links to its report.

| run | problem | how | model | suite | score | ended | time | sessions | tokens/s | wired GB |
| --- | --- | --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: |
| [2026-12-31-0507](2026-12-31-0507-m1pro-16g-airtime-multi-pi-qwen-35b-fast/report.md) | airtime | multi · fast · problems v2.1 | qwen-35b UD-IQ2_XXS | 16g-medium | 0/6 milestones, 23% | time limit | 3.0 h | 8 | 18.7 | 11.9 |
| [2026-12-31-0423](2026-12-31-0423-m1pro-16g-sightings-single-pi-bonsai-fast/report.md) | sightings | single · fast · no compaction · problems v2.1 | bonsai PTQ1_0 | 16g-small | 6/7 requirements | finished | 44 min | 1 | 12.2 | 10.6 |
| [2026-12-31-0342](2026-12-31-0342-m1pro-16g-sightings-single-pi-glimmer-fast/report.md) | sightings | single · fast · no compaction · problems v2.1 | glimmer UD-IQ2_XXS | 16g-small | 6/7 requirements | finished | 41 min | 1 | 6.5 | 12.2 |
| [2026-12-31-0318](2026-12-31-0318-m1pro-16g-sightings-single-pi-qwen-35b-fast/report.md) | sightings | single · fast · no compaction · problems v2.1 | qwen-35b UD-IQ2_XXS | 16g-small | 7/7 requirements | finished | 23 min | 1 | 18.5 | 11.8 |
| [2026-12-31-0102](2026-12-31-0102-m1pro-16g-waterbook-multi-pi-bonsai-fast/report.md) | waterbook | multi · fast · problems v2.1 | bonsai PTQ1_0 | 16g-small | 0/8 milestones, 2% | time limit | 2.2 h | 3 | 12.1 | 10.7 |
| [2026-12-30-2247](2026-12-30-2247-m1pro-16g-waterbook-multi-pi-glimmer-fast/report.md) | waterbook | multi · fast · problems v2.1 | glimmer UD-IQ2_XXS | 16g-small | 4/8 milestones, 50% | time limit | 2.2 h | 6 | 6.5 | 12.5 |
| [2026-12-30-2030](2026-12-30-2030-m1pro-16g-waterbook-multi-pi-qwen-35b-fast/report.md) | waterbook | multi · fast · problems v2.1 | qwen-35b UD-IQ2_XXS | 16g-small | 2/8 milestones, 37% | time limit | 2.2 h | 9 | 20.6 | 12.2 |
| [2026-12-30-1425](2026-12-30-1425-m1pro-16g-sightings-single-pi-qwen-35b-fast/report.md) | sightings | single · fast · no compaction · problems v2.1 | qwen-35b UD-IQ2_XXS | 16g-small | – | interrupted | 1 min | 1 | – | 11.5 |
| [2026-12-30-1350](2026-12-30-1350-m1pro-16g-waterbook-multi-pi-qwen-35b-fast/report.md) | waterbook | multi · fast · problems v2.1 | qwen-35b UD-IQ2_XXS | 16g-small | 0/8 milestones, 0% | finished | 14 min | 1 | 17.3 | 11.9 |
| [2026-12-30-0004](2026-12-30-0004-m1pro-16g-uplink-multi-pi-qwen-35b-fast/report.md) | uplink | multi · fast · problems v2.0 | qwen-35b UD-IQ2_XXS | 16g-jobs-second-try | – | interrupted | 9.1 h | 21 | 19.8 | 12.0 |
| [2026-12-29-0438](2026-12-29-0438-m1pro-16g-calendar-rules-multi-pi-glimmer-fast/report.md) | calendar-rules | multi · fast · problems v2.0 | glimmer UD-IQ2_XXS | 16g-jobs | 3/8 milestones | time limit | 16.0 h | 49 | 6.8 | 12.4 |
| [2026-12-29-0241](2026-12-29-0241-m1pro-16g-calendar-rules-multi-pi-bonsai-fast/report.md) | calendar-rules | multi · fast · problems v2.0 | bonsai PTQ1_0 | 16g-jobs | 0/8 milestones | stopped | 1.9 h | 3 | 11.7 | 10.6 |
| [2026-12-28-1035](2026-12-28-1035-m1pro-16g-calendar-rules-multi-pi-qwen-35b-fast/report.md) | calendar-rules | multi · fast · problems v2.0 | qwen-35b UD-IQ2_XXS | 16g-jobs | 2/8 milestones | time limit | 16.0 h | 37 | 20.4 | 12.8 |
| [2026-12-28-0210](2026-12-28-0210-m1pro-16g-uplink-multi-pi-glimmer-fast/report.md) | uplink | multi · fast · problems v2.0 | glimmer UD-IQ2_XXS | 16g-jobs | 5/8 levels | finished | 8.3 h | 21 | 7.0 | 12.4 |
| [2026-12-27-1003](2026-12-27-1003-m1pro-16g-uplink-multi-pi-bonsai-fast/report.md) | uplink | multi · fast · problems v2.0 | bonsai PTQ1_0 | 16g-jobs | 0/8 levels | time limit | 16.0 h | 17 | 11.7 | 10.9 |
| [2026-12-27-0939](2026-12-27-0939-m1pro-16g-uplink-multi-pi-qwen-35b-fast/report.md) | uplink | multi · fast · problems v2.0 | qwen-35b UD-IQ2_XXS | 16g-jobs | 0/8 levels | failed | 23 min | 1 | 19.4 | 11.4 |
| [2026-12-26-2139](2026-12-26-2139-m1pro-16g-airtime-multi-pi-glimmer-fast/report.md) | airtime | multi · fast · problems v2.0 | glimmer UD-IQ2_XXS | 16g-jobs | 8/8 milestones | finished | 12.0 h | 26 | 6.9 | 12.2 |
| [2026-12-26-0537](2026-12-26-0537-m1pro-16g-airtime-multi-pi-bonsai-fast/report.md) | airtime | multi · fast · problems v2.0 | bonsai PTQ1_0 | 16g-jobs | 1/8 milestones | time limit | 16.0 h | 23 | 11.9 | 10.9 |
| [2026-12-25-2015](2026-12-25-2015-m1pro-16g-airtime-multi-pi-qwen-35b-fast/report.md) | airtime | multi · fast · problems v2.0 | qwen-35b UD-IQ2_XXS | 16g-jobs | 3/8 milestones | finished | 9.3 h | 30 | 19.5 | 11.6 |
| [2026-12-25-1432](2026-12-25-1432-m1pro-16g-waterbook-multi-pi-glimmer-fast/report.md) | waterbook | multi · fast · problems v2.0 | glimmer UD-IQ2_XXS | 16g-jobs | 7/8 milestones | finished | 5.7 h | 13 | 7.0 | 12.2 |
| [2026-12-24-2231](2026-12-24-2231-m1pro-16g-waterbook-multi-pi-bonsai-fast/report.md) | waterbook | multi · fast · problems v2.0 | bonsai PTQ1_0 | 16g-jobs | 3/8 milestones | time limit | 16.0 h | 22 | 12.1 | 10.5 |
| [2026-12-24-0943](2026-12-24-0943-m1pro-16g-waterbook-multi-pi-qwen-35b-fast/report.md) | waterbook | multi · fast · problems v2.0 | qwen-35b UD-IQ2_XXS | 16g-jobs | 7/8 milestones | finished | 12.8 h | 34 | 19.7 | 12.2 |
| [2026-12-24-0917](2026-12-24-0917-m1pro-16g-sales-report-single-pi-glimmer-fast/report.md) | sales-report | single · fast · no compaction · problems v2.0 | glimmer UD-IQ2_XXS | 16g-probes | 14/25 tests | finished | 26 min | 1 | 7.2 | 12.6 |
| [2026-12-24-0822](2026-12-24-0822-m1pro-16g-ledger-import-single-pi-glimmer-fast/report.md) | ledger-import | single · fast · no compaction · problems v2.0 | glimmer UD-IQ2_XXS | 16g-probes | 17/20 tests | finished | 55 min | 1 | 6.8 | 12.0 |
| [2026-12-24-0722](2026-12-24-0722-m1pro-16g-sightings-single-pi-glimmer-fast/report.md) | sightings | single · fast · no compaction · problems v2.0 | glimmer UD-IQ2_XXS | 16g-probes | 3/3 tests | finished | 60 min | 1 | 6.7 | 12.0 |
| [2026-12-24-0646](2026-12-24-0646-m1pro-16g-kennel-single-pi-glimmer-fast/report.md) | kennel | single · fast · no compaction · problems v2.0 | glimmer UD-IQ2_XXS | 16g-probes | 1/3 tests | context full | 35 min | 1 | 6.7 | 12.0 |
| [2026-12-24-0619](2026-12-24-0619-m1pro-16g-parson-array-find-single-pi-glimmer-lite/report.md) | parson-array-find | single · lite · no compaction · problems v2.0 | glimmer UD-IQ2_XXS | 16g-probes | 15/15 tests | finished | 27 min | 1 | 6.5 | 11.4 |
| [2026-12-24-0521](2026-12-24-0521-m1pro-16g-sales-report-single-pi-bonsai-fast/report.md) | sales-report | single · fast · no compaction · problems v2.0 | bonsai PTQ1_0 | 16g-probes | 25/25 tests | finished | 36 min | 1 | 12.4 | 10.4 |
| [2026-12-24-0451](2026-12-24-0451-m1pro-16g-ledger-import-single-pi-bonsai-fast/report.md) | ledger-import | single · fast · no compaction · problems v2.0 | bonsai PTQ1_0 | 16g-probes | 14/20 tests | finished | 29 min | 1 | 12.6 | 10.3 |
| [2026-12-24-0420](2026-12-24-0420-m1pro-16g-sightings-single-pi-bonsai-fast/report.md) | sightings | single · fast · no compaction · problems v2.0 | bonsai PTQ1_0 | 16g-probes | 3/3 tests | finished | 32 min | 1 | 12.3 | 10.3 |
| [2026-12-24-0350](2026-12-24-0350-m1pro-16g-kennel-single-pi-bonsai-fast/report.md) | kennel | single · fast · no compaction · problems v2.0 | bonsai PTQ1_0 | 16g-probes | 1/3 tests | context full | 29 min | 1 | 11.7 | 10.5 |
| [2026-12-24-0251](2026-12-24-0251-m1pro-16g-parson-array-find-single-pi-bonsai-lite/report.md) | parson-array-find | single · lite · no compaction · problems v2.0 | bonsai PTQ1_0 | 16g-probes | 15/15 tests | context full | 59 min | 1 | 7.5 | 8.3 |
| [2026-12-24-0200](2026-12-24-0200-m1pro-16g-sales-report-single-pi-qwen-35b-fast/report.md) | sales-report | single · fast · no compaction · problems v2.0 | qwen-35b UD-IQ2_XXS | 16g-probes | 10/25 tests | context full | 26 min | 1 | 19.6 | 11.4 |
| [2026-12-24-0130](2026-12-24-0130-m1pro-16g-ledger-import-single-pi-qwen-35b-fast/report.md) | ledger-import | single · fast · no compaction · problems v2.0 | qwen-35b UD-IQ2_XXS | 16g-probes | 15/20 tests | context full | 30 min | 1 | 19.8 | 11.3 |
| [2026-12-24-0059](2026-12-24-0059-m1pro-16g-sightings-single-pi-qwen-35b-fast/report.md) | sightings | single · fast · no compaction · problems v2.0 | qwen-35b UD-IQ2_XXS | 16g-probes | 1/3 tests | context full | 31 min | 1 | 19.2 | 11.3 |
| [2026-12-24-0038](2026-12-24-0038-m1pro-16g-kennel-single-pi-qwen-35b-fast/report.md) | kennel | single · fast · no compaction · problems v2.0 | qwen-35b UD-IQ2_XXS | 16g-probes | 1/3 tests | context full | 21 min | 1 | 18.5 | 11.7 |
| [2026-12-24-0025](2026-12-24-0025-m1pro-16g-parson-array-find-single-pi-qwen-35b-lite/report.md) | parson-array-find | single · lite · no compaction · problems v2.0 | qwen-35b UD-IQ2_XXS | 16g-probes | 15/15 tests | finished | 13 min | 1 | 17.7 | 10.1 |
| [2026-12-23-1535](2026-12-23-1535-m1pro-16g-parson-array-find-single-pi-qwen-35b-lite/report.md) | parson-array-find | single · lite · no compaction · problems v2.0 | qwen-35b UD-IQ2_XXS | 16g-probes | – | interrupted | 2 min | 1 | 16.1 | 10.8 |
