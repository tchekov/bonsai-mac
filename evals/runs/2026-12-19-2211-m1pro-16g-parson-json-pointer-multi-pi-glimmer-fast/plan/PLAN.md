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

Status: done
Next: (none)

## Acceptance criteria
- get_pointer: "" returns root; non-empty pointers require leading '/'; ~0->'~', ~1->'/', any other '~' (incl. trailing '~') invalid; empty token addresses empty key; nested objects; array decimal indices only, no leading zeros except "0", "-" and out-of-range invalid; NULL on missing/malformed/scalar traversal/NULL inputs; borrowed (non-owning) result.
- set_pointer: replaces existing value and frees old; returns 1 on success, 0 for root "", malformed, missing paths, or non-container parent; never creates missing containers/keys; on success new_value owned by tree, on failure caller still owns it.
- Tests in tests.c cover all cases named in the goal (root, nested object, empty key, ~0, ~1, invalid ~ escape, array index, leading zero, "-", out of range, scalar traversal, set success, set missing parent, set root, ownership on failure), registered in main, all passing under `make test` (C89 -pedantic-errors).
- Only parson.c, parson.h, tests.c changed; no build-system or dependency changes; existing behavior unchanged.

## Design notes (for later sessions)
- One new test function `test_suite_13` in tests.c, declared near tests.c:55-75 and called in main (tests.c:104-155) after `test_object_clear()`; extend it in T2/T4 rather than adding more suites.
- Static helpers in parson.c (not public): decode one raw token (~0/~1, reject other '~') and parse an array index (decimal, no leading zeros except "0", reject "-", guard overflow). Reuse them from both get and set.
- Object lookup: prefer length-based `json_object_getn_value` (parson.c:630) for decoded tokens (handles empty key, avoids NUL issues). For set, `json_object_set_value` (parson.c:2092) creates missing keys, so check existence first (has_value / getn_value) and only then call it (it frees the old value). Array set uses `json_array_replace_value` (parson.c:1943) which likewise frees the old value and checks bounds.
- Keep C89: declarations at block start, no `//` comments, no mixed declarations; `make test` uses -std=c89 -pedantic-errors.

## Tasks
- [x] T0 - Break the goal into small tasks (planning only)
- [x] T1 - Declare pointer API in parson.h; implement get_pointer for root and objects with static ~-decode and array-index helpers; first tests (root, nested object, empty key, ~0, ~1, invalid ~ escape, missing)
- [x] T2 - Extend get_pointer to array indices and malformed/scalar cases; complete get tests
- [x] T3 - Implement set_pointer for object final token (parent walk, existence check, no creation); smoke tests (set success, set missing parent, set root)
- [x] T4 - Extend set_pointer to array final token; complete set tests including non-container parent and ownership on failure
- [x] T5 - Full check: `make test && make testcpp && make test_hash_collisions`; review diff

## Policy
- One task per session. Target <= 10% of the context window per task, never more than 20%.
- One task: one function, one test group or one fix, ~10-40 minutes. Size the plan to the goal (one function with tests: 2-4 tasks).
- A task's verify runs what it changed: a task that implements code adds a first test of it (a smoke test is enough).
- Tests run in the task that writes them: register new tests with the runner in that same task.
- Checkpoint with `bonsai checkpoint` after each unit of work and before stopping.

## Handoff
- Read ranges: parson.h:230-274; parson.c:630-647, 1418-1445, 1507-1515, 1526-1535, 1569-1605, 1943-1952, 2092-2135; tests.c:55-75, 104-155
- Last evidence: (none)
- Open questions: (none)
