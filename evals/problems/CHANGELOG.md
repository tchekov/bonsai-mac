# Problems: versions

All problems share one version, recorded in each run's `run.json` (`problems`).
Any change to a prompt, a check or a source raises the minor version. Runs of a
problem named under a version don't compare with its older runs; the other
problems' do.

## 1.1 (2026-12-22)

Five prompts told the agent how to work, not just what to deliver. Now they only
ask for tests and a passing `make test`. Checks and sources are unchanged.

- **parson-array-find, parson-json-pointer, parson-json-patch:** the "Process"
  section is gone: write a plan first (not in array-find), a list of the cases to
  test, run, fix, report. The lists named most of what the hidden tests check.
- **orderdesk-refactor:** the same, with the order in which to build the modules,
  a test file for each and two tests to write. "Read it and
  tests/test_orderdesk.py first" is gone too.
- **sqlite-reports:** no more "Check each report's result on velo.db before
  moving on."

No run had used v1.1 when it was made, so what the hints were worth is not
measured. The affected runs were not repeated (about 24 hours for Bonsai and
Qwen4) because a v2.0 is planned.

## 1.0 (until 2026-12-22)

The problems of every run whose `run.json` names no version, including the final
round of Bonsai and Qwen4, `16g-repeats`, the Muse trial and
`cloud-qwen3.8-27b-kilo`. The hints were the same for every model, so they don't
favour one, but the scores may be higher than without them. Development runs
(`runs/dev/`) partly used earlier wordings.
