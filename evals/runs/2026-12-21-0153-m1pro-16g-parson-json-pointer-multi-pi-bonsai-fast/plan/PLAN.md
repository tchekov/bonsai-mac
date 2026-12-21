# Plan

Goal:
Work in this repository. Modify only parson.c, parson.h, and tests.c. Do not
change the build system or add dependencies.

Implement RFC 6901 JSON Pointer support and add it to the public API:

  JSON_Value *json_value_get_pointer(const JSON_Value *root, const char *pointer);
  int json_value_set_pointer(JSON_Value *root, const char *pointer, JSON_Value *new_value);

Required semantics:
- The empty pointer "" resolves to root. Every non-empty pointer starts with '/'.
- Tokens are separated by '/'. In a token, ~1 decodes to '/' and ~0 to '~'. Any
  other '~' escape is invalid.
- Object traversal is by exact key; the empty token addresses the empty key.
- Array traversal accepts decimal indices only, with no leading zeros except "0";
  "-" is invalid for get and set.
- get returns a borrowed pointer into root, or NULL if the path is missing,
  malformed, or traversal reaches a scalar.
- set replaces the existing value at the path and frees the old value. It must not
  create missing containers. It returns 1 on success and 0 for root "", malformed
  pointers, missing paths, or a non-container parent. On success new_value becomes
  owned by the tree; on failure the caller still owns it.
- Keep C89/pedantic compatibility. Do not change existing behavior.

Process:
1. Before editing, write a plan of at most 10 lines naming the functions/files you
   will change.
2. Implement, then add tests to tests.c covering: root, nested object, empty key,
   ~0, ~1, invalid ~ escape, array index, leading zero, "-", out of range, scalar
   traversal, set success, set missing parent, set root, and ownership on failure.
3. Run `make test`. If it fails, fix and rerun. Only change the test runner to
   register new tests.
4. Report the plan, changed files, test output, and any edge case you are unsure
   about.

Status: done
Next: (none)

## Plan (10 lines)
1. parson.h: declare json_value_get_pointer / json_value_set_pointer in the
   "JSON Value" section (after json_value_get_parent, ~line 258).
2. parson.c: implement json_value_get_pointer (append after json_value_equals,
   file end ~line 2494): validate pointer, decode ~1/~0 escapes, walk objects by
   exact key (empty token = empty key), walk arrays by decimal index (no leading
   zeros, "-" invalid), return borrowed value or NULL.
3. parson.c: implement json_value_set_pointer: reuse get to find target, replace +
   free old value, never create containers, ownership rules, return 1/0.
4. tests.c: new test_suite_13 for pointer get + set, registered in tests_main.

## Acceptance criteria
- (T1) `make test` passes with json_value_get_pointer implemented and smoke
  tests: root "" resolves to root; nested object traversal; array index works.
- (T2) get tests pass for: nested object, empty key, ~0, ~1, invalid ~ escape,
  array index, leading zero, "-", out of range, scalar traversal.
- (T3) set implemented with replace + free old + ownership; smoke tests pass
  (set success on nested path, set root "").
- (T4) set tests pass for: success, missing parent, root "", non-container parent,
  ownership on failure.
- (T5) Full `make` (test, testcpp, test_hash_collisions) builds clean under
  -std=c89 -pedantic-errors and all tests pass.

## Tasks
- [x] T0 - Break the goal into small tasks (planning only)
- [x] T1 - prototypes in parson.h; implement json_value_get_pointer (token decode: ~1->/, ~0->~, invalid ~ escape; object traversal incl. empty key; array traversal: digits, no leading zeros, "-" invalid, out of range); first smoke tests (root "", nested object, array index)
- [x] T2 - tests for get: nested object, empty key, ~0, ~1, invalid ~ escape, array index, leading zero, "-", out of range, scalar traversal
- [x] T3 - implement json_value_set_pointer: replace value at path, free old value, never create missing containers; ownership rules (new_value owned by tree on success, caller keeps it on failure); first smoke tests (set success nested path, set root "")
- [x] T4 - tests for set: success, missing parent, root "", non-container parent, ownership on failure (caller still owns value)
- [x] T5 - full check: run all build/test targets (make: test, testcpp, test_hash_collisions); confirm C89/pedantic build is clean and nothing else changed

## Policy
- One task per session. Target <= 10% of the context window per task, never more than 20%.
- One task: one function, one test group or one fix, ~10-40 minutes. Size the plan to the goal (one function with tests: 2-4 tasks).
- A task's verify runs what it changed: a task that implements code adds a first test of it (a smoke test is enough).
- Tests run in the task that writes them: register new tests with the runner in that same task.
- Checkpoint with `bonsai checkpoint` after each unit of work and before stopping.

## Handoff
- Read ranges: parson.c:1418-1460 (json_object_get_value), parson.c:1717-1760 (json_value_deep_copy), parson.c:2378-2494 (json_value_equals, file end), parson.h:240-260 (JSON Value section), tests.c:41-66 (TEST macro + suite declarations), tests.c:107-152 (tests_main registration), tests.c:630-680 (end of test suites).
- Last evidence: (none)
- Open questions: (none)
