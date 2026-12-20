<p align="center">
  <img src="docs/images/logo.svg" alt="bonsai: a 27B coding agent on a 16 GB Mac" width="560">
</p>

<h1 align="center">bonsai-mac</h1>
<p align="center">A local coding agent on a 16 GB Mac: Ternary Bonsai 2.5 27B on llama.cpp,
driven by Pi or Kilo, with memory-safe profiles and a runner for long tasks.</p>

> [!WARNING]
> **AI-generated project.** Almost all code and docs were written by AI coding
> agents, steered and tested by a human who did not review every line. It lets an
> AI agent change files on your computer without asking. Read the
> [security model](https://tchekov.github.io/bonsai-mac/security.html) before
> long runs, and use it at your own risk.

**bonsai-mac** runs [Ternary Bonsai 2.5 27B](https://huggingface.co/prism-ml/Ternary-Bonsai-2.5-27B-GGUF),
a 27B model trained to 2 bits, on an Apple Silicon Mac with 16 GB of memory, and drives it with a
coding agent. Nothing leaves your machine. The command is `bonsai`.

## What it does

- **A 27B model in 16 GB.** The model file is 6.0 GB (PrismML's PTQ1_0 packing). Four profiles,
  from 48K to 192K of context, were measured on a 16 GB M1 Pro to fit next to macOS.
- **Long tasks that don't overflow.** `bonsai task` plans a goal as small tasks and gives each one
  a fresh session. The plan lives in files, so you can stop at any time and resume later.
- **Steer and watch from any terminal.** `bonsai steer "the tests are in tests/"` reaches the agent
  after its current tool call; `bonsai watch` follows the run.
- **Your choice of agent.** [Pi](https://pi.dev) (recommended) or [Kilo](https://kilo.ai).
- **Fenced in.** An agent that acts without asking runs only in a sandbox: writes stay in the
  project, and the network is closed except for the local model.
- **Other local models.** Qwen4 35B-A3B decodes about twice as fast (`bonsai model qwen4`);
  Muse Glimmer 1.5 30B is a trial.
- **Measures itself.** `bonsai bench` measures each profile on your Mac; `bonsai eval` runs real
  problems unattended and scores them with hidden tests.

## Get started

You need an Apple Silicon Mac with 16 GB or more, [Homebrew](https://brew.sh) and about 8 GB of
free disk space.

```sh
brew install uv
uv tool install git+https://github.com/tchekov/bonsai-mac
bonsai setup
```

`bonsai setup` asks before it changes anything and is safe to rerun. It installs llama-swap and
PrismML's build of llama.cpp, downloads the model from a pinned commit and checks its SHA-256, and
installs the agent you choose. Models go to `~/.local/share/bonsai/models`, or to the folder
`--model-dir` names; a file that is already there is checked, not downloaded again. Then, in a
project:

```sh
bonsai code                    # the agent on the local model, for quick changes
bonsai task "Add JSON Pointer (RFC 6901) get/set to parson.c with tests; make test must pass"
```

## A long task

<img src="docs/images/task.svg" alt="Example bonsai task output: one session finishes T2 and the next starts T3" width="820">

The first session (T0) splits the goal into small tasks, each with its own check. Every later
session does one task and ends; the next one starts fresh and reads the plan from `.bonsai/`. When
a session's context is nearly full, bonsai ends it, and the next one continues from the task's
newest checkpoint. The output shows the model's thinking (`∴`), its tool calls (`│`) and a summary
of each session, and at the end a table of all of them. The
[user guide](https://tchekov.github.io/bonsai-mac/guide.html#tasks) explains the output, the
limits and when a run stops.

<img src="docs/images/task-end.svg" alt="The end of a bonsai task run: a table of its sessions, trends per session, and the plan-complete summary" width="820">

<sub>An illustrative run: the numbers resemble overnight runs of the parson-json-pointer eval, and
every line is bonsai's own output.</sub>

## Why it works this way

- **Fresh sessions, never compaction.** A summary written by a 2-bit model is lossy and slow, while
  a plan in files is exact. bonsai ends a session before the agent would compact, and the next one
  resumes from the checkpoint the agent wrote with `bonsai checkpoint`.
- **Plans sized to the goal.** The model reads about 55 tokens per second and writes 10 to 15. A
  task worth one session (10 to 40 minutes, one check) fits the window and fails cheaply: one
  function with tests is 2 to 4 tasks, not 10.
- **Pi by default.** Pi's prompt is about 4K tokens and Kilo's about 15K, which leaves about 39K
  and 24K of a 48K window for the work. In the `harness-16g` eval Pi passed every hidden test in 3
  of 3 runs and Kilo in 1 of 2, in overlapping times.
- **Speed over window for tasks.** With Pi, `bonsai task` runs on `fast`: 48K on an f16 cache,
  which decodes 1.5 to 2 times as fast as the 4-bit cache at the depths sessions reach, and wires
  about 11.7 GB. A 64K window took 4.3 hours on a job that 48K did in 1.7.
- **One model in memory at a time.** [llama-swap](https://github.com/mostlygeek/llama-swap) loads
  the profile a request asks for (about 6 seconds) and unloads it when idle. Model memory is wired,
  so macOS can't swap it out, and two profiles wouldn't fit.

The numbers behind each choice are in [measurements](docs/measurements.md).

## What the model can do

Every problem below ran unattended with `bonsai task` on `fast` on one 16 GB M1 Pro, scored by
checks the agent never saw (December 2026; most cells are one run, so read them as examples, not
rates; [details](evals/capabilities.md)).

| problem | Bonsai 2.5 27B | Qwen4 35B-A3B |
|---|---|---|
| C: one function (parson-array-find) | 15/15, 0.5 h | 15/15, 0.3 h |
| C: JSON Pointer, RFC 6901 (parson-json-pointer) | 43/44, 1.4 h | 43/44, 0.9 h |
| C: JSON Patch, RFC 6902 (parson-json-patch) | 124/124, 6.5 h | 123-124/124, 1.8-5.7 h (4 runs) |
| Python: a module redesigned as a package (orderdesk-refactor) | 71/71, 2.8 h | 53-71/71, 1.7-2.7 h (3 runs) |
| SQL: twelve reports and a migration (sqlite-reports) | 30/32, 2.6 h | 32/32, 1.1-1.7 h (3 runs) |
| HTML, CSS, JS: an accessible form (signup-a11y) | 35/35, 2.6 h | 35/35, 1.6 h |
| writing tests that catch bugs (semver-tests) | 47/50, 2.4 h | 48/50, 2.1 h |
| data analysis and a report (sales-report) | 25/25, 2.0-2.4 h (2 runs) | 25/25, 1.1 h |
| a vague request (ledger-import-vague) | 13/20, 1.2 h | 17/20, 0.9 h |

- **Both reached a full or near-full score on every precise spec**, at least once. Most misses
  were a misread detail, such as a column name or an error message.
- **Qwen4 is faster, not better at the work.** It decodes at about 21 tokens per second against
  Bonsai's 11 to 14. In one session without a plan, Qwen4 passed sqlite-reports and
  semver-tests; Bonsai filled its 48K context first and scored 0/32 and 24/50.
- **Vague requests are the weak spot.** Neither did everything a user would expect without being
  told: bad rows, a second import, tests, the README.
- **The full-precision model is much faster.** Qwen3.8 27B, the model Bonsai 2.5 is compressed
  from, did the three parson problems in the cloud in one session each (15/15, 44/44, 124/124, 3 to
  20 minutes). Bonsai reached the same scores in hours.

## Tips and tricks

- **Reboot before a long run and close other apps.** Model memory can't be swapped: past about
  13.8 GB wired, macOS stalls or panics instead of slowing down. Swap and compressed memory carry
  over between runs, so judge a profile only from a fresh boot.
- **Browser open? Use `lite`.** It has `fast`'s 48K window on a q4_0 cache and wires about 9.6 GB,
  2 GB less, but decodes more slowly as the context fills (7 tokens per second at 30K).
- **Keep the desktop still.** The moving wallpaper and the Aerial screen saver decode video and
  held 4.5 to 4.9 GB before the two runs that went past 14 GB wired. Choose a still wallpaper, or
  keep the terminal in fullscreen. bonsai warns when the wallpaper holds 0.5 GB or more.
- **Stay with `lite`, `fast` and `long` on 16 GB.** `max` (192K) fits, but decodes at 2 tokens per
  second when full. `long` (128K) slows down as it fills too: 4.6 tokens per second at 60K.
- **A sluggish Mac between runs: `bonsai stop`.** It frees the model server's memory, once 8.3 GB
  of compressed memory and swap.
- **Lid open, charger in.** bonsai keeps the Mac awake, but closing the lid still sleeps it. Don't
  run another app with a model loaded next to bonsai: two copies don't fit.
- **One run is one sample.** Identical runs have differed by two hours and 35K output tokens.
  Compare tests passed and tokens more than wall time, and repeat before trusting a difference.
- **Qwen4 for speed.** `bonsai setup --model qwen4` downloads it (23.4 GB, half of it a table that
  stays on the SSD) and makes it the model; `bonsai model bonsai` goes back, and `-m qwen4` uses it
  for one command.

## Commands

<img src="docs/images/help.svg" alt="bonsai's overview of its commands" width="720">

| command | what it does |
|---|---|
| `bonsai setup` | install the runtime, the model and an agent |
| `bonsai code [dir]` | open the agent on the local model (`-p fast`, `--harness kilo`) |
| `bonsai task ["goal"]` | plan a big job and work through it; without a goal: resume |
| `bonsai steer "…"` | tell the working agent something, without stopping it |
| `bonsai watch` · `status` | follow the running task · the server, memory and the task here |
| `bonsai model [name]` | list the models, or choose the one bonsai runs; `-m` for one command |
| `bonsai profile` · `bench` | the profiles with memory and speed, `profile add` for your own · measure them on your Mac |
| `bonsai eval list` · `run` · `report` · `share` | problems and suites · run them unattended · their report · send results as a pull request ([evals/](evals/README.md)) |
| `bonsai start` · `stop` | start the model server (`code` and `task` do it themselves) · free its memory |

Every command has `--help`, and `bonsai --help` lists the rest.

## Contribute

Results from other Macs help most: every number here so far comes from one 16 GB M1 Pro. The
[runs summary](evals/runs/README.md) shows what exists, by machine.

1. **Run the first suite.** In a clone (`git clone https://github.com/tchekov/bonsai-mac`),
   install from it (`uv tool install --editable . --force`) and run `bonsai eval run 16g-defaults`:
   one night of the defaults, comparable across Macs.
2. **Make suites for your Mac.** With 24 or 32 GB, larger windows and f16 caches fit. Add profiles
   with `bonsai profile add` (or `profile` lines in a suite), benchmark them, and copy a suite to
   your size, say `16g-defaults.txt` to `32g-defaults.txt`. [evals/README.md](evals/README.md)
   explains how, to you or your coding agent.
3. **Analyse and share.** `bonsai eval report <suite>` writes a pass's report, `bonsai eval
   analyze <run> -m <model>` has a stronger model interpret a run, and `bonsai eval share` checks
   your runs for personal details and keys and opens a pull request.

New eval problems (`bonsai eval new`, then [Adding a problem](evals/README.md#adding-a-problem)),
harness support, fixes, docs, and reports of what worked or broke on your Mac are welcome too.

## Learn more

- [User guide](https://tchekov.github.io/bonsai-mac/guide.html): long tasks, models and profiles,
  harnesses, configuration, security in short, troubleshooting, uninstalling.
- [Security model](https://tchekov.github.io/bonsai-mac/security.html): what the agent can reach,
  and which code stops it.
- [How it works](https://tchekov.github.io/bonsai-mac/): architecture, a guided task run, the
  reference. Build it locally with `python3 tools/gendocs.py`.
- [Measurements](docs/measurements.md), [what the model can do](evals/capabilities.md) and the
  [changelog](CHANGELOG.md).

Tests need only the standard library: `python3 -m unittest discover -s tests`.

## License

MIT. The model is made by [Prism ML](https://huggingface.co/prism-ml); this independent project only
downloads and runs it, and is not affiliated with Prism ML, Pi, Kilo or Apple. The bundled
`chat_template.jinja` comes from the model repository, with one change: it maps `high` reasoning
effort to `xhigh`.
