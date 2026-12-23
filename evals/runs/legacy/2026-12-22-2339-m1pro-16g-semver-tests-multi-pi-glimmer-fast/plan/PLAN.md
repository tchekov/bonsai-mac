# Plan

Goal:
Work in this repository. semver.py (semantic versions and npm-style ranges,
described in README.md) is used in production but has no tests at all.
Write its test suite.

- Put the tests in tests/, as unittest test files named tests/test_*.py;
  `make test` runs them. Python 3.9, standard library only.
- Test the behaviour README.md describes, through the module's public API
  (Version, Range, max_satisfying, min_satisfying): parsing and what it
  rejects, precedence, bump, every kind of range and comparator, the
  prerelease rule, and picking versions.
- The suite must pass on semver.py as it is now. Do not change semver.py or
  README.md. If you think the code disagrees with README.md, note it in
  your report and leave the test out.
- Don't read semver.py's source from the tests (no inspect, no opening the
  file): test what the code does.

How good the suite is will be measured by how many deliberately introduced
bugs in semver.py it catches: small changes such as a wrong comparison, an
off-by-one bound or a missing rule, each of which breaks a rule written in
README.md. Tests that fail on the unchanged module don't count.

Status: done
Next: (none)

## Acceptance criteria
- `make test` passes on the unchanged semver.py (Python 3.9, stdlib only).
- Tests live only in tests/test_*.py (unittest discover picks them up;
  no registration step needed) and use only the public API
  (Version, Range, max_satisfying, min_satisfying); no inspect / no
  opening semver.py from tests.
- Coverage of README.md: valid parsing and round-trips; every documented
  rejection; precedence (numeric, prerelease vs release, identifier-wise,
  build ignored, hash); bump for all five parts incl. prerelease-of-base
  and build dropping; every comparator incl. partials/wildcards, ~, ^,
  hyphen ranges, empty set/range, || sets; malformed ranges; the
  prerelease same-major.minor.patch rule; max/min_satisfying picking,
  None, invalid-string skipping, first-wins on build-only ties.
- Boundaries are probed on both sides (inclusive/exclusive ends, e.g.
  1.2.3 vs 1.3.0 for ~1.2.3) so off-by-one and wrong-comparison mutants
  are caught.
- semver.py and README.md are unchanged (git status clean apart from
  tests/ and .bonsai/).

## Tasks
- [x] T0 - Break the goal into small tasks (planning only)
- [x] T1 - tests/test_version_parse.py: valid parsing, str/repr round-trip, constructor attributes
- [x] T2 - tests/test_version_parse_reject.py: parse and constructor rejections
- [x] T3 - tests/test_version_compare.py: precedence, compare(), string/other comparisons, build-ignored hash
- [x] T4 - tests/test_version_bump.py: all five bump parts, prerelease special cases, build dropped
- [x] T5 - tests/test_range_basic.py: = > >= < <= bare comparators, `in` and contains(), empty range/set
- [x] T6 - tests/test_range_partial.py: partials and wildcards for every operator, >=*/<=*/>* /<*
- [x] T7 - tests/test_range_tilde_caret.py: ~ and ^ expansions incl. 0.x and partial bases
- [x] T8 - tests/test_range_hyphen.py: hyphen ranges, partial upper bound, A - *, lower-bound padding
- [x] T9 - tests/test_range_malformed.py: malformed ranges raise ValueError, unparseable version argument
- [x] T10 - tests/test_range_prerelease.py: prerelease rule - same major.minor.patch gate, per-set, ^1.2.0 excludes all
- [x] T11 - tests/test_satisfying.py: max_satisfying/min_satisfying - picking, None, skipping invalid, first-wins on build ties
- [x] T12 - Final sweep: cross-cutting README examples and interactions; full check

## Policy
- One task per session. Target <= 10% of the context window per task, never more than 20%.
- One task: one function, one test group or one fix, ~10-40 minutes. Size the plan to the goal (one function with tests: 2-4 tasks).
- A task's verify runs what it changed: a task that implements code adds a first test of it (a smoke test is enough).
- Tests run in the task that writes them: register new tests with the runner in that same task.
- Checkpoint with `bonsai checkpoint` after each unit of work and before stopping.

## Handoff
- Read ranges: README.md:1-108, Makefile:1-6 (T0 scoping only)
- Last evidence: (none)
- Open questions: (none)
