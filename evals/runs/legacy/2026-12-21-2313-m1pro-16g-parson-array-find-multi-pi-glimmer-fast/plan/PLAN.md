# Plan

Goal:
Work in this repository. Modify only parson.c, parson.h, and tests.c. Do not
change the build system or add dependencies.

Add one function to the public API. Declare it in parson.h next to the other
json_array_* functions and implement it in parson.c:

  int json_array_find(const JSON_Array *array, const JSON_Value *value, size_t *index);

Required semantics:
- Returns 1 if the array contains an element equal to value according to
  json_value_equals, otherwise 0.
- On success, if index is not NULL, writes the position of the first matching
  element to *index. If nothing matches, *index is left unchanged.
- Returns 0 if array or value is NULL. index may be NULL.
- Does not modify the array or the value. The caller keeps ownership of value.
- Keep C89/pedantic compatibility. Do not change existing behavior.

Process:
1. Implement the function.
2. Add tests to tests.c covering: a match at the first position, a match in the
   middle, the first of several matches, no match, an empty array, NULL array,
   NULL value, a NULL index, and equal nested objects and arrays.
3. Run `make test`. If it fails, fix and rerun. Only change the test runner to
   register new tests.
4. Report the changed files and the test output.

Status: done
Next: (none)

## Acceptance criteria
- `json_array_find` declared in parson.h next to the other json_array_* functions and implemented in parson.c, C89/pedantic clean, existing behavior unchanged (T1).
- Returns 1 and writes the first matching position to *index (when non-NULL) on a match; returns 0 and leaves *index unchanged on no match; returns 0 for NULL array or NULL value; index may be NULL (T1-T2).
- Tests cover: match at first position, match in middle, first of several matches, no match, empty array, NULL array, NULL value, NULL index (T1-T2).
- Tests cover equal nested objects and arrays (plus a non-equal nested case) via json_value_equals semantics (T3).
- `make all` (C89 test, C++ test, hash-collision test) passes with the new tests registered (T3).

## Tasks
- [x] T0 - Break the goal into small tasks (planning only)
- [x] T1 - Declare and implement json_array_find; add first smoke test and register it (verify: `make test`)
  - Declaration in parson.h near parson.h:200-215 (json_array_get_* group); implementation in parson.c near parson.c:1526-1565 using json_array_get_count/json_array_get_value/json_value_equals, loop in order, write *index only on match, NULL guards for array/value, C89 declarations at block start.
  - New `test_array_find` in tests.c: forward declaration near tests.c:54-72, call from main near tests.c:104-145, TEST() macro; smoke test: match at first position and a match in the middle, plus one no-match. Free all values; do not free the probe after a find (caller keeps ownership).
- [x] T2 - Extend test_array_find: first of several matches, no match leaves *index unchanged, empty array, NULL array, NULL value, NULL index (verify: `make test`)
  - Extend the same test function only; sentinel *index values prove "unchanged" on no match / NULL cases; NULL index still returns 1 on a match.
- [x] T3 - Extend test_array_find: equal nested objects and arrays (and a non-equal nested case); run full check (verify: `make all`)
  - Build probe values as independently constructed nested objects/arrays so equality comes from json_value_equals, not pointer identity; also check a nested value differing in one field returns 0.

## Policy
- One task per session. Target <= 10% of the context window per task, never more than 20%.
- One task: one function, one test group or one fix, ~10-40 minutes. Size the plan to the goal (one function with tests: 2-4 tasks).
- A task's verify runs what it changed: a task that implements code adds a first test of it (a smoke test is enough).
- Tests run in the task that writes them: register new tests with the runner in that same task.
- Checkpoint with `bonsai checkpoint` after each unit of work and before stopping.

## Handoff
- Read ranges: parson.h:200-215, parson.c:1526-1565, parson.c:2378-2435, tests.c:54-72, tests.c:104-145, tests.c:779-792
- Last evidence: (none)
- Open questions: (none)
