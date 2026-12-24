# Problems: versions

All problems share one version, recorded in each run's `run.json` (`problems`).
Any change to a prompt, a check or a source raises the minor version. Runs of a
problem named under a version don't compare with its older runs; the other
problems' do.

## 2.0 (unreleased)

v1.1 could no longer tell the local models apart: most checks never failed. v2.0 asks for
the hardest job a model can do on a 16 GB Mac.

- **Four large jobs:** airtime, waterbook, uplink and calendar-rules. Each has eight
  milestones or levels that get harder. A run ends when the agent says it is finished,
  after 16 hours at the latest.
- **Two new probes:** kennel (find and fix a bug) and sightings (a request with a wrong
  assumption). They count requirements, 4 and 7. What the untouched project can do already is
  a guard: it gives no point, and when it breaks, the result is 0.
- **Kept:** ledger-import and sales-report, now in one session each, and
  parson-array-find as a test of the setup. Their older runs in the same mode still
  compare. ledger-import was called ledger-import-vague until 0.8.0 of bonsai.
- **sales-report's checks accept a second way of counting.** Five order lines stand in the data twice,
  written a little differently. Counting them once failed 11 of 25 checks before; now it passes
  when all figures follow it. Four of the 14 runs up to 24 December 2026 did that. The other ten
  keep their score.
- **Retired** to `legacy/`: parson-json-pointer, parson-json-patch, orderdesk-refactor,
  sqlite-reports, semver-tests and signup-a11y.

The checks of kennel, sightings and sales-report changed after the first round of 16g-probes on
24 December 2026. The prompts and sources didn't, so those runs only need `bonsai eval check`
to score them again, not a new run.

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
(before 14 December 2026) partly used earlier wordings.
