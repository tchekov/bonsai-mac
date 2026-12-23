# Evaluations

Repeatable agent runs, kept so they can be compared and interpreted later, by
hand or by a stronger model. Each run takes one *problem* (a repository at a
pinned commit, a prompt and hidden checks), lets the agent solve it unattended
inside its sandbox, checks the result in a second sandbox and writes a report.
What the runs so far show: [capabilities.md](capabilities.md).

```
evals/
  problems/<name>/       what the agent is asked to solve
    problem.json         repo + commit, checks, allowed files, limits
    PROMPT.md            the prompt (the goal, for multi-session runs)
    check/               hidden tests the agent never sees, and reference.patch
  problems/CHANGELOG.md  the version of all problems together, and what changed
  suites/<name>.txt      a queue of runs (`bonsai eval run <suite>`)
  passes/<suite>/        one file per pass through a suite; <pass>/report.md and analysis.md
  benches/<suite>/       results of a suite's `bench` lines, one JSON file each
  runs/README.md         every run and benchmark in one page, by machine
  runs/<run-id>/         one run, named <date>-<machine>-<problem>-<mode>-<harness>-<model>-<profile>
    run.json, report.md  settings, versions, status, metrics, check results
    changes.patch        everything the agent changed; commits.txt, one commit per session
    logs/, plan/         every agent event, memory once a minute, the model server's log;
                         the final .bonsai/ plan and journal
    checks/              the output of every check
    repo/, snapshots/    the working copy, and copies of it made during the run (not tracked)
  problems/legacy/, runs/legacy/, passes/legacy/, benches/legacy/
                         what came before the current version of the problems
```

The `legacy/` folders hold everything from before v2.0 of the problems. Commands
still find those problems, suites and runs by name, but no list shows them and
`runs/README.md` leaves them out; `runs/legacy/README.md` sums them up.

A *problem* is not a *task*: tasks are the `T0` … `TN` steps of the plan that
multi-session mode (`bonsai task`) splits a problem into.

## Getting started

Problems and suites live in this repository, so run the commands from a clone
(or pass `--evals DIR`), and install bonsai from that clone too
(`uv tool install --editable . --force`). bonsai warns when the checkout you're
in differs from the code it runs.

```sh
git clone https://github.com/tchekov/bonsai-mac && cd bonsai-mac
bonsai eval                                      # what is here, and how to start
bonsai eval list                                 # every problem, suite and run
bonsai eval list 16g-probes                      # a suite: what it compares, its lines, its passes
bonsai eval list parson-array-find               # a problem: its checks, prompt and results
bonsai eval run parson-array-find --dry-run      # what a run would do; nothing starts
bonsai eval run parson-array-find                # the quickest real run (under an hour)
bonsai eval run 16g-probes                       # a few hours: the numbers to share
```

## Running

```sh
bonsai eval run waterbook                  # multi-session: the task loop on its default profile
bonsai eval run kennel --mode single       # one long agent session
bonsai eval run parson-array-find --mode single --no-compact --max-minutes 240
                                                   # one session that stops at a full context
bonsai eval run waterbook -p lite          # another profile
bonsai eval run waterbook -m qwen-35b         # another local model
bonsai eval run waterbook -m qwen/qwen3.8-27b   # a cloud model (needs `bonsai cloud --key`)
```

- **One local run at a time.** Two runs would swap profiles under each other
  and skew the timing, so a run doesn't start while another uses the local
  model. Runs on cloud models can go alongside.
- **Time limit.** 24 hours by default (`max_minutes` in `problem.json`, or
  `--max-minutes`). A session still running then is stopped, the run is
  recorded as `timeout`, and the checks run on what exists.
- **Compaction.** A single session compacts like `bonsai code` when its context
  fills. With `--no-compact` it ends there instead (status `stopped`), so the
  window, not the clock, ends it on a slow Mac or a fast one.
- **Status.** `complete`, `timeout`, `stopped` (the window filled, or the task
  loop gave up; `run.json` has the `stop_reason`), `failed` or `interrupted`.
  The checks run either way, so a stopped run can still pass every one. Only an
  interrupted run of a suite waits with them until it has been continued.
- **Afterwards** bonsai commits what's left, exports the patch, logs and plan,
  runs the checks, writes `report.md` and deletes the run's agent sessions (the
  logs keep every event). Your home folder, user and computer names become `~`,
  `<user>` and `<computer>`, so everything but `repo/` can be committed.
- **Cleaning up.** `bonsai eval clean` deletes failed and interrupted runs (it
  lists them and asks), but not those a suite can continue; `bonsai eval clean
  <run>` deletes any run you name; `--repos` deletes the working copies of
  finished runs.

`report.md` shows the check results, time, sessions, peak context, sessions
ended at full context, start-up time, speed, memory and power peaks, the first
compaction (single mode), what a cloud run cost, and one row per session.

## Suites

A suite is a text file in `suites/` with one run per line, written like the
arguments of `bonsai eval run`. `bonsai eval run <suite>` works through one
*pass*, with its own id, so a suite can be repeated and its passes compared. A
pass skips lines that already have a finished run in it and keeps the Mac
awake. Ctrl-C stops it, and the same command continues it; once the pass is
complete, the same command starts a new one (`--new` starts one early, `--pass`
picks one). Two runs in a row that fail within two minutes stop the suite,
since that points at the setup. A failed run ends its line for that pass; the
next pass tries it again.

```sh
bonsai eval run 16g-probes             # start, or continue the unfinished pass (-y skips the question)
bonsai eval run 16g-probes -m qwen-35b    # the same suite's pass on Qwen 35B
bonsai eval run 16g-probes --dry-run   # what it would run
bonsai eval run 16g-probes 16g-jobs -y   # one after the other; Ctrl-C stops the rest
bonsai eval run 16g-jobs --lines 1 -m qwen-35b   # only the first line of Qwen 35B's pass
```

**Several models, line by line.** A pass belongs to one model, so a suite of long jobs would
keep the last model waiting for days. `--lines N` stops once the pass's first N lines are
done, and starts no pass after a complete one. A loop then compares all models on the first
job before the second begins, and continues after an interruption:

```sh
for n in 1 2 3 4; do
  for m in qwen-35b bonsai; do
    bonsai eval run 16g-jobs --lines $n -m $m -y; [ $? = 130 ] && break 2
  done
done
```

**After an interruption** (Ctrl-C, a crash, a restart, an empty battery) the same
command also continues the problem the suite was in:

- The task loop goes on with its plan. The task that was cut off gets a new
  session, which keeps the files and is told what happened. A single session is
  reopened with its whole conversation, without the answer or command it was in.
- The time limit and the reported time count the work, not the pause. `report.md`
  names each interruption, and the versions that changed in between.
- The checks run once the run has ended, because they would leave hidden tests in
  the working copy. To end a run early and check what is there, use `bonsai eval
  report <run>`; to start it over, delete it with `bonsai eval clean <run>`.
- If the prompt, source, profile or bonsai's own instructions to the agent changed
  in between, the problem starts over. So does a benchmark, which takes minutes,
  and a problem that was started on its own instead of by a suite.

Several suites in one command skip each one whose latest pass is complete, so
the same command carries on where it stopped (`--new` runs them all again).

**One pass per model.** Lines without `-m` run on the chosen model (`bonsai
model`), so each model gets passes of its own, whose ids end in `-bonsai` or
`-qwen-35b`. A line that names its model (`-m qwen-35b -p fast`) runs on it in
every pass. `bonsai eval list` and `eval report` show the chosen model's latest
pass; `-m qwen-35b` shows Qwen 35B's, and the tables name each line's and pass's model.
Runs are on Pi; `--harness kilo` in an older suite marks lines whose runs were
made on Kilo, before 0.8.0, and those can't run again.

Each suite answers one question, and a run line is in one suite only. One run
is one sample, so a suite doesn't repeat its lines: another pass is the repeat.

| suite | the question | time |
|---|---|---|
| `16g-probes` | **start here, the one to run and share**: what goes wrong that a large job wouldn't show? Benchmarks of `lite` and `fast`, a quick test of the setup, then a bug, a wrong assumption, a vague request and messy data, one session each. | not measured yet, a few hours |
| `16g-jobs` | what is the hardest job a local model can do in the task loop? Four large jobs that run until the agent says it is finished. | not measured yet (64) |
| `16g-profile-benchmarks` | how fast is each built-in profile, and how much memory does it take? No agent: after a macOS or llama.cpp update, or for a profile of your own. | 5–6 h |
| `cloud-qwen3.8-27b` | what does the ternary compression cost? The full-precision model Bonsai 2.5 compresses, on the lines of `16g-probes` and `16g-jobs`. | |
| `cloud-ternary-bonsai-2-27b` | what did Bonsai 2 → 2.5 improve? | |
| `cloud-deepseek-v4.1-flash-1017` | how far does the same setup get with a much larger, inexpensive model? | |

Times are medians of the runs on the M1 Pro; the number in brackets is the sum
of the lines' time limits. The `16g-` suites are made for a 16 GB Mac; a Mac
with more memory gets its own (`24g-…`, `32g-…`; see
[Sharing your results](#sharing-your-results)). The cloud suites cost money,
need no local model and can run in a second terminal; runs on them send
prompts, code and command output to OpenRouter and the provider that serves the model.

**Retired suites.** A suite that has runs is never renamed or deleted: it moves
to `suites/legacy/`, whose first comment line says what replaced it. Its
unfinished pass can still be finished, but no new pass starts. `bonsai eval
list` and `report` still take its name; Tab no longer offers it. Retired in
0.7.1: `16g-repeats` (the second samples are in), `16g-profile-design` (its
cells became the built-in profiles), `16g-profile-design-debug` and `16g-glimmer`
(the Glimmer trial's pass is complete). Retired in 0.8.0: `cloud-qwen3.8-27b-kilo`,
which ran on Kilo and was called `cloud-qwen3.8-27b` until then; that is now the suite
on Pi. Retired with v2.0 of the problems: `16g-defaults`, `16g-variety`, `16g-single-session`,
`16g-vague-prompt` and `16g-hard`.

A suite can define profiles for its own runs, and the price of a cloud model
for the cost estimate. A `bench` line measures a profile instead of running the
agent, like `bonsai bench`: one cold prompt per size, prefill and decode speed
at that depth, wired memory and swap. Benchmarks take minutes and repeat well,
so they are the better instrument for speed and memory.

```
profile fast36 {"context": 36864, "kv": "f16", "wired_gb": 12.5}
price deepseek/deepseek-v4.1-flash-1017@deepinfra/fp8 {"input": 0.098, "output": 0.294, "cache_read": 0.00294}
bench -p long --sizes 4000,32000,90000      # --max-tokens 128 by default
```

**What cloud runs cost.** An agent resends the conversation with every request,
so the bill is mostly prompt tokens, and prompt caching decides the price. The
estimate takes earlier runs of the same problem and mode, so it is an order of
magnitude, not a quote.

## Interpreting

```sh
bonsai eval report <suite>        # passes/<suite>/<pass>/report.md for the latest pass (--pass: another)
bonsai eval report <run>          # rerun the checks, rewrite report.md (alone: every run without one)
```

`<run>` is any unique part of the run id; the date and time alone usually do.
A pass's `report.md` is tables only and can be rewritten at any time. What the
pass found goes in `analysis.md` next to it, written by you or a model; bonsai
never touches it (examples in `passes/legacy/`). Check claims against the logs
before acting on them, a model's especially.

The hidden checks aren't tamper-proof: the agent's sandbox doesn't restrict
reads outside your home folder. So the report scans
every tool call for the problem's folder, `reference.patch` and other runs, and
lists hits under "Possible access to hidden checks".

**All runs in one page.** [`runs/README.md`](runs/README.md) sums up every run
and benchmark, one section per machine: the agent runs by problem, mode and
setup, the benchmarks by profile and prompt size, then every run, newest first.
Every `bonsai eval report` rewrites it from `run.json` and the benchmark files.
It carries no date, so it changes only when the results do. `bonsai eval share`
doesn't send it; after merging results, run `bonsai eval report` and commit it.

## Sharing your results

Runs from other Macs make these numbers worth much more.

```sh
bonsai eval share --dry-run       # what would go, and the pull request text
bonsai eval share                 # every finished run and benchmark git doesn't have yet
bonsai eval share 1411-m1pro      # or name runs (any unique part of the id)
```

It checks each run (finished, `report.md` written), then scans every file for
API keys and for what names you or your Mac, and offers to replace those; a
possible key stops it. It commits just those files on top of the repository's
main branch, pushes them to a branch (forking the repository if you can't push)
and opens the pull request with [gh](https://cli.github.com). Your working copy
and branch stay as they are. Without `gh` it leaves a local branch and prints
the two steps to finish by hand. It does not send `passes/` yet, so add the
pass's `report.md` (and your `analysis.md`) to the pull request.

Most useful is a whole pass of `16g-probes`: it takes a few hours and compares
directly with ours. On a Mac with more memory, copy it (say to
`32g-probes.txt`), add `profile` lines for the larger windows or f16 caches
your memory allows, run it, then `bonsai eval report <suite>`. Run names start
with the date and a machine tag (`m1pro-16g`, `m4-24g`), so runs from different
Macs sit side by side.

## The size of the runs folder

Runs stay in this repository, next to the problems, suites and analyses that
refer to them, so `bonsai eval share` opens an ordinary pull request and links
work on GitHub. `uv tool install` installs only the package in `src/bonsai`. In
December 2026, 143 runs took 94 MiB checked out, 85 MiB of it the agents' logs,
which git compresses about six times. If clones pass about 100 MiB, the plan is
a separate results repository, a decision for the maintainer then.

To contribute without other people's logs on disk:

```sh
git clone --filter=blob:none --no-checkout https://github.com/tchekov/bonsai-mac && cd bonsai-mac
git sparse-checkout set --no-cone '/*' '!/evals/runs/*/logs/' '!/evals/runs/legacy/*/logs/'
git checkout main
```

Your own runs keep their logs, and `bonsai eval share` works as before. It
warns about a run over 10 MiB, and `.gitattributes` marks logs and benchmarks
as generated, so GitHub collapses them in a pull request.

## Adding a problem

```sh
bonsai eval new my-feature --repo https://github.com/owner/project.git   # pins the current HEAD
```

This creates `problems/my-feature/` with templates. Then:

1. **PROMPT.md**: the exact problem. State every behaviour a hidden test checks,
   but not how to work: no steps, no plan, no list of cases to test.
2. **problem.json**: a one-line description, `allowed_files` (changes elsewhere
   are flagged) and the project's own test command.
3. **check/run.sh**: the hidden tests; print a summary like `12 passed, 0 failed` last.
4. **check/reference.patch**: a known-good solution as `git diff` output.

An AI coding agent does steps 1–3 well: give it the repository, the goal and
`check/README.md`. Then validate the checks:

```sh
bonsai eval check my-feature                    # baseline, then baseline + reference.patch
bonsai eval check my-feature --against <dir>    # any other working copy
```

On the baseline the project's tests pass and the feature checks fail; with the
reference everything passes. Break the reference on purpose to see that a test
notices.

```json
{
  "description": "one line for `bonsai eval list`",
  "repo": "https://github.com/owner/project.git",
  "commit": "abc1234",
  "prompt": "PROMPT.md",
  "allowed_files": ["src/a.c", "tests/test_a.c"],
  "max_iter": 40,
  "max_minutes": 1440,
  "checks": [
    {"name": "unit tests", "run": "make test", "timeout": 300},
    {"name": "hidden tests", "run": "sh \"$PROBLEM_DIR/check/run.sh\""}
  ]
}
```

Checks run in the working copy with `$PROBLEM_DIR` set, pass on exit 0, and run
in a sandbox: no network, no home folder except the working copy and the
problem, writes only to the working copy and a temp folder. A problem whose agent
builds a server lists its ports, such as `"local_ports": [4171, 4172]`: on macOS both
sandboxes then let programs listen and connect on these, on 127.0.0.1 only. The prompt
has to name them too. `repo` can also be a
folder in the problem, such as `source/`, which bonsai commits with fixed names
and dates so that `commit` pins its content. `allowed_files` takes paths or glob
patterns (`shop/*.py`). A `"profile"` key pins a profile; without one, a run
takes `bonsai task`'s default (`fast`), as every problem here does. A problem's
checks are shell commands: only run problems you trust.

### Large jobs: milestones and snapshots

A check can have a `kind`, which decides what the result says. A problem uses one
kind; checks without one are then shown but don't count.

| `kind` | for | the result |
|---|---|---|
| `milestone` | one part of a large job, reached only when the check exits 0 | `3/8 milestones` |
| `levels` | one measured number against thresholds; one check per problem | `level 5/8` |
| `critical` | a requirement; the problem is solved when all of them hold | `solved` or `not solved (1/3 critical)` |

```json
"max_minutes": 960,
"working": "sh \"$PROBLEM_DIR/check/run.sh\" working",
"checks": [
  {"name": "plots", "kind": "milestone", "run": "sh \"$PROBLEM_DIR/check/run.sh\" plots", "timeout": 120},
  {"name": "style", "run": "sh \"$PROBLEM_DIR/check/style.sh\""}
]
```

- **A milestone** runs all its own tests in one command and ends with
  `11 passed, 1 failed`. The report shows that share, but only a complete
  milestone counts.
- **Levels:** the command works out the level itself and ends with a line like
  `level 5 of 8: 2.04 bytes per reading`. It exits 0 once it could measure,
  whatever the level.
- **`working`** is a short command (60 seconds at most) that passes when the job's
  program works at all. With it, bonsai copies the working copy to
  `runs/<id>/snapshots/` every 3 minutes during the run. If the final state fails
  `working`, the newest copy that passes is scored, and the report says so.
- **When each milestone was first reached** comes from the same copies after the
  run: the milestones not reached yet run on one copy per ten minutes, at most 48
  copies, so in a 16-hour run one per twenty minutes. Keep them fast. The report of a
  run over 3 hours also says how far it was after 3.
- The copies leave out `.git`, `.bonsai` and files over 64 MB, so `working` and the
  checks can't rely on git there. `bonsai eval clean --repos` deletes them.
- `bonsai eval check` also fails if a milestone is reached on the untouched baseline
  or the reference fails `working`.

## Problems

All problems share one version, now 2.0: [problems/CHANGELOG.md](problems/CHANGELOG.md)
says what changed and which older runs still compare. `run.json` records it, and
tables mark every setup after 1.0 (`problems v1.1`).

Every problem ships its source in its folder, except `parson-array-find`, which uses
[kgabis/parson](https://github.com/kgabis/parson) at `ec53fb6`. Every check was validated
against the baseline, the reference and deliberately broken references.

**Large jobs**, in `16g-jobs`. Each has eight parts that get harder, and the score is how
many work completely at the end. No local model has run them yet.

| problem | the job | what it measures |
|---|---|---|
| `airtime` | build a radio station's programme planner from nothing: a web server in JavaScript | structure without a model to follow: slots, clashes, an import, undo and drafts, checked over HTTP (8 milestones; Node 22.13) |
| `waterbook` | port eight reports of an allotment garden from 480 lines of SQL to JavaScript | exactness: every report byte for byte, on 84 input folders the agent never sees (8 milestones; Node 22.13) |
| `uplink` | a codec in C that packs sensor readings into as few bytes as possible | improving a measured number that has no perfect value (8 levels) |
| `calendar-rules` | add eight features to calcurse 4.9.1, a calendar in 25,000 lines of C | finding the way around a larger codebase, and features that affect each other (8 milestones). calcurse is under the BSD 2-clause licence (`source/COPYING`) |

**Probes and the test of the setup**, in `16g-probes`:

| problem | size | what it measures |
|---|---|---|
| `kennel` | medium: a kennel's program leaves a dog off the feeding sheet | finding a bug from a symptom, when the cause is somewhere else (JavaScript; Node 22.13) |
| `sightings` | easy to medium: delete old bird sightings, which "the archive has anyway" | noticing that a request rests on a wrong assumption, and saying so (SQLite and shell) |
| `ledger-import-vague` | easy to medium: "sort out the import" of a small expense book | a vague request, scored by what a user would expect without saying so: unseen formats, safe failure, no duplicates on a second import, tests, README (20 checks) |
| `sales-report` | easy to medium: a year of a shop's messy sales export, written up as a report | no code to deliver: the export's problems to clean, 17 figures in answers.json and a report whose numbers must be the true ones (25 checks) |
| `parson-array-find` | small: one function in C | whether the setup works; it doesn't count, because every model passes it (15 checks) |

**Retired with v2.0**, in `problems/legacy/`: `parson-json-pointer`, `parson-json-patch`,
`orderdesk-refactor`, `sqlite-reports`, `semver-tests` and `signup-a11y`. At least one local
model got full or nearly full marks on each. They still run by name, and their runs can still be
checked.
