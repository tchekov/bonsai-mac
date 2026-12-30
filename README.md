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

<img src="docs/images/run.svg" alt="A recorded bonsai task run, sped up: the goal, six sessions of thoughts, edits and test runs, and at the end a table of the sessions, their trends and the plan-complete summary" width="760">

<sub>A recorded run on a 16 GB M1 Pro, sped up: the clock in the corner shows the real time. The docs
[follow it step by step](https://tchekov.github.io/bonsai-mac/tour-task.html).</sub>

## What it does

- **A 27B model in 16 GB.** The file is 6.0 GB. Four profiles, from 48K to 192K of context, were
  measured on a 16 GB M1 Pro and fit next to macOS.
- **Jobs that take hours.** `bonsai task` splits a goal into small tasks and gives each one a fresh
  session. The plan is kept in files, so you can stop at any time and go on later.
- **You can watch and talk to it.** `bonsai watch` follows a run from another terminal, and
  `bonsai steer "the tests are in tests/"` tells the agent something without stopping it.
- **In a sandbox.** The agent works without asking, but it can write only in your project, and the
  only thing it can reach on the network is the model.
- **Other models.** Qwen4 35B-A3B is about twice as fast (`bonsai model qwen-35b`), Muse Glimmer 1.5
  30B is a trial, and `-m qwen/qwen3.8-27b` runs a model in the cloud. That one costs money, and your
  prompts and code leave your Mac.
- **Tested with real jobs.** `bonsai eval`, in a clone of this repository, lets the agent work alone
  and scores the result with tests it never saw. `bonsai bench` measures speed and memory.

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
bonsai code
bonsai task "Add JSON Pointer (RFC 6901) get/set to parson.c with tests; make test must pass"
```

The first opens the agent on the local model, for quick changes. The second works through a bigger
job on its own.

## A long task

The first session (T0) breaks the goal into small tasks, each with its own check. Every session
after that does one task and exits, and the next one starts fresh with what it needs from the plan
in `.bonsai/`. If a session's context is nearly full, bonsai ends it, and the next session picks up
from the task's latest checkpoint.

<img src="docs/images/view.svg" alt="The live view of bonsai task: three tasks done with their times, the fourth at work, two to come, how full the context is, and the agent's last steps" width="720">

While it runs, you see how far the plan is, how full the context is and what the agent does right
now. `bonsai task -v` prints every step instead, as in the recording above: the model's thinking
(`∴`), what it says (`│`) and its tool calls, word by word as the model writes them. Both end with a table of all sessions. The
[user guide](https://tchekov.github.io/bonsai-mac/guide.html#tasks) explains the output, the
limits and when a run stops.

## Why it works this way

- **Fresh sessions.** The model can keep 48K tokens in view, too few for a big job. The usual way out is
  a summary, but a small model writes it slowly and loses details. A plan in files stays exact.
- **Small tasks.** The model reads about 50 tokens per second and writes 10 to 15. A task of 10 to 40
  minutes fits into one session, and little is lost if it fails.
- **A small agent.** [Pi](https://pi.dev)'s instructions take about 4K tokens, which leaves 39K for the
  work. The agent bonsai started with, Kilo, took 15K and left 24K.
- **Speed instead of a bigger window.** A job that took 1.7 hours with a 48K window took 4.3 with 64K.
  That is one run each, but the bigger window also left macOS short of memory.

<img src="docs/images/context.svg" alt="Tokens in the context over the 94 minutes of the run above: six humps, one per session, each starting near 4K and none above 32K, below the 43K at which bonsai would end a session" width="620">

<sub>How full the context was in the run above. Every session starts almost empty.</sub>

[How it works](https://tchekov.github.io/bonsai-mac/) explains this with drawings, and
[measurements](docs/measurements.md) has the numbers.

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
| a vague request (ledger-import) | 13/20, 1.2 h | 17/20, 0.9 h |

- **Say exactly what you want and you mostly get it.** Both models got a full or nearly full score on
  every precise job at least once. Most misses were a misread detail, such as a column's name.
- **Vague requests are the weak spot.** Nobody told the agent to handle bad rows, write tests or update
  the README, and neither model did all of it.
- **Qwen 35B is faster, but not better.** It writes about 21 tokens per second, Bonsai 11 to 14.
- **The compression costs time.** Qwen3.8 27B, which Bonsai 2.5 was made from, solved the three parson
  problems in the cloud in 3 to 20 minutes, with full scores. Bonsai needed hours for similar ones.

Most of these problems have since been replaced by [harder ones](evals/problems/README.md). In the
[first runs on them](evals/capabilities.md#harder-problems), up to 16 hours each, a third model, Muse Glimmer 1.5
30B, got the furthest.

## Tips and tricks

- **Be precise about the goal.** Say what you will check at the end, which command runs the tests and
  which files may change. The agent does little that it isn't told.
- **Restart the Mac before a long run, and close other apps.** The model's memory can't be swapped out.
  With too much of the Mac's memory taken up like that, it slows down and can stall or crash.
  Afterwards, `bonsai stop` gives the memory back.
- **Use a still wallpaper.** Moving ones and the Aerial screen saver decode video, and took 4.5 to 4.9 GB
  before the two runs that used the most memory.
- **Want to use the browser meanwhile? Take `lite`.** It needs 2 GB less than `fast`, and slows down more
  as the context fills.
- **Keep the charger in and the lid open.** bonsai keeps the Mac awake, but not with a closed lid, unless
  an external display is connected.
- **Qwen 35B for speed.** `bonsai setup --model qwen-35b` downloads it (23.4 GB) and makes it the
  default, and `bonsai model bonsai` switches back.

The [user guide](https://tchekov.github.io/bonsai-mac/guide.html) has more, such as which profile to
pick and what to do when something goes wrong.

## Cloud models

```sh
bonsai cloud --key
bonsai cloud qwen/qwen3.8-27b
bonsai code -m qwen/qwen3.8-27b
```

The first saves your [OpenRouter](https://openrouter.ai) key; give the key a spending limit. The second
shows a model's window and price, and who serves it. `-m` also works with `bonsai task` and `bonsai eval run`.

`bonsai cloud --url https://…/v1` switches to another service, or to a server of your own. The
agent never sees your key. The [user guide](https://tchekov.github.io/bonsai-mac/guide.html#cloud)
has the details.

## Commands

<img src="docs/images/help.svg" alt="bonsai's overview of its commands" width="720">

| command | what it does |
|---|---|
| `bonsai setup` | install the runtime, the model and Pi |
| `bonsai code [dir]` | open the agent (`-p fast`, `-m qwen-35b`) |
| `bonsai task ["goal"]` | plan a big job and work through it; with no goal, list the folder's plans; `--resume` goes on where it stopped, `--cancel` puts the plan away; `-v` prints every step |
| `bonsai steer "…"` | tell the working agent something without stopping it |
| `bonsai watch` · `status` | follow the running task · show the server, memory, load and how far the task is |
| `bonsai garden` | show your past tasks, each as the tree it grew; it takes notes only once you turn it on |
| `bonsai model [name]` | list the models or pick the one bonsai uses; `-m` for a single command |
| `bonsai cloud [model]` | save the key for cloud models, or show what one costs |
| `bonsai profile` · `bench` | list the profiles with their memory and speed (`profile add` for your own) · measure them on your Mac |
| `bonsai eval list` · `run` · `share` | list problems, suites and results · run them unattended, each with a report · share your results as a pull request ([evals/](evals/README.md)) |
| `bonsai start` · `stop` | start the model server (`code` and `task` do this themselves) · free its memory |
| `bonsai doctor` | find out what is wrong with the installation, the model server or the sandbox |

Every command has `--help`, and `bonsai --help` also lists the ones not shown here.

## Contribute

Results from other Macs help the most, because every number here comes from one 16 GB M1 Pro.

```sh
git clone https://github.com/tchekov/bonsai-mac
cd bonsai-mac
uv tool install --editable . --force
bonsai eval run 16g-small
bonsai eval share
```

The suite takes a few hours. `bonsai eval share` looks for keys and personal details in your results and
opens a pull request. With 24 or 32 GB you can try larger windows:
[evals/README.md](evals/README.md) says how, and has [what exists so far](evals/runs/README.md).

[New problems](evals/problems/README.md#adding-a-problem), fixes, docs, and reports of what worked or
broke on your Mac are welcome too.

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
