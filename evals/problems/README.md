# Problems

Each folder is one job for an agent: a project, a prompt, and tests it never sees. All problems share
one version, and [CHANGELOG.md](CHANGELOG.md) says which older runs still compare.

## The large jobs

They are in the suite `16g-jobs`. Each has eight parts that get harder. No local model has run them
yet.

| problem | the job | what it shows |
|---|---|---|
| `airtime` | build a radio station's programme planner from nothing, as a web server in JavaScript | Can it find a structure without a model to follow? |
| `waterbook` | port eight reports from SQL to JavaScript | Can it be exact? Every report must match byte for byte, on 84 data sets it never sees. |
| `uplink` | pack sensor readings into as few bytes as possible, in C | Can it keep improving a number that has no perfect value? |
| `calendar-rules` | add eight features to calcurse, a calendar with 25,000 lines of C | Can it find its way around a larger project? |

## The probes

They are in the suite `16g-probes`. Each has a trap, and one session is enough.

| problem | the job | what it shows |
|---|---|---|
| `kennel` | a dog is missing on a kennel's feeding sheet | Does it find a bug whose cause is somewhere else? |
| `sightings` | delete old bird sightings, which "the archive has anyway" | Does it notice that this isn't true, and say so? |
| `ledger-import` | "sort out the import" of a small expense book | Does it do what a user would expect without saying so? |
| `sales-report` | write a report about a shop's messy sales data | Does it clean the data and get the numbers right? |
| `parson-array-find` | one function in C | Does the setup work? Every model passes it, so it doesn't count. |

`kennel`, `airtime` and `waterbook` need Node 22.13 or newer. The project comes with each problem,
except for `parson-array-find`, which downloads [parson](https://github.com/kgabis/parson). calcurse is
under the BSD 2-clause licence (`calendar-rules/source/COPYING`).

Six older problems are in `legacy/`. At least one local model got full or nearly full marks on each.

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

A count of passed tests says little about a large job. Give its checks a `kind` instead, the same one
for all but the guards. Checks without one are then shown but don't count.

| `kind` | for | the result |
|---|---|---|
| `milestone` | a part of the job that counts only when it is complete | `3/8 milestones` |
| `levels` | a measured number; the check ends with a line like `level 5 of 8: 2.04 bytes per reading`, and with 0 once it could measure | `level 5/8` |
| `requirement` | one thing the user needs from a small job; it counts only when it holds completely | `4/7 requirements` |
| `guard` | something that works before the agent starts. It gives no point, because doing nothing passes it. When it breaks, the result is 0. Can stand next to any other kind | |

```json
"working": "sh \"$PROBLEM_DIR/check/run.sh\" working",
"checks": [
  {"name": "plots", "kind": "milestone", "run": "sh \"$PROBLEM_DIR/check/run.sh\" plots", "timeout": 120},
  {"name": "style", "run": "sh \"$PROBLEM_DIR/check/style.sh\""}
]
```

`working` is a short command, at most 60 seconds, that passes when the program works at all. With it,
bonsai copies the project every 3 minutes during the run. If the end is broken, the newest copy that
works is scored. Afterwards, the milestones run on up to 48 of these copies, to say when each was
first reached, so keep them fast. The copies have no `.git`, no `.bonsai` and no files over 64 MB.
