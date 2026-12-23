<p align="center">
  <img src="docs/images/logo.svg" alt="bonsai: a 27B coding agent on a 16 GB Mac" width="560">
</p>

<h1 align="center">bonsai-mac</h1>
<p align="center">A local coding agent for a 16 GB Mac: Ternary Bonsai 2.5 27B on llama.cpp,
driven by Pi, with memory-safe profiles and a runner for long tasks.</p>

> [!WARNING]
> **AI-generated project.** AI coding agents wrote almost all of the code and docs. A human
> steered and tested them, but did not review every line. bonsai lets an AI agent change files
> on your computer without asking, so read the
> [security model](https://tchekov.github.io/bonsai-mac/security.html) before long runs, and use
> it at your own risk.

**bonsai-mac** runs [Ternary Bonsai 2.5 27B](https://huggingface.co/prism-ml/Ternary-Bonsai-2.5-27B-GGUF),
a 27B model trained to 2 bits, as a coding agent on an Apple Silicon Mac with 16 GB of memory.
With a local model, everything stays on your machine. The command is `bonsai`.

## What it does

- **A 27B model in 16 GB.** The model file is 6.0 GB (PrismML's PTQ1_0 format). Four profiles,
  with 48K to 192K of context, were measured on a 16 GB M1 Pro to fit alongside macOS.
- **Long tasks without running out of context.** `bonsai task` breaks a goal into small tasks and
  gives each one a fresh session. The plan is kept in files, so you can stop at any point and
  pick up later.
- **Steer and watch from any terminal.** `bonsai steer "the tests are in tests/"` reaches the
  agent after its current tool call, and `bonsai watch` follows the run.
- **A small agent.** [Pi](https://pi.dev)'s prompt is about 4K tokens, which leaves most of the
  window for the work.
- **Sandboxed.** When the agent works without asking, it runs in a sandbox: it can write only
  inside the project, and the only thing it can reach on the network is the model.
- **Other local models.** Qwen4 35B-A3B decodes about twice as fast (`bonsai model qwen-35b`), and
  Muse Glimmer 1.5 30B is available as a trial.
- **Cloud models too.** `-m qwen/qwen3.8-27b` runs the same agent, sandbox and task loop on a
  model from [OpenRouter](https://openrouter.ai) or another OpenAI-compatible service. Your
  prompts and code then go to that service, and it costs money.
- **Built-in benchmarks and evals.** `bonsai bench` measures each profile on your Mac, and
  `bonsai eval` runs real coding problems unattended and scores them with hidden tests.

## Get started

You need an Apple Silicon Mac with at least 16 GB of memory, [Homebrew](https://brew.sh) and
about 8 GB of free disk space.

```sh
brew install uv
uv tool install git+https://github.com/tchekov/bonsai-mac
bonsai setup
```

`bonsai setup` asks before it changes anything and is safe to run again. It installs llama-swap
and PrismML's build of llama.cpp, downloads the model from a pinned commit, verifies its SHA-256,
and installs Pi. Models are stored in `~/.local/share/bonsai/models`, or wherever
`--model-dir` points; a model that is already there is verified instead of downloaded again.

Then, in a project:

```sh
bonsai code                    # the agent on the local model, for quick changes
bonsai task "Add JSON Pointer (RFC 6901) get/set to parson.c with tests; make test must pass"
```

## A long task

<img src="docs/images/task.svg" alt="Example bonsai task output: one session finishes T2 and the next starts T3" width="820">

The first session (T0) breaks the goal into small tasks, each with its own check. Every session
after that does one task and exits, and the next one starts fresh by reading the plan from
`.bonsai/`. If a session's context is nearly full, bonsai ends it, and the next session picks up
from the task's latest checkpoint. The output shows the model's thinking (`∴`), its tool calls
(`│`) and a summary of each session, and ends with a table of all sessions. The
[user guide](https://tchekov.github.io/bonsai-mac/guide.html#tasks) explains the output, the
limits and when a run stops.

<img src="docs/images/task-end.svg" alt="The end of a bonsai task run: a table of its sessions, trends per session, and the plan-complete summary" width="820">

<sub>An illustrative run: the numbers are close to those of overnight runs of the
parson-json-pointer eval, and bonsai's own code prints every line.</sub>

## Why it works this way

- **Fresh sessions instead of compaction.** A summary written by a 2-bit model loses detail and
  takes a long time to write, while a plan in files stays exact. bonsai ends a session before the
  agent would compact its context, and the next session resumes from the checkpoint the agent
  saved with `bonsai checkpoint`.
- **Tasks sized to one session.** The model reads about 55 tokens per second and writes 10 to
  15. A task that takes one session (10 to 40 minutes, with one check) fits the context window
  and is cheap to redo if it fails. One function with tests should be 2 to 4 tasks, not 10.
- **Pi as the agent.** bonsai began on Kilo, whose prompt is about 15K tokens against Pi's 4K:
  roughly 24K of a 48K window left for the work instead of 39K. In the `harness-16g` eval, Pi
  passed every hidden test in 3 of 3 runs and Kilo in 1 of 2, with overlapping run times.
- **Speed over a bigger window.** `bonsai task` uses the `fast` profile: a 48K window
  with an f16 cache, which wires about 11.7 GB and decodes 1.5 to 2 times as fast as a 4-bit cache
  at the depths sessions reach. A 64K window took 4.3 hours on a job that 48K finished in 1.7.
- **One model in memory at a time.** [llama-swap](https://github.com/mostlygeek/llama-swap) loads
  the profile a request asks for (in about 6 seconds) and unloads it when idle. Model memory is
  wired, so macOS can't swap it out, and two profiles wouldn't fit.

The numbers behind each choice are in [measurements](docs/measurements.md).

## What the model can do

Each problem below ran unattended with `bonsai task` on the `fast` profile on a 16 GB M1 Pro,
and was scored by tests the agent never saw. The runs are from December 2026, and most cells
are a single run, so treat them as examples rather than success rates
([details](evals/capabilities.md)).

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

- **Both models reached a full or near-full score on every precise spec**, at least once. Most
  misses came from a misread detail, such as a column name or an error message.
- **Qwen 35B is faster, not better at the work.** It decodes at about 21 tokens per second, against
  11 to 14 for Bonsai. In a single session without a plan, Qwen 35B passed sqlite-reports and
  semver-tests, while Bonsai filled its 48K context first and scored 0/32 and 24/50.
- **Vague requests are the weak spot.** Neither model did everything a user would expect without
  being told: handling bad rows and a second import, writing tests, updating the README.
- **The full-precision model is much faster.** Qwen3.8 27B, the model Bonsai 2.5 is compressed
  from, solved the three parson problems in the cloud in one session each (15/15, 44/44, 124/124)
  in 3 to 20 minutes. Bonsai needed hours for similar scores.

## Tips and tricks

- **Reboot before a long run, and close other apps.** Model memory can't be swapped out: past
  about 13.8 GB wired, macOS stalls or panics instead of slowing down. Swap and compressed memory
  carry over from earlier runs, so only judge a profile after a fresh boot.
- **Browser open? Use `lite`.** It has the same 48K window as `fast` on a q4_0 cache and wires
  about 9.6 GB, 2 GB less, but slows down more as the context fills (7 tokens per second at 30K).
- **Use a still wallpaper.** Moving wallpapers and the Aerial screen saver decode video, and they
  held 4.5 to 4.9 GB before the two runs that went past 14 GB wired. Pick a still wallpaper or
  keep the terminal in full screen. bonsai warns when the wallpaper uses 0.5 GB or more.
- **On 16 GB, stick to `lite`, `fast` and `long`.** `max` (192K) fits, but decodes at 2 tokens per
  second once full. `long` (128K) also slows down as it fills: 4.6 tokens per second at 60K.
- **Mac sluggish between runs? Run `bonsai stop`.** It frees the model server's memory, which
  once came to 8.3 GB of compressed memory and swap.
- **Keep the lid open and the charger in.** bonsai keeps the Mac awake, but closing the lid still
  puts it to sleep. Don't run another app with a model loaded alongside bonsai: two models won't
  fit.
- **One run is one sample.** Identical runs have differed by two hours and 35K output tokens.
  Compare tests passed and tokens rather than wall time, and repeat a run before trusting a
  difference.
- **Qwen 35B for speed.** `bonsai setup --model qwen-35b` downloads it (23.4 GB, half of it a table
  that stays on the SSD) and makes it the default. `bonsai model bonsai` switches back, and
  `-m qwen-35b` uses it for a single command.

## Cloud models

```sh
bonsai cloud --key                    # save your OpenRouter key; give the key a spending limit
bonsai cloud qwen/qwen3.8-27b         # its window and price, and who serves it
bonsai code -m qwen/qwen3.8-27b       # or bonsai task, or bonsai eval run
```

`bonsai cloud --url https://…/v1` switches to another service, or to a server of your own. The
agent never sees your key. The [user guide](https://tchekov.github.io/bonsai-mac/guide.html#cloud)
has the details.

## Commands

<img src="docs/images/help.svg" alt="bonsai's overview of its commands" width="720">

| command | what it does |
|---|---|
| `bonsai setup` | install the runtime, the model and Pi |
| `bonsai code [dir]` | open the agent (`-p fast`, `-m qwen-35b`) |
| `bonsai task ["goal"]` | plan a big job and work through it; with no goal, resume |
| `bonsai steer "…"` | tell the working agent something without stopping it |
| `bonsai watch` · `status` | follow the running task · show the server, memory and the task in this folder |
| `bonsai model [name]` | list the models or pick the one bonsai uses; `-m` for a single command |
| `bonsai cloud [model]` | save the key for cloud models, or show what one costs |
| `bonsai profile` · `bench` | list the profiles with their memory and speed (`profile add` for your own) · measure them on your Mac |
| `bonsai eval list` · `run` · `report` · `share` | list problems and suites · run them unattended · write a report · share results as a pull request ([evals/](evals/README.md)) |
| `bonsai start` · `stop` | start the model server (`code` and `task` do this themselves) · free its memory |

Every command has `--help`, and `bonsai --help` also lists the ones not shown here.

## Contribute

Results from other Macs help the most: so far, every number here comes from one 16 GB M1 Pro.
The [runs summary](evals/runs/README.md) shows what exists for each machine, and
[an older one](evals/runs/legacy/README.md) the runs on earlier versions of the problems.

1. **Run the first suite.** Clone the repo (`git clone https://github.com/tchekov/bonsai-mac`),
   install from the clone (`uv tool install --editable . --force`) and run
   `bonsai eval run 16g-probes`: a few hours, comparable across Macs.
2. **Make suites for your Mac.** With 24 or 32 GB, larger windows and f16 caches fit. Add
   profiles with `bonsai profile add` (or `profile` lines in a suite), benchmark them, and copy a
   suite for your memory size, for example `16g-probes.txt` to `32g-probes.txt`.
   [evals/README.md](evals/README.md) explains how, for you or your coding agent.
3. **Report and share.** `bonsai eval report <suite>` writes a pass's report, and
   `bonsai eval share` checks your runs for personal details and keys, then opens a pull request.

New eval problems (`bonsai eval new`, then [Adding a problem](evals/README.md#adding-a-problem)),
fixes, docs, and reports of what worked or broke on your Mac are
welcome too.

## Learn more

- [User guide](https://tchekov.github.io/bonsai-mac/guide.html): long tasks, models and profiles,
  cloud models, configuration, security, troubleshooting and uninstalling.
- [Security model](https://tchekov.github.io/bonsai-mac/security.html): what the agent can reach,
  and which code stops it.
- [How it works](https://tchekov.github.io/bonsai-mac/): the architecture, a guided task run and
  the reference. Build it locally with `python3 tools/gendocs.py`.
- [Measurements](docs/measurements.md), [what the model can do](evals/capabilities.md) and the
  [changelog](CHANGELOG.md).

The tests need only the standard library: `python3 -m unittest discover -s tests`.

## License

MIT. The model is made by [Prism ML](https://huggingface.co/prism-ml). This independent project
only downloads and runs it, and is not affiliated with Prism ML, Pi, OpenRouter or Apple. The bundled
`chat_template.jinja` comes from the model's repository with one change: it maps `high`
reasoning effort to `xhigh`.
