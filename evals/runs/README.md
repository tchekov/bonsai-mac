# Eval runs

<!-- bonsai writes this page after every run, from every run.json and benchmark file: don't edit it. -->

1 runs and 0 benchmarks on 1 machine, 2026-12-23 to 2026-12-23. What a run is and how to make one: [evals/README.md](../README.md). What the passes through a suite found: `../passes/<suite>/<pass>/analysis.md`.

Older results, on earlier versions of the problems: [runs/legacy/README.md](legacy/README.md).

*all checks*: runs that passed every check, of the finished ones (complete, timeout or stopped). *hidden tests*: the median count of the problem's hidden tests passed. *setup*: model and profile (bonsai · fast) or a cloud model, harness, and the reasoning effort when it isn't high. Times, sessions, speed (output tokens per second over the whole run) and wired memory are medians, except the peak. *unfinished*: failed or interrupted runs, left out of the other columns.

## By machine

### Apple M1 Pro · 16 GB (`m1pro-16g`)

1 runs, 0 benchmarks · macOS 26.7.3 · bonsai 0.7.1.

**Agent runs** by problem, mode and setup

| problem | mode | setup | runs | all checks | hidden tests | time | sessions | tok/s | peak wired GB | unfinished |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| parson-array-find | single | qwen-35b UD-IQ2_XXS · lite · pi · no compaction · problems v2.0 | 0 | – | – | – | – | – | – | 1 |


## All runs

Newest first; the run links to its report.md.

| run | machine | problem | mode | setup | suite | status | checks | hidden tests | time | sessions |
| --- | --- | --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: |
| [2026-12-23-1535](2026-12-23-1535-m1pro-16g-parson-array-find-single-pi-qwen-35b-lite/report.md) | m1pro-16g | parson-array-find | single | qwen-35b UD-IQ2_XXS · lite · pi · no compaction · problems v2.0 | 16g-probes | interrupted | – | – | 2 min | 1 |
