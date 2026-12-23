# Eval runs

<!-- bonsai writes this page after every run, from every run.json and benchmark file: don't edit it. -->

1 runs and 0 benchmarks on 1 machine, 2026-12-23 to 2026-12-23. What a run is and how to make one: [evals/README.md](../README.md). What the passes through a suite found: `../passes/<suite>/<pass>/analysis.md`.

Older results, on earlier versions of the problems: [runs/legacy/README.md](legacy/README.md).

## Results

The score and the time of each model; a score links to its run. *Scored by* says what it counts, for example milestones. Several runs show the lowest and highest. *How*: the mode (multi: the task loop, single: one session) and the profile. A run that ended before the agent was finished says why. Runs without a result only show up when there is no other.

Version 2.0 of the problems. One run is one sample: identical runs have differed by two hours.

### Apple M1 Pro · 16 GB (`m1pro-16g`)

1 runs, 0 benchmarks · macOS 26.7.3 · bonsai 0.7.1.

| problem | how | scored by | qwen-35b UD-IQ2_XXS |
| --- | --- | --- | --- |
| parson-array-find | single · lite · no compaction | – | interrupted |

## All runs

Newest first; each links to its report.

| run | problem | how | model | suite | score | ended | time | sessions | tokens/s | wired GB |
| --- | --- | --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: |
| [2026-12-23-1535](2026-12-23-1535-m1pro-16g-parson-array-find-single-pi-qwen-35b-lite/report.md) | parson-array-find | single · lite · no compaction | qwen-35b UD-IQ2_XXS | 16g-probes | – | interrupted | 2 min | 1 | 16.1 | 10.8 |
