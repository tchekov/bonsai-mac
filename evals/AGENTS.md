# Working on the evals

For problems, suites, runs, analyses and new models. The rules in ../AGENTS.md hold here too.
README.md says how to run evals, problems/README.md how to write a problem.

## Reading results

- Claims about runs come from the raw logs (`logs/iter-*.jsonl`, `server.log`,
  `iterations.jsonl`), not from model-written `analysis.md` files.
- Read ../docs/findings.md first: it has what earlier runs showed. After an analysis, correct it instead of only
  adding to it.
- The maintainer sometimes uses the Mac during a round, and Qwen 35B then writes at half its speed. No speed may
  include that time, unless it is about just that. The reports and figures leave it out, and steps in which the
  Mac slept. If you compute a speed from the raw logs, do it too: `timing.measured(run folder)` in src/bonsai_evals/
  marks the steps and requests (`disturbed`). llama-server's times in server.log include sleep, Pi's don't.
  Scores aren't corrected: if a run with a time limit lost time to swapping, its report says about how much, so mention
  it next to the score.
- One run is one sample. Say so, and don't rank settings on it.
- Don't explain the latest failure by itself. Look for the pattern in older runs and say how
  often it happened.

## Comparing models

Every model gets 16g-small, promising ones 16g-medium too, and the best ones 16g-large (`bonsai eval run
<suites> -m <model> -y`; `--lines N` takes several models through a suite job by job).
While a model's round is open, don't change these problems,
their prompts or the lite/fast profiles; if a change can't wait, say in CHANGELOG.md
which runs had it.

The problems share one version. A change to a prompt, check or source raises its
minor number in evals/problems/CHANGELOG.md, which names the problems affected and
says if their runs were repeated. Prompts say what to deliver, not how to work, and give no
hints toward the solution.

## Trying a new model

1. It has to load in a released build of llama.cpp. No custom builds or patches for a candidate.
2. Benchmarks first, with the promising combinations of settings.
3. Then its four profiles from those numbers: lite, fast, long and max.
4. Then the eval suites.

## Long runs

- Write a suite, or a script around several, with the most useful line first and the hours per
  line, so that it can be stopped at any time and still be worth something. Say which hours are
  measured and which are guesses.
- Benchmarks come first, right after a restart of the Mac: leftover swap slows them down.
- `-y` skips the question at the start, for queues.
- Before a long round, write down in a few lines what was checked (the prompts, the profiles, that
  each model loads in a released build) and what wasn't.
- Don't apply patches in the clone while a round runs: an editable install runs from it.
