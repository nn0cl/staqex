# LISS-0595 live copy-helper test correction — Phase 1 Red review

## Review Summary

- Scope: review the follow-up Phase 1 correction that directs the copied-root regression test to the live shared helper.
- Canonical documents: [S01–S11](../../specs/unitarity-source-split-guard-compatibility.md), [LISS-0595](../../issues/LISS-0595-unitarity-source-split-guard-compatibility.md), and the [approved correction request](2026-12-03-liss-0595-live-copy-helper-red-correction-request.md).
- Files re-read: the corrected test module, live `tests/liss_0591_guard_support.py`, Active-Red manifest, LISS-0595 issue/spec, request packet, and runtime review routing.
- Changed files for this correction: only the helper binding in the existing `tests/test_liss_0593_guard_composition_red.py` test. The test function and parameter IDs remain unchanged; no fixtures or implementation files changed.
- Findings: the test now imports and calls the live `tests.liss_0591_guard_support` module. The three source shapes remain distinct: parser-only has no facade, `pre` uses historical facade bytes, and `post` starts with the exact current split facade. The post branch's `unitarity_source_shape()` verifies the exact facade and all six successor hashes.
- Scope check: reverting only this binding in memory reproduces the prior accepted test SHA `2669f7a75ea919aec8d9e76de2b6669025879892f41bfeebc63f905c5d67d5d0`, confirming this correction changes no other test bytes.
- Dispositions: correction matches the approved scope. Parser-only and pre-split cases fail at the current unconditional successor copy and post-shape assertion; post-split passes. Active-Red contains exactly those two failure IDs, aligned to the issue's `Phase 1 Red follow-up correction` phase.
- Applicable process lessons: `red-test-must-exercise-live-implementation-boundary` is applied; `active-red-phase-sync-on-correction` is applied; `copied-consumer-root-successor-closure` is preserved by explicit source-shape checks.
- Blockers: human acceptance of the exact test SHA is required. No Phase 2 implementation permission is granted by this review.
- Effective review route: `same_context` from runtime routing, which is weaker than separate-context review. No `[review.large_change]` override is configured. No source-structure budget applies to this test-only correction.

## Verification

- Tested tree: dirty at HEAD `3a2b0bf71528108085ebdce8ce053d647fd5a330`.
- Environment: macOS 27.2.0 arm64, CPython 3.12.6, pytest 9.0.3.
- Exact selector: 2 expected Red / 1 pass. The two failures are only parser-only (missing facade) and pre-split (unapproved post facade) at the live helper's final source-shape assertion. Post-split passes.
- Composition module:
  `python3.12 -m pytest -q tests/test_liss_0593_guard_composition_red.py --tb=short`
  Result: 237 passed / 2 expected Red.
- Inherited consumers:
  `python3.12 -m pytest -q tests/test_liss_0591_guard_migration_red.py tests/test_liss_0592_guard_migration_red.py tests/test_liss_0593_guard_composition_red.py --tb=short`
  Result: 343 passed / 2 expected Red.
- Ruff passed; Active-Red lifecycle passed with 11 entries; document lifecycle passed; `git diff --check` passed.
- Test artifact SHA-256: `ea6a4540bcb9e0520ef449b318997194ad77f40715a2ac128066336cdb3f0a3a`.
- Post-review root blocking and spec verification for this exact artifact: not run yet. The approved request requires those after human acceptance. The previous accepted artifact's root run remains comparative evidence only: 3,464 passed, 11 deselected, 10 failed, 142 errors. No Green or all-blocking claim is made.

## Spec-to-test mapping

| Condition | Evidence |
|---|---|
| Parser-only roots do not gain successor files | `[parser-only]` calls the live copier and currently fails at its unconditional post-shape check. |
| Historical pre-split roots do not gain successor files | `[pre]` uses historical facade bytes and currently fails at the same live post-shape assumption. |
| Exact post-split roots receive the six exact successors | `[post]` passes through live helper and validates full exact shape and hashes. |
| Preserve test identity and predecessor evidence | Existing test node ID, parameter values, historical fixtures, and source were not changed. |

## Review disposition

**Same-context review passed.** This is not human acceptance and does not authorize implementation. Next requested approval: accept the exact Phase 1 Red test artifact SHA above. After acceptance, run the required post-review focused, consumer, adjacent, root blocking, spec, and lifecycle checks before resuming Phase 2.
