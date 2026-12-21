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

Plan (<=10 lines):
1. parson.h: declare json_value_get_pointer, json_value_set_pointer.
2. parson.c: static helper decodes the next pointer token ('~1'->'/',
   '~0'->'~', other '~' invalid); used by get and set.
3. parson.c: json_value_get_pointer walks the tree; "" -> root; object by
   exact key (incl. empty key); array by strict decimal index (no leading
   zeros except "0", "-" invalid, overflow-safe); scalar parent -> NULL.
4. parson.c: json_value_set_pointer replaces an existing value in place
   (json_object_set_value / json_array_replace_value free the old value);
   returns 0 for root "", malformed, missing path or non-container parent;
   new_value stays caller-owned on failure.
5. tests.c: new test functions registered in main; coverage per goal.

## Acceptance criteria
- `make test` passes with the pointer tests added; no other behavior changes.
- get: root, nested object, empty key, ~0, ~1, invalid ~, array index,
  leading zero, "-", out of range, scalar traversal all behave per RFC 6901.
- set: success (object and array), missing parent, set root, ownership on
  failure; frees old value on success.
- Only parson.c, parson.h, tests.c changed; C89/pedantic clean.

## Tasks
- [x] T0 - Break the goal into small tasks (planning only; no source edits)
- [x] T1 - prototypes in parson.h; static token decoder (~1/~0/invalid ~); get: root "" + object traversal; smoke tests (root, nested object, empty key) + register in tests.c runner. verify: make test
- [x] T2 - get: array traversal with strict index validation (decimal only, no leading zeros except 0, '-' invalid, overflow-safe), scalar parent -> NULL; tests: array index, leading zero, '-', out of range, scalar, invalid ~. verify: make test
- [x] T3 - implement set: root ""/malformed -> 0, existing-container parent, path must exist, replace + free old, ownership on failure; smoke tests: set success, missing parent, set root, ownership on failure. verify: make test
- [x] T4 - complete set tests (nested object/array success, missing key, missing index, malformed pointer) + full check. verify: make test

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
