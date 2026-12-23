# Figures

Figures for a write-up of the evals, drawn from the runs and benchmarks in `evals/`.

```sh
python3 tools/figures/figures.py      # extract, then draw: build/figures/site/index.html
python3 tools/figures/figures.py 1 9  # only figures 1 and 9
python3 tools/figures/figures.py --images   # also SVG and PNG files in site/img/ (needs Node)
python3 tools/figures/extract.py      # only the tables: build/figures/data/*.csv (about 10 seconds)
```

`extract.py` flattens every run (those in `legacy/` too) and benchmark into tables keyed by run id:
`runs.csv` (setup, status, hidden-check score, metrics), `decode.csv` (speed by context
depth), `sessions.csv`, `steps.csv` (one row per model step), `memory.csv` (the 60 s
samples), `benches.csv`, `tasks.csv` (the tasks T0 planned), `calls.csv` (one row per tool
call and what it was for), `tests.csv` (every time the model ran the project's own tests),
`words.csv` (how often a word comes up in the reasoning) and `checks.csv` (every check
line, ok or failed, with an empty `label` column for sorting failures by hand). Its
docstring says where each column comes from. Standard library only, so it runs with the
Command Line Tools' Python like bonsai. `build/` is not committed: run it again after new
runs.

`figures.py` draws each figure as a [Vega-Lite 6](https://vega.github.io/vega-lite/) spec
with its data inline (`build/figures/site/specs/NN-name.vl.json`) and writes one page,
`build/figures/site/index.html`, that shows them all with tooltips. The specs are also
inside the page, so it opens straight from the disk (`file://`) as well as on GitHub
Pages; it loads Vega from a CDN, so it needs a network connection. Each figure's ⋯ menu
saves it as SVG or PNG. `--images` writes all of them to `site/img/` at once, with
vega-cli through Node's `npx` (the first run downloads it and takes a minute or two).

The look is dark, in Catppuccin Mocha, set once at the top of `figures.py`: Bonsai is
always blue, Qwen4 peach, Bonsai's older Q2_0 setup a deep teal and Qwen3.8 27B (in the
cloud) yellow. Colours that share a figure were checked for red-green colour weakness (the
comment above `PARTS` says which Catppuccin pairs look alike). One function per figure, `figNN_name(data) -> spec`.
Figures of the final evaluation round (the suites in `FINAL_SUITES`) use every run of a
cell, repeats included: means are geometric over the runs. The energy figure counts runs
since power logging began (17 Dec) as measured and fills in older ones from each model's
measured average draw. Figure 14 splits bash calls by the programs they ran (`commands`
in steps.csv; a call running several counts for each). Figure 17 sets Qwen3.8 27B,
the full-precision model Bonsai is compressed from, next to the Mac's models: its runs are
in the cloud (`cloud-qwen3.8-27b-kilo`), with the Kilo harness instead of Pi, in one session. Figure 18 is the
scoreboard: hidden tests passed and time taken for every cell of the final round.

Figures 6 and 22 split a run's output by the length of its text: thinking, messages, and
what went into tool calls. run.json's `reasoning_share` leaves the tool calls out, so it
makes the thinking look bigger than it was.

Titles say what is plotted, not the conclusion. Subtitles say how to read the chart, in a
sentence or two; how the data was picked or averaged belongs here or in the tooltips.
"Average" in a subtitle means the geometric mean for times and tokens.

Read results with the caveats in AGENTS.md: one run is one sample, and the runs before 14 December 2026 span
several bonsai versions, llama.cpp builds and weight files, so a change over time is
seldom one cause. Each row names its bonsai version, `llama_server`, `quant` and `profile`.

## Choices to keep when new runs come in

figures.py decides which runs each figure shows; new runs land in the figures by these
rules, so a figure changes without anyone touching it. Change a rule on purpose, here
and in the code, not by accident.

- **The final round** is every run of a suite in `FINAL_SUITES`, on
  the new weights (`NEW_QUANTS`), by Bonsai or Qwen4. A new suite counts only once it is
  added there. A cell is a problem, mode, profile and model; a profile other than `fast`
  gets its own row, named in brackets: "orderdesk (more context)" for `long`, "array-find
  (less memory)" for `lite`.
- **1, from 14 hours to under one:** the reference job's runs before `REFERENCE_UNTIL`
  (17 Dec), on an axis that ends there. The second samples and anything later stay out:
  the figure tells the story up to the final round. Runs that failed more than 5 hidden
  tests, or whose tests crashed, are left out as broken.
- **5, memory:** `fast` and `long` of each model on a 16 GB track.
- **8, time and tokens:** only problems both models ran in that mode.
- **10, one session and the task loop:** per model and problem the single session that
  passed the most tests (the fastest of them if several did), at 48K (`fast`) or with more
  room (`long`: Qwen4 96K, Bonsai 128K), one symbol for both; the context is in the
  tooltip. Next to it the best task-loop run, picked the same way and shown only where the
  model has a single session. Only scores below full are written out. Rows sort by the single sessions' score, and problems only one model ran in one session go to the bottom, so the other
  model's rows have no gaps.
- **11 and 12, context use:** the dashed line and the markers sit where bonsai sends its
  message, at 80% of a session's limit (43.0K, not the 48K window), so at 34.4K. T0 plans the
  job and isn't one of its tasks. A session's label is left out where the next one is too close.
- **15, the vague request:** each model's latest two complete task-loop runs of the final
  round (`VAGUE_RUNS`), in the order they ran. A model with fewer isn't shown. Single
  sessions are left out. All the scores are in 18.
- **17, compression:** in one session, only the profile with the most context a model ran,
  as the cloud model had all it needed.
- **18, the scoreboard:** every run of a cell: the range of scores and the geometric mean
  of the time, the colour by the mean score, without `lite`. In one session, a profile with
  more room than `fast` stands for the model and the context is written out; where a model
  ran both, the cell is split. A red edge marks a cell where a run stopped at a full context.
  A model that didn't run a cell gets a grey n/a.
- **19, two nights:** the runs of figure 12, the latest complete one per model. `STUCK` in the
  code says what a run was stuck on; read its log before adding one.
- **20, speed and tokens:** all finished task-loop runs of the reference job, later ones
  too, without the broken ones (as in figure 1).
- **21 and 22, hidden tests and 100 tokens:** every task-loop run of the final round, 21
  with `fast` only.
- **23, sessions:** per model the slowest JSON Patch run that passed every hidden test.
- **24, thinking out loud:** every run of the final round, both modes. The words are `WORDS`
  in extract.py, without those that came up fewer than 10 times in all; the quotes are picked by hand from the logs, word for word.

## The write-up

The page is built from `docs/blog/post.md` on every push to main (the Pages workflow runs
`tools/gendocs.py`, which calls `tools/blog.py`). `docs/blog/` keeps a copy of the figures
the post shows, so the post changes only when someone copies new ones over:

```sh
python3 tools/figures/figures.py --images   # redraw every figure from evals/
python3 tools/blog.py --figures             # copy the post's figures over, preview in build/blog/
```

The post quotes numbers that come from the figures. After copying new figures, check
these against them, and keep the post about as long as it is (it grows by replacing
sentences, not by adding paragraphs):

- 1: "almost 14 hours", "about an hour and a half", "a bit less than one", "a little over 4
  hours", and the tokens of the first run and a recent one (184,000 and 45,000, `runs.csv`).
- 2: tokens per second (5, about 8, 13) and "about 17 tokens per second to Bonsai's 13".
- 3: the machine-hours in its subtitle ("286 hours of test runs").
- 9: Qwen4 "1.1 to 2.8 times faster".
- 10: "up to six times faster", the single sessions' scores.
- 12: how many tasks each model planned and how often it filled its context. The 68 minutes on
  one failing test in the same run are in 19.
- 15: which checks no run passed, and which only Qwen4 did.
- 16: the total kWh.
- 18: the scores quoted for the refactoring and the SQL reports.
- 24: "wait" "about once every 200 to 250 words".
- `sessions.csv`: the sessions Bonsai was asked to wrap up (46), those that finished their
  task (28); the two that saved a checkpoint are counted from the logs.
