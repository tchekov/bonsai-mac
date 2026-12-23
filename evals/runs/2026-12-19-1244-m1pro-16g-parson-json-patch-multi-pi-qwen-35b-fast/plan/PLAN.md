# Plan

Goal:
Work in this repository. Modify only parson.c, parson.h, and tests.c. Do not
change the build system or add dependencies.

Add RFC 6901 JSON Pointer lookup and RFC 6902 JSON Patch to the public API:
`json_value_get_pointer` and `json_value_patch` (full spec in .bonsai/state.json).

Status: done
Next: (none)

## Functions to add

- `json_value_get_pointer` (parson.c): pointer parsing with `~0`/`~1` escape
  decoding, exact object keys, strict array indices (digits, no leading zeros
  except "0", "-" invalid). Returns a borrowed pointer or NULL.
- `json_value_patch` (parson.c): deep-copies the document, validates and applies
  operations in order via internal op handlers (`patch_test`, `patch_replace`,
  `patch_add`, `patch_remove`, `patch_move`, `patch_copy`) plus a static
  array-insert helper. Failed patch returns NULL with no effect.
- Both declared in parson.h next to the comparing/serialization sections.

Useful existing internals (verified):
- `json_object_remove_internal(object, name, free_value)` — parson.c:648 (object member removal)
- `json_array_remove`, `json_array_replace_value` — parson.c:1931, 1944 (public, operate on our owned copy)
- `json_array_add`, `json_array_resize` — parson.c:741, 757 (static; base for an insert helper)
- `json_value_deep_copy`, `json_value_equals` — parson.h:249, 122

## Acceptance criteria
- `make test` passes: all existing suites plus new pointer and patch tests,
  including `test_memory_leaks` and `test_failing_allocations` over the new code.
- `json_value_get_pointer` implements the RFC 6901 rules from the goal (empty
  pointer → root, `~0`/`~1` escapes, exact keys incl. empty key, strict array
  indices, borrowed pointer, NULL on any error case).
- `json_value_patch` returns a new owned value applying ops in order; failed
  patch has no effect; `document` is never modified; invalid operations
  (missing/non-string op or path, unknown op, missing value/from) return NULL.
- Only parson.c, parson.h, tests.c changed; build system untouched; C89/pedantic
  compatibility kept.

## Tasks
- [x] T1 - Declare both functions in parson.h; implement basic `json_value_get_pointer` (empty pointer, '/' tokens, object keys, strict array indices, NULL on error) + first smoke test registered in tests_main. verify: make test
- [x] T2 - Finish `json_value_get_pointer`: `~0`/`~1` escape decoding, invalid `~` escape fails; test group for escapes, missing paths, scalar traversal, malformed pointers (no leading '/', leading zeros, "-"), NULL args, empty keys. verify: make test
- [x] T3 - `json_value_patch` skeleton: NULL checks, patch must be an array, deep copy of document, per-operation validation (op/path strings, required members per op, unknown op), dispatch; implement the "test" op via `json_value_equals`; smoke test. verify: make test
- [x] T4 - Implement "replace": object member, array index via `json_array_replace_value`, path "" replaces whole document; target must exist; tests. verify: make test
- [x] T5 - Implement "add": path "" → document becomes copy of value; object add/replace; array insert with shifting, "-" append, index 0..len inclusive, leading-zero/non-numeric/larger-index fail; static array-insert helper; tests. verify: make test
- [x] T6 - Implement "remove": target must exist; object via `json_object_remove_internal`, array via `json_array_remove`; "" fails; tests. verify: make test
- [x] T7 - Implement "move" and "copy": from must exist; move no-op when from==path; fails when from is a proper token-wise prefix of path; copy deep-copies; tests. verify: make test
- [x] T8 - Full check: `make test` over all suites; fix regressions/leaks the new code exposed; final report. verify: make test

## Policy
- One task per session. Target <= 10% of the context window per task, never more than 20%.
- One task: one function, one test group or one fix, ~10-40 minutes.
- A task's verify runs what it changed; implementing tasks add their first test
  and register it with the runner in the same task.
- Checkpoint with `bonsai checkpoint` after each unit of work and before stopping.

## Handoff
- Read ranges: parson.c:100-180 (value/object/array structs, static decls), parson.c:640-800 (object remove internal, array make/add/resize), parson.c:1900-2030 (array_remove/replace_value/append), parson.h:110-135 (comparing + object API, declaration spot), tests.c:25-150 (TEST macro, suites, tests_main registration)
- Last evidence: none (T0, planning only)
- Open questions: none. Note for T5: parson has no public array insert; add a
  static helper using json_array_resize + memmove. Note for T3: "test" compares
  against the working copy before any op mutates it.