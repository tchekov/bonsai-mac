# Figures

Figures for a write-up of the evals, drawn from the runs and benchmarks in `evals/`.

```sh
python3 tools/figures/figures.py      # extract, then draw: build/figures/site/index.html
python3 tools/figures/figures.py 1 9  # only figures 1 and 9
python3 tools/figures/figures.py --images   # also SVG and PNG files in site/img/ (needs Node)
python3 tools/figures/extract.py      # only the tables: build/figures/data/*.csv (about a second)
```

`extract.py` flattens every run (dev runs too) and benchmark into tables keyed by run id:
`runs.csv` (setup, status, hidden-check score, metrics), `decode.csv` (speed by context
depth), `sessions.csv`, `steps.csv` (one row per model step), `memory.csv` (the 60 s
samples), `benches.csv`, `tasks.csv` (the tasks T0 planned) and `checks.csv` (every check
line, ok or failed, with an empty `label` column for sorting failures by hand). Its
docstring says where each column comes from. Standard library only, so it runs with the
Command Line Tools' Python like bonsai. `build/` is not committed: run it again after new
runs.

`figures.py` draws each figure as a [Vega-Lite 6](https://vega.github.io/vega-lite/) spec
with its data inline (`build/figures/site/specs/NN-name.vl.json`) and writes one page,
`build/figures/site/index.html`, that shows them all with tooltips. The specs are also
inside the page, so it opens straight from the disk (`file://`) as well as on GitHub
Pages; it loads Vega from a CDN, so it needs a network connection. Each figure's ⋯ menu
saves it as SVG or PNG. `--images` writes all of them to `site/img/` at once, with
vega-cli through Node's `npx` (the first run downloads it and takes a minute or two).

The look is dark, in Catppuccin Mocha, set once at the top of `figures.py`: Bonsai is
always blue, Qwen4 peach, Bonsai's older Q2_0 setup a deep teal and Qwen3.8 27B (in the
cloud) yellow. Colours that share a figure were checked for red-green colour weakness (the
comment above `PARTS` says which Catppuccin pairs look alike). One function per figure, `figNN_name(data) -> spec`.
Figures of the final evaluation round (the suites in `FINAL_SUITES`) use every run of a
cell, repeats included: means are geometric over the runs. The energy figure counts runs
since power logging began (17 Dec) as measured and fills in older ones from each model's
measured average draw. Figure 14 splits bash calls by the programs they ran (`commands`
in steps.csv; a call running several counts for each). Figure 17 sets Qwen3.8 27B,
the full-precision model Bonsai is compressed from, next to the Mac's models: its runs are
in the cloud (`cloud-qwen3.8-27b`), with the Kilo harness instead of Pi, in one session. Figure 18 is the
scoreboard: hidden tests passed and time taken for every cell of the final round.

Read results with the caveats in AGENTS.md: one run is one sample, and the dev runs span
several bonsai versions, llama.cpp builds and weight files, so a change over time is
seldom one cause. Each row names its bonsai version, `llama_server`, `quant` and `profile`.

The write-up's page is built from `docs/blog/post.md` on every push to main (the Pages
workflow runs `tools/gendocs.py`, which calls `tools/blog.py`). `docs/blog/` keeps a copy of
the figures the post shows. After new runs: `python3 tools/figures/figures.py --images`,
then `python3 tools/blog.py --figures` copies them over and builds a preview in
`build/blog/index.html`.
