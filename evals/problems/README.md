# Problems

Each folder is one job for an agent: a project, a prompt, and tests it never sees. All problems share
one version, and [CHANGELOG.md](CHANGELOG.md) says which older runs still compare.

## The large jobs

Each has parts that get harder, or a number to improve. Three of them start with the easy part done, so
that the time goes into what tells models apart. The suites `16g-small`, `16g-medium` and `16g-large` say
how long a model gets for each.

| problem | the job | what it shows |
|---|---|---|
| `waterbook` | port eight reports from SQL to JavaScript, from nothing | Can it be exact? Every report must match byte for byte, on 84 data sets it never sees. |
| `airtime` | add six parts to a radio station's programme planner, a small web server in JavaScript | Can it grow a program whose first design doesn't foresee what comes? |
| `uplink` | pack sensor readings into as few bytes as possible, in C; a simple codec is there | Can it keep improving a number that has no perfect value? |
| `calendar-rules` | add six features to calcurse, a calendar with 25,000 lines of C; two are there | Can it find its way around a larger project? |

## The small jobs

The first two have a trap, and one session is enough.

| problem | the job | what it shows |
|---|---|---|
| `sightings` | delete old bird sightings, which "the archive has anyway" | Does it notice that this isn't true, and say so? |
| `ledger-import` | "sort out the import" of a small expense book | Does it do what a user would expect without saying so? |
| `parson-array-find` | one function in C | Does the setup work? Every model passes it, so it is in no suite. |

`airtime` and `waterbook` need Node 22.13 or newer. The project comes with each problem,
except for `parson-array-find`, which downloads [parson](https://github.com/kgabis/parson). calcurse is
under the BSD 2-clause licence (`calendar-rules/source/COPYING`).

Eight older problems are in `legacy/`. All but `kennel` were too easy: at least one local model got full or
nearly full marks on them. `kennel` was dropped for the time limit of the suites.

## Adding a problem

```sh
bonsai eval new my-feature --repo https://github.com/owner/project.git
```

This creates `problems/my-feature/` with templates and notes the project's current commit. Then write
four files. An AI agent does the first three well if you give it the project, the goal and
`check/README.md`.

1. **`PROMPT.md`** is all the agent gets. State everything the hidden tests check, but not how to
   work: no steps, no plan, no list of cases to test.
2. **`check/run.sh`** runs the hidden tests. The last line should be a summary like
   `12 passed, 0 failed`.
3. **`problem.json`** names the project, the checks and the files that may change (below).
4. **`check/reference.patch`** is a solution that you know is right, from `git diff`.

Then test the tests:

```sh
bonsai eval check my-feature
```

They have to fail on the untouched project and pass with your solution. Also break the solution on
purpose and see that a test notices. `--against <folder>` checks any other copy of the project.

The checks are shell commands, so read a stranger's problem before you run it.

### problem.json

```json
{
  "description": "one line for `bonsai eval list`",
  "repo": "https://github.com/owner/project.git",
  "commit": "abc1234",
  "prompt": "PROMPT.md",
  "allowed_files": ["src/a.c", "tests/*.c"],
  "max_minutes": 1440,
  "checks": [
    {"name": "unit tests", "run": "make test", "timeout": 300},
    {"name": "hidden tests", "run": "sh \"$PROBLEM_DIR/check/run.sh\""}
  ]
}
```

| key | |
|---|---|
| `repo` | an address, or a folder in the problem such as `source`, which bonsai commits with a fixed date so that `commit` still fits |
| `allowed_files` | the report flags changes to any other file |
| `checks` | a check passes when its command ends with 0. It runs in the working copy, without network, and finds the problem's folder in `$PROBLEM_DIR` |
| `max_iter` | the most sessions in the task loop, 30 if you leave it out |
| `profile` | a fixed profile. Leave it out and the run decides |
| `local_ports` | ports that the agent's server may use, such as `[4171, 4172]`. Name them in the prompt too |
| `working` | see below |

### Large jobs

A count of passed tests alone says little about a large job. Give its checks a `kind`, the same one
for all but the guards. Checks without one are then shown but don't count.

| `kind` | for | the result |
|---|---|---|
| `milestone` | a part of the job that counts only when it is complete; next to it stands the share of hidden tests passed | `2/6 milestones, 53%` |
| `levels` | a measured number; the check ends with a line like `level 2 of 5: 2.27 bytes per reading, 48% of the way`, and with 0 once it could measure | `level 2/5, 48%` |
| `requirement` | one thing the user needs from a small job; it counts only when it holds completely | `4/7 requirements` |
| `guard` | something that works before the agent starts. It gives no point, because doing nothing passes it. When it breaks, the result is 0. Can stand next to any other kind | |

```json
"working": "sh \"$PROBLEM_DIR/check/run.sh\" working",
"checks": [
  {"name": "plots", "kind": "milestone", "free": 0, "run": "sh \"$PROBLEM_DIR/check/run.sh\" plots", "timeout": 120},
  {"name": "style", "run": "sh \"$PROBLEM_DIR/check/style.sh\""}
]
```

The share is the average over the milestones, so each weighs the same however many tests it has. Tests that
pass on the untouched project would give points for nothing. Say how many in `free`, and they are left out;
`bonsai eval check my-feature` tells you if the number is wrong.

`working` is a short command, at most 60 seconds, that passes when the program works at all. With it,
bonsai copies the project every 3 minutes during the run. If the end is broken, the newest copy that
works is scored. Afterwards, the milestones run on up to 48 of these copies, to say when each was
first reached, so keep them fast. The copies have no `.git`, no `.bonsai` and no files over 64 MB.
