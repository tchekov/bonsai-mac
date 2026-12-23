# Plan

Goal:
Add RFC 6901 JSON Pointer lookup and RFC 6902 JSON Patch to the public API in
`parson.h` / `parson.c`, with tests in `tests.c`. Modify only those three files;
no build-system changes, no new dependencies, C89/pedantic compatible.

Functions to add (public):
- `JSON_Value *json_value_get_pointer(const JSON_Value *root, const char *pointer);`
- `JSON_Value *json_value_patch(const JSON_Value *document, const JSON_Value *patch);`

Design notes for implementers:
- `json_value_get_pointer`: walk token by token; decode `~1`->`/` and `~0`->`~`
  only (other `~` escapes invalid); object lookup by exact key (empty token = empty
  key); arrays accept decimal indices only, no leading zeros except `"0"`, `-`
  invalid; `""` resolves to root; non-empty pointer must start with `/`; return a
  borrowed pointer into `root`, or `NULL` on NULL root/pointer, missing path,
  malformed pointer, or traversal into a scalar.
- `json_value_patch`: work only on a deep copy of `document` (atomicity: free the
  working copy and return `NULL` on any failure; `document` never touched). Validate
  each operation's shape (string `op`/`path`, known op, `value` for add/replace/test,
  `from` for move/copy) before applying it. Resolve the parent pointer (path up to
  the last `/`) with `json_value_get_pointer`, then act on the decoded last token:
  object set/remove, array insert/remove/replace. `add` to an array accepts index
  0..length or `-`; `move` needs an extract-without-free helper and a token-wise
  proper-prefix check; `copy` deep-copies the source before adding; `test` uses
  `json_value_equals`. Root path `""` for add/replace replaces the whole result.

Status: in_progress
Next: T1 - Declare both public functions in parson.h; implement json_value_get_pointer with static helpers (decode one token validating ~0/~1 only; parse array index rejecting '-', leading zeros, non-digits, overflow); smoke tests test_pointer_basic registered in main

## Acceptance criteria
- `json_value_get_pointer` returns root for `""`, borrowed values for valid object/array paths, and `NULL` for NULL inputs, missing/malformed paths, bad escapes, leading-zero/`-` array indices, and scalar traversal.
- `json_value_patch` returns a new deep-copied document with all operations applied in order, or `NULL` (with `document` unchanged) if `document`/`patch` is NULL, `patch` is not an array, or any operation is invalid or fails.
- `add`/`remove`/`replace`/`move`/`copy`/`test` behave per the goal, including root paths, array insertion/append, `from == path` no-op, and rejection of moving a value into its own child.
- `make test` passes; final task also passes `make testcpp` and `make test_hash_collisions` (C89/pedantic).
- Only `parson.c`, `parson.h`, `tests.c` change; existing behavior unchanged.

## Tasks
- [x] T0 - Break the goal into small tasks (planning only)
- [ ] T1 - Declare both public functions in parson.h; implement json_value_get_pointer with static helpers (decode one token validating ~0/~1 only; parse array index rejecting '-', leading zeros, non-digits, overflow); smoke tests test_pointer_basic registered in main
- [ ] T2 - Tests for json_value_get_pointer: escapes (~0, ~1, invalid ~2, trailing ~), empty key, nested object/array, leading zero, '-', out-of-range, missing key, scalar traversal, NULL root/pointer, non-'/' first char, borrowed result
- [ ] T3 - Implement json_value_patch framework and add op: deep copy of document, iterate patch array, validate op shape (op/path strings, unknown op, value for add/replace/test, from for move/copy) before applying, dispatch; add helper resolving parent pointer + decoded last token, object set via deep copy, array insert/append (index 0..length or '-'), root path replaces whole result; on any failure free working copy and return NULL; first add tests registered
- [ ] T4 - Implement remove and replace ops in json_value_patch: remove requires existing target (array shifts left, '' fails); replace requires existing target, path '' replaces whole document; reuse parent/last-token resolution; tests for both ops registered
- [ ] T5 - Implement move and copy ops: static take helpers extracting a value from object/array without freeing; move removes then adds with add semantics, from==path is no-op, proper token-prefix from->path fails; copy deep-copies source then adds; tests registered
- [ ] T6 - Implement test op (target must exist and json_value_equals value, else whole patch fails); audit op-shape validation and atomicity: NULL document/patch, non-array patch, non-object op, missing/non-string op/path/value/from, unknown op; tests proving a failed multi-op patch returns NULL and leaves document unchanged
- [ ] T7 - Comprehensive patch tests: escapes in paths, array insert/append boundaries (leading zero, non-numeric, out-of-range), move into own child, copy independence from source, multi-op ordering, extra members ignored, document unchanged on success and failure; then full check

## Policy
- One task per session. Target <= 10% of the context window per task, never more than 20%.
- One task: one function, one test group or one fix, ~10-40 minutes. Size the plan to the goal (one function with tests: 2-4 tasks).
- A task's verify runs what it changed: a task that implements code adds a first test of it (a smoke test is enough).
- Tests run in the task that writes them: register new tests with the runner in that same task.
- Checkpoint with `bonsai checkpoint` after each unit of work and before stopping.

## Handoff
- Read ranges: parson.h:115-135; parson.c:630-680, 729-785, 1569-1590, 1717-1800, 1931-1960, 2025-2060, 2092-2130, 2291-2310, 2378-2450; tests.c:54-72, 103-150
- Last evidence: (none)
- Open questions: (none)
