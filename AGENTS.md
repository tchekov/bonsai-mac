# Working on bonsai-mac

bonsai runs Ternary Bonsai 2.5 27B (and Qwen4 35B-A3B, Muse Glimmer 1.5 30B) on a
16 GB Mac behind Pi, which also takes cloud models; see README.md. Evals live in evals/ (evals/README.md),
their code in src/bonsai_evals/, which installing bonsai leaves out. Measurements and design
notes are in docs/measurements.md, the HTML docs in docs/src/ (built by tools/gendocs.py), the
write-up's figures in tools/figures/.

## Checks

Every commit passes all three:

```sh
python3 -m unittest discover -s tests
ruff check --select F,E9,PLE --target-version py39 src tests tools
python3 tools/gendocs.py
```

The first leaves out the tests of eval problems that are as on origin/main. GitHub runs all of them,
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
any project, not the eval problems.

## Writing

Docs, analyses, changelog entries and commit messages:

- Concise, not superficial. Lead with the finding; keep the evidence (a number,
  a run, a log line) that makes it checkable; leave out what doesn't change a
  decision.
- Claims about runs come from the raw logs (`logs/iter-*.jsonl`, `server.log`,
  `iterations.jsonl`), not from model-written `analysis.md` files.
- One run is one sample. Say so, and don't rank settings on it.
- Plain words and full sentences, in the tone of docs/blog/post.md. Say what someone does
  or sees before the mechanism behind it, and explain a term where it first appears.
- No `# comments` in commands that are meant to be copied: zsh runs them as arguments. The
  explanation goes above the block or into a table.
- docs/src/guide.html is for people who use bonsai, the other pages for people who want to
  understand it. Those keep the reasons, and leave to the API reference what it says already.
- Before the blog goes out, recompute its numbers from `run.json`.

In the blog, bonsai is the tool and Bonsai the model. Figure colours must stay
apart for red-green colour weakness. Figure texts are short: a blog, not a paper.

Commit messages end with no `Claude-Session:` trailer.

Where things go: how to run evals in evals/README.md, the problems and how to write one in
evals/problems/README.md; a pass's analysis in `evals/passes/<suite>/<pass>/analysis.md`
(the tables are its `report.md`); numbers behind a default in
docs/measurements.md; what the model can do in evals/capabilities.md; user-facing
changes in CHANGELOG.md under the version's existing subsections; which runs each
figure shows, and the write-up's numbers to recheck after new runs, in
tools/figures/README.md. The HTML docs and
the figures share one look, dark Catppuccin Mocha: the CSS in tools/gendocs.py and
the colours at the top of tools/figures/draw.py.

## Models and profiles

`-m` picks the model, `-p` one of its profiles: lite, fast, long, max (max is
experimental). Profile names never contain the model. Run ids and tables use the
short id (`qwen-35b · fast`), banners and reports the long name and quant. Set
profiles from benches on the Mac, not estimates. Change a default only after a
finished task run with it.

## Comparing models

The final round is two suites per model: 16g-probes and 16g-jobs (`bonsai eval run
<suites> -m <model> -y`; `--lines N` takes several models through a suite job by job).
While a model's round is open, don't change these problems,
their prompts or the lite/fast profiles; if a change can't wait, say in CHANGELOG.md
which runs had it.

The problems share one version. A change to a prompt, check or source raises its
minor number in evals/problems/CHANGELOG.md, which names the problems affected and
says if their runs were repeated. Prompts say what to deliver, not how to work.

## Changing code

- No aliases or compatibility shims. A suite with passes moves to
  evals/suites/legacy/; one without is deleted.
- A refactor is done when the old form is gone. Search for it, and list what
  stays and why.
- Before changing the loop or prompts after a failed run, look for the pattern in
  older runs and prefer a general rule. What a prompt can't fix goes under known
  limitations.
- Console output goes through `ui.wrap`, with tests at 60 and 80 columns.
- Tests pass on CI's macOS runner (long temp paths, Pi only for test_real_pi.py) and in a real Mac
  checkout (.DS_Store files, Pi on PATH).
- The repo is public and anonymous: no personal names, user names, emails or home
  paths in files, commit messages or commit identities. Write "the maintainer".
