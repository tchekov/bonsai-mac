# Figures

Figures of the evals, drawn from the runs and benchmarks in `evals/`, for one model or several.

```sh
python3 tools/figures/figures.py
```

This reads the runs (about 10 seconds) and draws the current round of evals into
`build/figures/site/index.html`, and each earlier one into a folder with its name next to it.

| option | |
|---|---|
| `--models bonsai,qwen-35b` | only these models, in this order |
| `--round v2` | with this round as the current one, also before it is published |
| `--until 2026-12-23` | without the runs that started after this day |
| `--no-extract` | draw again from the same tables |

`python3 tools/figures/extract.py` writes only the tables, to `build/figures/data/*.csv`.

`extract.py` flattens every run (the older ones in `legacy/` too) and benchmark into tables keyed by run id:
`runs.csv` (setup, status, score, metrics, what came before the first edit), `sessions.csv`,
`steps.csv` (one row per model step), `benches.csv`, `tasks.csv` (the tasks T0 planned), `calls.csv` (one row per tool
call and what it was for), `tests.csv` (every time the model ran the project's own tests),
`milestones.csv` (when a run reached each milestone or level),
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
`SECTIONS` (about one round) and `PROJECT` (the Mac and the project, on the main page only). `d` holds
the tables, the chosen models and the round. A figure that has nothing to show for these models or
this round returns "" and is left out. Add a heading inside a section before adding another section.

## Versions, copies and replacements

A figure is a question, such as "how did the sessions end?". It has one function, one name and one
number, and it can be drawn from several sets of data:

| where | which data | when it changes |
|---|---|---|
| `/figures/` | the current round (`ROUND`), and everything about the Mac and the project | with every push |
| `/figures/NAME/` | each earlier round | with the code |
| the write-up | what the comment at the top of post.md says: `models`, `round` and `until` | with the code, through `blog.py --figures` |

Older versions of a figure are in git, never in the repository under another name. What to do when:

- **The same question, drawn better** (a fix, new colours, another chart type): change the function.
  Then run `python3 tools/blog.py --figures`. It draws the post's copies again and says for each
  whether only its look changed or also its numbers. As long as a copy is outdated,
  `tests/test_docs.py` fails.
- **New data for the same question:** nothing to do. A new round gets a page, and the post stays as it
  is, because no run after `until` gets into it. To move the post to newer data, change `round` or
  `until`, and check its text against the list at the end of this page.
- **A new question:** a new function with a new name and the next number in `NUMBERS`.
- **Two figures for one question:** keep the better one and delete the other's function. Its number
  goes to `RETIRED`, with its name and the figure that replaces it, and isn't used again. Links to the old
  name then lead to the replacement. If the post still shows the old one, `blog.py` stops and names the
  replacement.

Figures go by name: `figures/#scoreboard` links to one, and `[Figure scoreboard: …]` places it in the
post. A figure has the same name and number on every page, so `figures/v1/#scoreboard` is the first
round's once a later one is current. A link to a figure that only another round has leads there. The
faint number in a figure's corner is an id to talk about it, not a position; with two rounds, say which one.

## A new model, a new round

- **A model** is one line in `MODELS`: id, short name, full name, colour and the files (quants) its runs in the
  rounds used. `SPARE` in draw.py is a colour for the next one. Until it has a line, its runs
  aren't drawn, and figures.py says so. Three more places are picked by hand and are
  optional: `MEMORY` and `SPEED_BENCHES` (its benchmarks), and its quotes in `ROUNDS`.
- **A round** is an entry in `ROUNDS`: a title, the suites whose runs are compared, their problems in
  the figures' order, the job whose single runs are shown, and quotes. `v1` is December 2026, `v2` the
  problems v2.0. Repeats of the same problems are one more suite in their round. A new round is for
  problems that changed so much that old and new scores don't belong in one table. `ROUND` is the one on
  the main page, and rounds after it aren't published. It stays `v1` until the problems v2.1 have run: `v2` is
  unfinished, and only `--round v2` draws it.
- **A run that a bug in bonsai ended** goes to `SPOILED` with the reason. No comparison has it, and the
  scoreboard shows "bug" until the model has another run of that job. A run that failed through the
  model's own doing stays in. So far there are two, both in `v2`.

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

- **A round's runs** are all runs of its suites by the chosen models that ended (finished, at the time
  limit, stopped or failed), on the files in `MODELS`, without those in `SPOILED`. The `lite` profile is left out where jobs are compared.
- **which-model:** per pair of models, the jobs both ran on `fast`; the task loop and one
  session count apart. A model is ahead only if each of its runs beats every run of the other.
  Most jobs ran once, so a win can be luck. Tests compare the share that passed. Time leaves
  out runs that ran out of context, as those stop early.
- **scoreboard:** every run of a cell: the range of scores and the geometric mean of the time,
  the colour by the mean score. A session with more than 48K says so; where a model ran
  both, the cell is split. "full" marks a run that stopped at a full context, "limit" one that the
  time limit ended.
- **milestones:** task-loop runs of jobs with milestones or levels. Only those that still worked at the
  end count, at the time they were first reached, which is known to 10 to 20 minutes. The upper plot
  and the big numbers are over the jobs that all models have a run of; a job with several runs counts
  with their average. The big numbers use the whole time of the runs, also what came after the last
  milestone. The upper plot at 3 hours is what a time limit of 3 hours per job would have shown.
- **time-and-tokens:** only problems at least two of the models ran in that mode, the longest
  last. The averages are over finished runs on `fast`.
- **speed-or-tokens:** the other models against the first one in `--models`. Finished runs on
  `fast` only, the largest gain first. A model's average is over all jobs it shares with the first.
- **hidden-tests:** task-loop runs on `fast` of jobs that hidden tests score; the others are in milestones. Passed tests have no names in the logs, so the
  failed ones go last.
- **vague-request:** each model's latest two complete task-loop runs (`VAGUE_RUNS`); in a round
  without any, its single sessions, also those that filled their context. All the scores are in the scoreboard.
- **compression:** Qwen3.8 27B is the full-precision model Bonsai is compressed from. Its runs are
  in the cloud (`cloud-qwen3.8-27b-kilo`), in one session, with Kilo instead of Pi. Next
  to it only the sessions with the most context a model ran, as the cloud model had all it needed.
- **one-session-or-loop:** per model and problem the single session that passed the most tests
  (the fastest of them if several did), with 48K or more; the context is in the tooltip.
  Next to it the best task-loop run, picked the same way, and only where the model has a
  single session. Only scores below full are written out. Problems that most models ran in
  one session come first. "As long as" is the average over the model's own pairs where both runs
  finished, so it compares the two modes, not the models.
- **session-ends:** the sessions of task-loop runs on `fast`, from `iterations.jsonl`. "One output too
  large" is a request that the model server refused. In `v2`, 18 of the 19 had printed a compiled program.
- **plans:** all tasks at the end of a run, also those added on the way, without T0.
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
  round's logs, word for word.
- **context-use, test-runs:** each model's latest run of the round's long job on `fast` that finished or
  used all its time; a model without one isn't shown. test-runs needs a job whose tests run as a whole
  (`one_test_run`). The upper line is a session's limit, 6K
  before the 48K window is full (42K on this axis, where 1K is 1,024 tokens). The dashed line and
  the markers sit where bonsai sends its message, at 80% of the limit.
  A task's label is left out where the next one is too close. `STUCK` in the code
  says what a run was stuck on; read its log before adding one.
- **sessions:** per model the slowest run of the long job that passed every hidden test.
- **memory:** `fast` and `long` of each model on a 16 GB track. The dashed line is where
  `MemoryGuard` (rules.py) ends a session.
- **settings:** means over every benchmark of a setting. `QWEN4_LAYERS` is what the fast profile used until 0.9; since then it has none, on a q4_0 cache.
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
`tools/gendocs.py`, which calls `tools/blog.py`). The comment under its title says which data its
figures show: `models: bonsai, qwen-35b | round: v1 | until: 2026-12-23`. `docs/blog/figures/` has the
post's own copies. This draws them again after a change to the code here:

```sh
python3 tools/blog.py --figures
```

The preview is in `build/blog/`.

The post quotes numbers that come from the figures. When `blog.py --figures` says that numbers changed, check
these against them, and keep the post about as long as it is (it grows by replacing
sentences, not by adding paragraphs). For the figures that aren't in the post, look at
the page of `figures.py --models bonsai,qwen-35b --until 2026-12-23`.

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
