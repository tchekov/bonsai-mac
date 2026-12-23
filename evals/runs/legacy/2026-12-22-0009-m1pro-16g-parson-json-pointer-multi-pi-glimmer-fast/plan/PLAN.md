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

## Implementation notes (from inspection, for T1/T3)

- Internal structs: parson.c:126-155 (json_value_t/object_t/array_t); object lookup
  is length-based via json_object_getn_value (parson.c:630), so decoded empty keys
  and '~' escapes work if the decoded token is passed as a C string.
- Reuse json_object_set_value (parson.c:2092, replaces + frees old, rejects
  parented values) and json_array_replace_value (parson.c:1943, same contract) for
  set -- but pre-check existence first, since json_object_set_value would create a
  missing key. Walk to the parent container, then do the final replace; that keeps
  failure atomic and preserves caller ownership of new_value.
- Decoded tokens may be shorter than the raw slice, so helpers should decode a
  token slice into a freshly allocated string (parson_malloc) and free it after
  lookup, or decode in place with a length-aware helper. Array indices: digits
  only, no leading zeros except "0", reject "-", empty and overflow, then bounds-
  check against json_array_get_count.
- Tests: tests.c main() (tests.c:104-150) registers test_suite_* functions; add
  test_pointer_get_basic / test_pointer_set_basic declarations and calls there.

Status: done
Next: (none)

## Acceptance criteria
- `make test` passes (C89, -Wall -Wextra -pedantic-errors) with new pointer tests
  covering root, nested object, empty key, ~0, ~1, invalid ~ escape, array index,
  leading zero, "-", out of range, scalar traversal.
- `json_value_set_pointer` covers set success (object + array), set missing parent,
  set root (returns 0), missing final key/index, non-container parent, malformed,
  and ownership retained on failure; on success the old value is freed and the new
  value is owned by the tree.
- Only parson.c, parson.h, tests.c change; no build-system or dependency changes;
  existing tests still pass; `make` (test + testcpp + test_hash_collisions) passes.

## Tasks
- [x] T0 - Break the goal into small tasks (planning only)
- [x] T1 - Declare pointer API in parson.h; static helpers + json_value_get_pointer; first test test_pointer_get_basic registered in main (verify: make test)
- [x] T2 - json_value_get_pointer error-case tests: invalid ~, non-'/' prefix, missing, leading zero, '-', out of range, scalar, NULL (verify: make test)
- [x] T3 - Implement json_value_set_pointer (parent walk, existence-checked replace, no creation); first test test_pointer_set_basic registered in main (verify: make test)
- [x] T4 - json_value_set_pointer failure tests: missing parent/final, non-container parent, malformed, '-', leading zero, scalar, ownership on failure (verify: make test)
- [x] T5 - Full check: clean build of all targets (verify: make clean; make)

## Policy
- One task per session. Target <= 10% of the context window per task, never more than 20%.
- One task: one function, one test group or one fix, ~10-40 minutes. Size the plan to the goal (one function with tests: 2-4 tasks).
- A task's verify runs what it changed: a task that implements code adds a first test of it (a smoke test is enough).
- Tests run in the task that writes them: register new tests with the runner in that same task.
- Checkpoint with `bonsai checkpoint` after each unit of work and before stopping.

## Handoff
- Read ranges: parson.h:240-274; parson.c:126-155, 594-650, 1600-1620, 1943-1955, 2090-2130; tests.c:50-150; Makefile:1-24
- Last evidence: (none)
- Open questions: (none)
