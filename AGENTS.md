# Working on bonsai-mac

bonsai runs Ternary Bonsai 2.5 27B (and Qwen4 35B-A3B, Muse Glimmer 1.5 30B) on a
16 GB Mac behind Pi, which also takes cloud models; see README.md. Evals live in evals/ (evals/README.md),
their code in src/bonsai_evals/, which installing bonsai leaves out. Measurements and design
notes are in docs/measurements.md, the HTML docs in docs/src/ (built by tools/gendocs.py), the
write-up's figures in tools/figures/.

## Read before you start

Not every agent loads the files in subfolders by itself, so open the one that fits:

| you work on | read |
|---|---|
| evals: problems, suites, runs, analyses, a new model | evals/AGENTS.md |
| the docs, README.md or the blog post | docs/AGENTS.md |
| figures | tools/figures/README.md, then docs/AGENTS.md |
| a new idea, or a change to how bonsai works | docs/decisions.md: it may have been dropped before |
| anything else | this file is enough |

## Checks

Every commit passes this. It runs ruff and the tests, which also build the docs:

```sh
python3 tools/check.py
```

The tests of eval problems that are as on origin/main are left out. GitHub runs all of them,
and publishes the docs once its Linux tests have passed. A branch named `try/…` runs the tests on
GitHub's Macs without touching main.

After a change to src/bonsai/sandbox.py, also run `bonsai doctor --sandbox` on a Mac, from this
checkout: it tries the ways out one by one (src/bonsai/sandboxcheck.py). After a change to its `STRICT` rules,
run `python3 tools/compare_sandboxes.py` there too: it shows which tools stop working.

The code runs on macOS with the Command Line Tools' Python 3.9 and the standard
library only.

## Changing the task setup

The worker prompt (src/bonsai/data/worker.md), the nudge and the task loop
decide how runs go, and small wording changes have moved results a lot. Change
them only with evidence from runs, and keep them general: the system is for
any project, not the eval problems. Before changing them after a failed run, look for
the pattern in older runs, say how often it happened, and prefer a general rule. What a
prompt can't fix goes under known limitations.

## Models and profiles

`-m` picks the model, `-p` one of its profiles: lite, fast, long, max (max is
experimental). Profile names never contain the model. Run ids and tables use the
short id (`qwen-35b · fast`), banners and reports the long name and quant. Set
profiles from benches on the Mac, not estimates. Change a default only after a
finished task run with it.

## Changing code

- No aliases or compatibility shims. A suite with passes moves to
  evals/suites/legacy/; one without is deleted.
- A refactor is done when the old form is gone. Search for it, and list what
  stays and why.
- After a big change, or several additions to the same part, check that the architecture still
  fits. Change the structure rather than adding the next piece, but build no general solution
  where a simple one is enough.
- Console output goes through `ui.wrap`, with tests at 60 and 80 columns.
- Tests pass on CI's macOS runner (long temp paths, Pi only for test_real_pi.py) and in a real Mac
  checkout (.DS_Store files, Pi on PATH).
- The repo is public and anonymous: no personal names, user names, emails or home
  paths in files, commit messages or commit identities. Write "the maintainer".

## Writing

Docs, analyses, changelog entries and commit messages:

- Concise, not superficial. Lead with the finding; keep the evidence (a number,
  a run, a log line) that makes it checkable; leave out what doesn't change a
  decision.
- Plain words and full sentences, in the tone of docs/blog/post.md. Say what someone does
  or sees before the mechanism behind it, and explain a term where it first appears.
- Careful claims: "similar", not "the same", unless it was measured.
- No `# comments` in commands that are meant to be copied: zsh runs them as arguments. The
  explanation goes above the block or into a table.
- Commit messages end with no `Claude-Session:` trailer.

## Where things go

| what | where |
|---|---|
| user-facing changes | CHANGELOG.md, under the version's existing subsections |
| numbers behind a default | docs/measurements.md |
| what was decided or dropped, and ideas not tried yet | docs/decisions.md |
| what the runs showed | docs/findings.md |
| what the models can do | evals/capabilities.md |
| how to run evals, how to write a problem | evals/README.md, evals/problems/README.md |
| the analysis of a pass | `evals/passes/<suite>/<pass>/analysis.md` (the tables are its `report.md`) |
| which runs a figure shows, the write-up's numbers to recheck | tools/figures/README.md |
| rules for agents | here if every task needs them, otherwise in the subfolder's AGENTS.md |
