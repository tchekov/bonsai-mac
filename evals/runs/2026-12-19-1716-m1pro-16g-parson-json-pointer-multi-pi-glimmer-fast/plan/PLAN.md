# Plan

Goal: RFC 6901 JSON Pointer support in parson: add `json_value_get_pointer` and
`json_value_set_pointer` to the public API (parson.h), implement them in parson.c
(static token-decode / index-parse helpers), and test them in tests.c. Only
parson.c, parson.h, tests.c may change; C89/pedantic; no existing behavior changes.

## Acceptance criteria
- `""` resolves to root; non-empty pointers must start with `/`; tokens split on `/`.
- `~1` decodes to `/`, `~0` to `~`; any other `~` escape is invalid.
- Objects: exact key lookup, empty token addresses empty key.
- Arrays: decimal indices only, no leading zeros except `"0"`; `"-"` invalid for get and set.
- get: borrowed pointer into root, or NULL if missing, malformed, or traversal hits a scalar.
- set: replaces existing value, frees old; never creates missing containers; returns 1 on
  success, 0 for root `""`, malformed, missing path, or non-container parent; success transfers
  ownership of new_value, failure leaves it with the caller.
- All required test cases present (root, nested object, empty key, ~0, ~1, invalid ~ escape,
  array index, leading zero, "-", out of range, scalar traversal, set success, set missing
  parent, set root, ownership on failure); `make test` passes; `make all` passes.

Status: in_progress
Next: T2 - Extend get: array indices (digits only, no leading zeros except "0", "-" invalid, bounds) and scalar/missing traversal returning NULL; add array-index tests

## Tasks
- [x] T0 - Break the goal into small tasks (planning only)
- [x] T1 - Prototypes in parson.h; get for root and object tokens with ~0/~1 decoding; first smoke test (verify: make test)
- [ ] T2 - Extend get: array indices (no leading zeros, "-" invalid, bounds), scalar/missing -> NULL; array-index tests (verify: make test)
- [ ] T3 - Tests for get: root, nested, empty key, ~0, ~1, invalid ~, malformed, missing, out of range, scalar, NULL args (verify: make test)
- [ ] T4 - Implement json_value_set_pointer (walk to parent, existence-checked replace via json_object_set_value / json_array_replace_value); first success test (verify: make test)
- [ ] T5 - Tests for set: missing parent, root "", malformed, "-", leading zero, out of range, non-container parent, ownership on failure/success (verify: make test)
- [ ] T6 - Full check: `make all` (pedantic C89, C++, hash collisions)

## Policy
- One task per session. Target <= 10% of the context window per task, never more than 20%.
- One task: one function, one test group or one fix, ~10-40 minutes. Size the plan to the goal (one function with tests: 2-4 tasks).
- A task's verify runs what it changed: a task that implements code adds a first test of it (a smoke test is enough).
- Tests run in the task that writes them: register new tests with the runner in that same task.
- Checkpoint with `bonsai checkpoint` after each unit of work and before stopping.

## Handoff
- Read ranges: parson.h:240-274, parson.c:1418-1445,1526-1545,1569-1600,1935-1955,2092-2132, tests.c:54-152
- Last evidence: (none)
- Open questions: (none)
- Notes: `json_object_getn_value` (parson.c:630) is length-aware for decoded tokens;
  `json_object_set_value` / `json_array_replace_value` free the old value and reject
  parented new_values, but set_value creates missing keys, so set must pre-check existence.
