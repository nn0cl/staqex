# LISS-0608: running a `.sqx` file by relative path fails the canonical authority check

- Status: done (2026-12-27). Merged into main with [PR #641](https://github.com/nn0cl/staqex/pull/641) (merge commit `6a05de6c`) on the human's instruction, after its three CI checks passed. The plan was approved on 2026-12-26.
- Priority P1, size S. Feature Path (bug fix). Found 2026-12-26.

## Problem

`python3 -m compiler.staqex run examples/basics/B16_effect_marking/effect_marking.sqx` fails with `E_EVALUATOR_CANONICAL_AUTHORITY: semantic source identity does not match the local compiler`; `inspect` fails the same way with a traceback. The absolute path works. The failure also occurs at v0.2.0 (`f10f9dfd`).

## Cause

`compile_path` in `compiler/staqex/compilation/entrypoints.py` records `source_id=str(path)` as given. `_validate_canonical_semantic_ir` in `compiler/staqex/runtime/evaluator_canonical.py` accepts only an absolute `.sqx` path, `sqx` or `<memory>`.

## Acceptance

- Given a `.sqx` entry file referred to by a relative path, when `run` or `inspect` executes it, then it succeeds with the same output as with the absolute path.
- The same holds for the Host and `run.py` entry points that call `compile_path`.
- A semantic input whose source identity is neither an absolute `.sqx` path nor an in-memory identity is still rejected.

## Plan

1. Red: tests for the three clauses above.
2. Green: record the resolved path (`str(path.resolve())`) in `compile_path`. The authority check is not loosened.
3. Verify: focused tests, consumers of `compile_path`, all blocking suites.

## Effect of the change

`source_id` in diagnostics and provenance becomes absolute for relative input. `realization_artifact` already converts paths under the current directory back to relative ones.

## Blocker found during implementation (2026-12-26, resolved)

The history tests then in the blocking suite required `compiler/staqex/` to match earlier source bytes, so the one-line change failed them. LISS-0609 (ADR 0230) removed those comparisons from the live tree. The earlier plan step to update a SHA pin was wrong and is removed.

## Result (2026-12-27)

- Red on main `80fd89ad` without the fix: 4 failed, 3 passed. Green with it: 7 passed.
- All 100 `.sqx` files under `examples/` with `check`, `dag`, `emit-qasm`, `run --seed 0` and `inspect --seed 0`: relative and absolute paths gave the same exit code and output in all 500 cases. `check`, `dag` and `emit-qasm` output is the same as before the fix.
- At `0b95b047`, macOS arm64, Python 3.12.6: 13 repository sanity steps passed, spec verification 161/161, `pytest tests/` 3,126 passed in 6 min 38 s, PR-only trace check passed.

Found outside this Issue: with absolute paths too, `inspect` ends in a traceback for some example files, and so does `run` on `examples/showcase/S01_quantum_disaster_response/protocol/compose.sqx`. Before this fix the relative path stopped earlier, so these were not visible there.

2026-12-27. Process review: no operating-contract deviation or operational problem found.
