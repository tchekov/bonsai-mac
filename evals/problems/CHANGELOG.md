# Problems: versions

All problems share one version, recorded in each run's `run.json` (`problems`).
Any change to a prompt, a check or a source raises the minor version. Runs of a
problem named under a version don't compare with its older runs; the other
problems' do.

## 2.1 (unreleased)

The large jobs of v2.0 took 38 to 50 hours per model, and the first hours of a job went into parts that say
little about it. v2.1 asks the same questions in 4, 8 or 16 hours.

- **airtime starts with shows, slots and the view of a day done,** in 228 lines that don't prepare for what
  comes. Six milestones are left. The two finished parts are guards: when one breaks, the result is 0.
- **uplink starts with a simple codec:** 4.6 bytes per reading instead of 15. The three easiest levels are
  gone, and the old levels 4 to 8 are now 1 to 5.
- **calendar-rules starts with tags and masking done,** as guards. Six milestones are left.
- **calendar-rules builds its test helper in `build/`,** not next to the tests. Agents took the compiled
  `test/run-test` for a script and printed it, which ended 22 of Glimmer's 49 sessions.
- **In calendar-rules, finishing one feature no longer costs another.** Seven cases need two features. They were
  skipped until both worked, and in Glimmer's run two of them then took a milestone away. They are a check of
  their own now, which doesn't count.
- **waterbook** still starts from nothing.
- **A share in percent stands next to the milestones or the level.** For milestones it is the hidden tests
  passed, without those that pass at the start, and every milestone weighs the same. For uplink it is the way
  from the first codec to the last level, counted so that halving the size is always worth the same.
- **The prompts of all four** say what is done already. "After 16 hours at the latest" is now "or when the time is
  up", and "only when it works completely" is "fully only when it works completely".
- **Limits:** the suites give waterbook 2.25 hours, airtime 3 or 6, uplink 3 or 4 and calendar-rules 5.5. In runs
  that may take longer than 3 hours, the report also has the result after 3 hours.
- **Retired** to `legacy/`: kennel and sales-report. parson-array-find stays as a quick test of the setup.

- **ledger-import has 18 checks instead of 20.** Importing the same file twice and the message for a missing file
  are gone: the prompt asks for neither, and all 11 runs so far failed both. So those runs pass as many checks as
  before, only out of 18: 14, 15 and 17 for Bonsai, Qwen 35B and Glimmer in one session. Their reports still
  say 20. The prompt and the source are the same.

Runs of the four large jobs on v2.0 don't compare with v2.1. Those of sightings do, because it hasn't changed, and those
of ledger-import by the number of checks passed. No run was repeated.

## 2.0 (2026-12-23)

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
