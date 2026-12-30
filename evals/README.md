# Evaluations

Real coding jobs that an agent does unattended, scored with tests it never sees. They show what a
model can do on a 16 GB Mac, and whether a change made bonsai better or worse.

- What came out so far: [capabilities.md](capabilities.md), and [every run](runs/README.md) in one page
- Writing a problem of your own: [problems/README.md](problems/README.md)
- How it works inside: [Evaluations](https://tchekov.github.io/bonsai-mac/evals.html) in the docs

A **problem** is one job: a project at a fixed version, a prompt and hidden tests. A **suite** is a
list of runs, and going through it once is a **pass**.

## Start

The problems live in this repository, so you need a clone, and bonsai installed from it:

```sh
git clone https://github.com/tchekov/bonsai-mac
cd bonsai-mac
uv tool install --editable . --force
```

See what is there, then what a run would do. Neither starts anything:

```sh
bonsai eval list
bonsai eval run parson-array-find --dry-run
```

The same command without `--dry-run` is the quickest real run, under an hour. The suite to run and
share is `16g-small`, which takes up to 4 hours:

```sh
bonsai eval run 16g-small
```

Restart the Mac first and close other apps, because leftover swap makes a run slower.

## Run one problem

`bonsai eval run waterbook` lets the agent work in the task loop, like `bonsai task`. These options
change the run:

| option | what it does |
|---|---|
| `--mode single` | one long session instead of the task loop |
| `--no-compact` | with it, the session ends when its context is full, instead of being summarised |
| `-p lite` | another profile |
| `-m qwen-35b` | another local model |
| `-m qwen/qwen3.8-27b` | a cloud model; needs a key (`bonsai cloud --key`) and costs money |
| `--max-minutes 240` | a time limit; without one, the problem's own, or 24 hours |
| `--sandbox strict` | the [strict sandbox](https://tchekov.github.io/bonsai-mac/security.html#strict); without it always the normal one, whatever `config.json` says, so that results compare |

Only one run at a time can use the local model. Runs on cloud models can go alongside.

Everything about a run ends up in `runs/<run>/`. Start with `report.md`: the outcome and what is
missing, then one row per session, speed and memory. A run ends in one of these ways, and the hidden tests score
whatever is there:

| status | meaning |
|---|---|
| `complete` | the agent said it was finished |
| `timeout` | the time limit was reached |
| `stopped` | the context was full, or the task loop gave up; `run.json` says which |
| `failed` | something broke, such as the model server |
| `interrupted` | you or a crash stopped it; the tests wait until it has ended |

bonsai writes that report by itself, and adds the run to [`runs/README.md`](runs/README.md), which
shows the models side by side and lists all runs. If a report warns that the agent may have seen the
hidden checks, read the lines it links to before you trust the score.

`bonsai eval check <run>` runs the tests again, for example after you fixed them. Any unique part of
the run's name is enough. If the tests are not the ones the run started with, its report names their
version and keeps the score from before. Tests that were interrupted run at the next `bonsai eval run`.

`bonsai eval clean` deletes failed and interrupted runs after asking, except those that a suite can still
continue. With `--repos` it deletes the working copies of finished runs.

## Run a suite

| suite | the question | time on an M1 Pro |
|---|---|---|
| `16g-small` | **Start here.** What can a new model do in an evening? Two benchmarks, a large job and a wrong assumption. | at most 3.7 h |
| `16g-medium` | How much work gets done in the same time? Two large jobs that are started already, and a vague request. | at most 7.3 h |
| `16g-large` | How far does a model get with more time? The two large jobs of `16g-medium` with a longer limit, and the hardest one. | at most 15.5 h |
| `16g-profile-benchmarks` | How fast is each profile, and how much memory does it take? No agent. Useful after an update of macOS or llama.cpp. | 5 to 6 h |
| `16g-splash` | Is Qwen 35B faster on [Splash](https://github.com/paperniuk/splash) than on llama.cpp? A trial, on M1 and M2 only. | 2 to 3.5 h, a guess |
| `16g-spare-memory` | Do three profiles get better with 1 to 3 GB more? Benchmarks first, then two task runs. | about 6 h, an estimate |
| `16g-qwen-prompts` | Does Qwen 35B read prompts faster with fewer experts on the CPU, or in larger batches? Benchmarks only. | about 40 min, an estimate |
| `16g-nudge-reread` | Can the message at 80% of the context do without reading the session again? One large job on Bonsai. | at most 2.25 h |
| `cloud-qwen3.8-27b` | What does the compression cost? The model that Bonsai 2.5 was made from, on the same problems. | |
| `cloud-ternary-bonsai-2-27b` | What got better from Bonsai 2 to 2.5? | |
| `cloud-deepseek-v4.1-flash-1017` | How far does a much larger, inexpensive model get? | |

The same command starts a suite, continues it after Ctrl-C, a crash or a restart, and starts a new
pass once the last one is complete:

```sh
bonsai eval run 16g-small
```

- **You see the suite and the problem.** The upper half of the window lists the suite's lines and their
  results, the lower half what the agent does. `-v` prints every step instead, and `-vv` prints them
  in full. `bonsai watch -v` in another terminal prints every step since the start of the pass, and
  with `--dir passes/<suite>/<pass>` those of an earlier one.
- **An interrupted run goes on where it stopped,** in the same conversation with the agent, and the
  pause doesn't count as time. It starts over only if the prompt, the profile or bonsai's instructions
  changed in between. To end it early and score what is there, use `bonsai eval check <run>`.
- **Git gets a run once it has ended.** Until then its log still holds your user name, so bonsai puts a
  `.gitignore` into its folder. An interrupted run counts as not ended while its suite can continue it.
- **Every model has its own passes.** Add `-m qwen-35b` for Qwen 35B's, also with `eval list`.
- **A failed run isn't repeated in the same pass.** Two that fail within two minutes each stop the
  suite, because then something is wrong with the setup.
- **Unattended:** `-y` skips the question at the start, and several suites in one command run one
  after the other.

To compare models on long jobs, take them through the suite one job at a time. `--lines 1` stops when
the first line of the pass is done:

```sh
for n in 1 2 3; do
  for m in qwen-35b bonsai; do
    bonsai eval run 16g-medium --lines $n -m $m -y; [ $? = 130 ] && break 2
  done
done
```

You can stop this loop at any time. Started again, it skips what is done.

**Cloud suites cost money** and send the prompts, code and command output to OpenRouter and the
provider behind it. bonsai shows an estimate first. It is based on earlier runs of the same problem,
so expect the right order of magnitude and not a quote.

## Write a suite

A suite is a text file in `suites/`. Each line has the arguments of one `bonsai eval run`:

```
# What does a smaller f16 window cost? About 3 hours.
profile fast36 {"context": 36864, "kv": "f16", "wired_gb": 12.5}
bench -p fast36 --sizes 4000,32000
sightings --mode single -p fast36
sightings --mode single -p fast
```

- The comment at the top is shown before the suite starts. Say what it compares and how long it takes.
- `profile` defines a profile for this suite only.
- `bench` measures a profile without an agent. It takes minutes and repeats well, so use it for
  questions about speed and memory. The prompt is bonsai's source code. Benchmarks without
  `prompt_text` in their file used one sentence, repeated, so compare them with care.
- `price <model> {"input": 0.098, "output": 0.294, "cache_read": 0.00294}` gives a cloud model's
  price in dollars per million tokens, for the estimate.
- A line without `-m` runs on whichever model the pass is for.
- Don't list a problem twice to repeat it. A second pass is the repeat.

For a Mac with more memory, copy `16g-small.txt` to `32g-small.txt`, for example, and add profiles
with larger windows.

A suite that has results is never renamed or deleted. It moves to `suites/legacy/`, with a first line
that says what replaced it.

## Read the results

A large job has two results of the same weight, such as `2/6 milestones, 53%`: the parts that work
completely, and the share of hidden tests that pass. The first is what a user could rely on, the second shows a
near miss.

[`runs/README.md`](runs/README.md) compares the models: a row per problem, a column per model.
`passes/<suite>/<pass>/report.md` is about one pass: the results, then speed and memory. bonsai updates
both after every run. What you make of them goes into `analysis.md` beside it, which bonsai never touches.

One run is one sample. Identical runs have differed by two hours, so don't rank two settings by one
run each. Look into the logs before you believe an explanation, especially one that a model wrote.

## Sharing your results

Every number here comes from one M1 Pro with 16 GB, so results from other Macs are worth a lot. A
whole pass of `16g-small` helps most. This shows what would be sent:

```sh
bonsai eval share --dry-run
```

Without `--dry-run`, it opens a pull request with every finished run that git doesn't have yet, or
with the runs you name. Before that, it looks for keys and for anything that names you or your Mac. It
offers to replace names, and stops if it finds a possible key. Your branch and files stay as they are.
It needs [gh](https://cli.github.com); without it, bonsai prepares a branch and prints the last two
steps.

It doesn't send `passes/`, so please add your pass's `report.md` to the pull request. It leaves out
`runs/README.md` too, which bonsai writes anew after every run. If that file is in the way of a
`git pull`, `git checkout evals/runs/README.md` puts it back.

<details>
<summary>Cloning without the logs</summary>

In December 2026, 143 runs took 94 MiB, and 85 of them were logs. To leave out everybody's logs but
your own:

```sh
git clone --filter=blob:none --no-checkout https://github.com/tchekov/bonsai-mac
cd bonsai-mac
git sparse-checkout set --no-cone '/*' '!/evals/runs/*/logs/' '!/evals/runs/legacy/*/logs/'
git checkout main
```

</details>

## What is where

```
problems/<name>/      problem.json, PROMPT.md and the hidden tests in check/
suites/<name>.txt     lists of runs
runs/<run>/           report.md, run.json, changes.patch, logs/, plan/, checks/
runs/README.md        the models side by side, and every run and benchmark
passes/<suite>/       a page per pass
benches/<suite>/      results of `bench` lines
…/legacy/             everything from before version 2.0 of the problems
```

Lists leave out what is in `legacy/`, but every command still finds it by name.
