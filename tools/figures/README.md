# Figures

Figures of the evals, drawn from the runs and benchmarks in `evals/`, for one model or several.

```sh
python3 tools/figures/figures.py                        # extract, then draw: build/figures/site/index.html
python3 tools/figures/figures.py --models bonsai,qwen-35b  # only these models, in this order
python3 tools/figures/figures.py --round v2             # another round of evals
python3 tools/figures/figures.py --no-extract           # draw again from the same tables
python3 tools/figures/extract.py                        # only the tables: build/figures/data/*.csv (about 10 seconds)
```

`extract.py` flattens every run (the older ones in `legacy/` too) and benchmark into tables keyed by run id:
`runs.csv` (setup, status, score, metrics, what came before the first edit), `sessions.csv`,
`steps.csv` (one row per model step), `benches.csv`, `tasks.csv` (the tasks T0 planned), `calls.csv` (one row per tool
call and what it was for), `tests.csv` (every time the model ran the project's own tests),
`phases.csv` (a task-loop run's model time by phase), `words.csv` (how often a word comes up in the reasoning) and `checks.csv` (every check
line, ok or failed, with an empty `label` column for sorting failures by hand). Its
docstring says where each column comes from. Standard library only, so it runs with the
Command Line Tools' Python like bonsai. `build/` is not committed: run it again after new
runs.

`draw.py` has what the figures are drawn with: colours, scales, marks, the tooltip, CSS and
a little JavaScript. A figure is plain HTML and SVG with positions in per cent, so it fits a
phone and a wide page, and it needs no network connection. Point at a mark, tap it or
reach it with the Tab key for the numbers behind it; a model's name in the legend dims the
others. The font is Inter, in `docs/fonts/` (its licence is next to it).

`figures.py` has one function per figure, `name(d) -> HTML`, listed by section in
`SECTIONS`. `d` holds the tables, the chosen models and the round. A figure that has nothing
to show for these models returns "" and is left out. The page has three sections; add a
heading inside one before adding a fourth. Figures go by name: `figures/#scoreboard` links to
one, and `[Figure scoreboard: …]` places it in the post. The faint number in a figure's corner is
an id to talk about it (`NUMBERS` in figures.py), not a position: a new figure takes the next one,
and a retired figure leaves a gap.

## A new model, a new round

- **A model** is one line in `MODELS`: id, short name, full name, colour and the files (quants) its runs in the
  rounds used. `SPARE` in draw.py is a colour for the next one. Until it has a line, its runs
  aren't drawn, and figures.py says so. Three more places are picked by hand and are
  optional: `MEMORY` and `SPEED_BENCHES` (its benchmarks) and `QUOTES`.
- **A round** is an entry in `ROUNDS`: the suites whose runs are compared, their problems in
  the figures' order, and the job whose single runs are shown. `v1` is December 2026, `v2` the
  problems v2.0. `ROUND` is the one the pages show. Milestones, levels and requirements are
  drawn like hidden tests. So far `v2` was only tried with made-up runs.

## How they look

- Dark, in Catppuccin Mocha. A model has the same colour everywhere: Bonsai blue, Qwen 35B peach,
  Glimmer a darker pink, Bonsai's old setup (Q2_0) a darker blue, Qwen3.8 27B in the cloud mint.
- A model's name is short: the model rather than its family (Glimmer, as Meta has other Muse
  models), no version number, and a size where it wouldn't be clear otherwise (Qwen 35B). The
  full names are at the top of the page. The uncompressed Qwen3.8 27B keeps its version, so that nobody takes it for the current 27B.
- Colours in one figure differ in brightness, not only in hue: with red-green colour
  weakness, hues alone are hard to tell apart, blue and violet too. The comments at the top of
  draw.py have the measurements. Failed or incomplete is a hollow mark, never only a colour.
- A figure should say its main point in the first second. Where one number per model sums it
  up, it stands above the marks, big and in the model's colour, and replaces the legend
  (`numbers` in draw.py). An average that compares models is taken only over jobs that all of
  them have runs of.
- "Even" is grey, and so is everything that isn't the point: the setting that is used is
  bright, the others are faint. Sort rows and columns so that the marks make a shape, unless a
  fixed order helps to compare figures. A label next to a mark is better than a legend entry.
- Each model has its own line within a row, so that dots don't hide each other. Values are dots,
  one per run, where there are few runs; averages say so.
- Titles say what is plotted, not the conclusion, which may change with the next run or
  another set of models; the big numbers change along. Subtitles say how to read the chart, in a
  sentence or two; how the data was picked or averaged belongs here or in the tooltips.
  "Average" means the geometric mean for times and tokens.
- Text doesn't shrink with a figure, so what fits depends on the width. Give a label the width it
  needs (`from_px` in draw.py) and CSS hides it in a narrower plot; ticks, bars, task names and the names
  above a stacked bar do this by themselves. What disappears must still be in a legend, a
  tooltip or a row's name; in tools, a program without room for its name moves into "other".
- Every group of rows has its own axis, with what it shows, as the panels stand below each other on a
  narrow page.
- Two or three widths don't show what happens between them: drag a changed page from 340 px
  to 900.

Read results with the caveats in AGENTS.md: one run is one sample, and the runs before 14 December 2026 span
several bonsai versions, llama.cpp builds and weight files, so a change over time is
seldom one cause. Each row names its bonsai version, `llama_server`, `quant` and `profile`.

## Choices to keep when new runs come in

figures.py decides which runs each figure shows; new runs land in the figures by these
rules, so a figure changes without anyone touching it. Change a rule on purpose, here
and in the code, not by accident.

- **A round's runs** are all complete, stopped or failed runs of its suites by the chosen models, on
  the files in `MODELS`. The `lite` profile is left out where jobs are compared.
- **which-model:** per pair of models, the jobs both ran on `fast`; the task loop and one
  session count apart. A model is ahead only if each of its runs beats every run of the other.
  Most jobs ran once, so a win can be luck. Tests compare the share that passed. Time leaves
  out runs that ran out of context, as those stop early.
- **scoreboard:** every run of a cell: the range of scores and the geometric mean of the time,
  the colour by the mean score. A session with more than 48K says so; where a model ran
  both, the cell is split. "full" marks a run that stopped at a full context.
- **time-and-tokens:** only problems at least two of the models ran in that mode, the longest
  last. The averages are over finished runs on `fast`.
- **speed-or-tokens:** the other models against the first one in `--models`. Finished runs on
  `fast` only, the largest gain first. A model's average is over all jobs it shares with the first.
- **hidden-tests:** task-loop runs on `fast`. Passed tests have no names in the logs, so the
  failed ones go last.
- **vague-request:** each model's latest two complete task-loop runs (`VAGUE_RUNS`); in a round
  without any, its single sessions. All the scores are in the scoreboard.
- **compression:** Qwen3.8 27B is the full-precision model Bonsai is compressed from. Its runs are
  in the cloud (`cloud-qwen3.8-27b-kilo`), in one session, with Kilo instead of Pi. Next
  to it only the sessions with the most context a model ran, as the cloud model had all it needed.
- **one-session-or-loop:** per model and problem the single session that passed the most tests
  (the fastest of them if several did), with 48K or more; the context is in the tooltip.
  Next to it the best task-loop run, picked the same way, and only where the model has a
  single session. Only scores below full are written out. Problems that most models ran in
  one session come first. "As long as" is the average over the model's own pairs where both runs
  finished, so it compares the two modes, not the models.
- **where-time-goes, hundred-tokens:** a run's output is split by the length of its text:
  thinking, messages, and what went into tool calls. run.json's `reasoning_share` leaves the
  tool calls out, so it makes the thinking look bigger than it was.
- **time-by-phase:** the model's seconds in task-loop runs, from server.log. The phases are read
  from the logs (`phase_rows` in extract.py: the first edit, the plan's verify command passing, the
  checkpoint), so a single session can be misjudged. Tools are left out; they take almost no time.
- **before-first-change:** runs on `fast` that changed something, for jobs all models have
  one of. An edit is a call of the edit or write tool, or a shell command that writes a
  file of the project (`is_edit` in extract.py); some edits by a script are missed. A job with
  several runs counts with their median.
- **tools:** bash calls are split by the programs they ran (`commands` in steps.csv); a call
  running several counts for each. Each model's bar names as many programs as
  fit, in one order for all, and "other" is the rest; on a phone this chart is hidden. Scripts inside a command, such as here-documents, aren't programs.
- **thinking-out-loud:** every run of the round. The words are `WORDS` in extract.py, without
  those that came up fewer than 10 times in all; the quotes are picked by hand from the
  logs, word for word.
- **context-use, test-runs:** each model's latest complete run of the round's long job on
  `fast`; a model without one isn't shown. The upper line is a session's limit, 6K
  before the 48K window is full (42K on this axis, where 1K is 1,024 tokens). The dashed line and
  the markers sit where bonsai sends its message, at 80% of the limit.
  A task's label is left out where the next one is too close. `STUCK` in the code
  says what a run was stuck on; read its log before adding one.
- **sessions:** per model the slowest run of the long job that passed every hidden test.
- **memory:** `fast` and `long` of each model on a 16 GB track.
- **settings:** means over every benchmark of a setting. `QWEN4_LAYERS` is what the fast profile uses.
- **reference-job:** the JSON Pointer job in the task loop, for Bonsai and Qwen 35B only up to
  17 December (`STORY_ENDS`), before the repeats. With Glimmer it goes on to the latest run.
  Runs that failed more than 5 hidden tests, or whose tests crashed, are left out as broken.
- **speed-and-tokens:** the same job and rule, later runs too. Here and in reference-job the models'
  names stand at their dots; if one has no free place, the legend is back (`name_dots`).
- **speed-over-time, calendar, energy:** everything the chosen models ever ran on the Mac, the
  older setups too. Energy counts runs since power logging began (17 December) as measured and
  fills in older ones, and benchmarks, from each model's measured average draw. A run past
  midnight counts for both days.
- **An interrupted run that went on later:** the calendar and the energy have the hours it was at work,
  and in the figures of single runs the pause is left out.

## The write-up

The page is built from `docs/blog/post.md` on every push to main (the Pages workflow runs
`tools/gendocs.py`, which calls `tools/blog.py`). The comment under its title names the models
its figures compare: `models: bonsai, qwen-35b`. `docs/blog/figures/` keeps the post's own
copies, so new runs and models change the post only when someone draws them again:

```sh
python3 tools/blog.py --figures     # draw the post's figures from evals/, preview in build/blog/
```

The post quotes numbers that come from the figures. After drawing them again, check
these against them, and keep the post about as long as it is (it grows by replacing
sentences, not by adding paragraphs). For the figures that aren't in the post, look at
`figures.py --models bonsai,qwen-35b`.

- reference-job: "almost 14 hours", "about an hour and a half", "a bit less than one", "a little over 4
  hours", and the tokens of the first run and a recent one (184,000 and 45,000, `runs.csv`).
- speed-over-time: tokens per second (5, about 8, 13) and "about 17 tokens per second to Bonsai's 13".
- calendar: the machine-hours in its subtitle ("286 hours of test runs").
- speed-or-tokens: Qwen 35B "1.1 to 2.8 times faster".
- one-session-or-loop: "up to six times faster", the single sessions' scores.
- context-use: how many tasks each model planned and how often it filled its context. The 68 minutes on
  one failing test in the same run are in test-runs.
- vague-request: which checks no run passed, and which only Qwen 35B did.
- energy: the total kWh.
- scoreboard: the scores quoted for the refactoring and the SQL reports.
- thinking-out-loud: "wait" "about once every 200 to 250 words".
- `sessions.csv`: the sessions Bonsai was asked to wrap up (46), those that finished their
  task (28); the two that saved a checkpoint are counted from the logs.
