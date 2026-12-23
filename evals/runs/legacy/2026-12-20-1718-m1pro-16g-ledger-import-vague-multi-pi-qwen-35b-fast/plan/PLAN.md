# Plan

Goal:
Work in this repository. Since we told people they can bring their bank
statements into ledger, the import has become the main complaint: it falls
over on most of the files people actually have. Two of them are in samples/.
Please sort out the import so people can use it with their real exports.
They should be able to just run `python3 ledger.py import <file>`, without
options.

Status: in_progress
Next: T0 - Break the goal into small tasks

## Acceptance criteria
- (T0: derive these from the goal)

## Tasks
- [ ] T0 - Break the goal into small tasks (planning only)

## Policy
- One task per session. Target <= 10% of the context window per task, never more than 20%.
- One task: one function, one test group or one fix, ~10-40 minutes. Size the plan to the goal (one function with tests: 2-4 tasks).
- A task's verify runs what it changed: a task that implements code adds a first test of it (a smoke test is enough).
- Tests run in the task that writes them: register new tests with the runner in that same task.
- Checkpoint with `bonsai checkpoint` after each unit of work and before stopping.

## Handoff
- Read ranges: (none)
- Last evidence: (none)
- Open questions: (none)
