# Plan

Goal:
Work in this repository. Modify only parson.c, parson.h, and tests.c. Do not
change the build system or add dependencies.

Add RFC 6901 JSON Pointer lookup and RFC 6902 JSON Patch to the public API.
Declare both in parson.h and implement them in parson.c:

  JSON_Value *json_value_get_pointer(const JSON_Value *root, const char *pointer);
  JSON_Value *json_value_patch(const JSON_Value *document, const JSON_Value *patch);

JSON Pointer (json_value_get_pointer):
- The empty pointer "" resolves to root. Every non-empty pointer starts with '/'.
- Tokens are separated by '/'. In a token, ~1 decodes to '/' and ~0 to '~'. Any
  other '~' escape is invalid.
- Object traversal is by exact key; the empty token addresses the empty key.
- Array traversal accepts decimal indices only, with no leading zeros except "0".
  "-" is invalid here.
- Returns a borrowed pointer into root, or NULL if root or pointer is NULL, or the
  path is missing, malformed, or traversal reaches a scalar.

JSON Patch (json_value_patch):
- Returns a NEW value: a deep copy of document with every operation of patch
  applied in order. The caller owns the result. document is never modified.
- Returns NULL if document or patch is NULL, patch is not an array, any operation
  is invalid, or any operation fails. A failed patch has no effect at all.
- Each operation is an object with string members "op" and "path". Members that
  are not used by the operation are ignored. An operation is invalid if "op" or
  "path" is missing or not a string, if op is unknown, if "value" is missing for
  add/replace/test, or if "from" is missing or not a string for move/copy.
- "add": if path is "", the result becomes a copy of value.
  Otherwise the parent of the target must exist and be an object or an array.
  For an object, the member is added or replaced. For an array, the last token is
  an index from 0 to the array length (inclusive; equal to the length appends) or
  "-" (appends); the value is inserted there and later elements shift right.
  A larger index, a leading zero or a non-numeric token fails.
- "remove": the target must exist; it is removed (array elements shift left).
  Removing "" fails.
- "replace": the target must exist; its value is replaced. path ""
  replaces the whole document.
- "move": the value at from must exist. It is removed from there and
  added at path (with "add" semantics). from equal to path is a no-op. Moving a
  value into one of its own children (from is a proper prefix of path, token by
  token) fails.
- "copy": the value at from must exist; a deep copy of it is added
  at path (with "add" semantics).
- "test": the target must exist and be equal to value according to
  json_value_equals; otherwise the whole patch fails.
- Keep C89/pedantic compatibility. Do not change existing behavior.

Process:
1. Before editing, write a plan naming the functions you will add.
2. Implement, then add tests to tests.c covering every operation, the error cases
   above, escapes, array insertion and append, and that document is unchanged.
3. Run `make test`. If it fails, fix and rerun. Only change the test runner to
   register new tests.
4. Report the plan, changed files, test output, and any edge case you are unsure
   about.

Status: done
Next: (none)

## Acceptance criteria
- parson.h declares json_value_get_pointer and json_value_patch.
- json_value_get_pointer resolves RFC 6901 pointers: "" -> root, ~0/~1 escapes,
  empty key, array indices without leading zeros, NULL/malformed/missing/scalar -> NULL.
- json_value_patch returns a NEW deep copy of document with all patch ops applied;
  document is never modified; any invalid or failing op returns NULL with no effect.
- All ops supported: add, remove, replace, move, copy, test, including "" path,
  array insert/append/shift, move no-op and into-own-child rejection, and test via
  json_value_equals.
- tests.c covers every op, error cases, escapes, array insertion/append, and
  document immutability; all new tests are registered in tests_main.
- `make test` passes with -std=c89 -pedantic-errors; no existing behavior changed;
  only parson.c, parson.h, tests.c modified.

## Tasks
- [x] T0 - Break the goal into small tasks (planning only)
- [x] T1 - parson.h declarations + pointer token decoder + json_value_get_pointer root case; smoke test (verify: make test)
- [x] T2 - get_pointer: object traversal with ~0/~1 escapes, empty key; tests (verify: make test)
- [x] T3 - get_pointer: array indices (digits, no leading zeros, no '-'), scalar/NULL/malformed errors; tests (verify: make test)
- [x] T4 - patch skeleton: validation, deep copy, op loop, op-object validation, target-parent helper; stub ops; smoke test (verify: make test)
- [x] T5 - patch op 'add' into objects + empty path replaces root; first test (verify: make test)
- [x] T6 - patch op 'add' into arrays: insert at index with shift + '-' append; first test (verify: make test)
- [x] T7 - tests for 'add' error cases; document unchanged on failure (verify: make test)
- [x] T8 - patch op 'remove'; first test (verify: make test)
- [x] T9 - patch op 'replace' incl. "" path; tests (verify: make test)
- [x] T10 - patch op 'test' via json_value_equals; tests (verify: make test)
- [x] T11 - patch op 'copy'; tests (verify: make test)
- [x] T12 - patch op 'move' incl. no-op and prefix check; tests (verify: make test)
- [x] T13 - tests for op validation (missing/non-string members, unknown op); memory-leak sanity (verify: make test)
- [x] T14 - full check: make test (all suites), fix fallout (verify: make test)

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
