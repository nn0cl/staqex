# LISS-0595 copied-root helper scope correction — Phase 1 Red review

## Review Summary

- Scope: review the bounded Phase 1 Red correction for `copy_parser_dependencies()` source-shape selection.
- Canonical documents: [S01–S11 specification](../../specs/unitarity-source-split-guard-compatibility.md), [LISS-0595](../../issues/LISS-0595-unitarity-source-split-guard-compatibility.md), and the [approved correction request](2026-12-03-liss-0595-copy-helper-scope-correction-request.md).
- Files re-read: `tests/test_liss_0593_guard_composition_red.py`, `tests/liss_0591_guard_support.py`, `docs/testing/active-red-tests.toml`, and the cited specification and issue.
- Changed files for this correction: the existing LISS-0593 composition test module, Active-Red manifest, and LISS-0595 issue record. No production implementation was changed for this correction.
- Findings: the new parameterized test constructs three distinct destination states: parser-only, the exact historical facade, and the exact current split facade. It requires successful copy completion with no successor files for the first two and all six hash-pinned successors plus a post-shape assertion for the third.
- Dispositions: accepted test construction is consistent with the approved bounded scope. Existing test node IDs and historical fixtures are preserved. The Active-Red lifecycle phase now matches the issue's current `Phase 1 Red correction` phase.
- Applicable process lessons: `copied-consumer-root-successor-closure` is applied by explicitly constructing and checking pre/post source shapes; historical fixture/hash stability remains in force. The new test does not weaken or normalize existing guard behavior.
- Process lesson recorded: when reopening a bounded Red correction, keep all issue Active-Red phases synchronized and run the lifecycle checker before review.
- Blockers: human acceptance of the exact test artifact SHA is still required. Implementation remains disallowed until that acceptance; the already-recorded Phase 2 approval stays paused pending the post-review checks.
- Effective review route: `same_context`, as configured in `docs/collaboration/runtime-routing.toml`; the route is weaker than separate-context review. No `[review.large_change]` override is configured. This is a test-only correction and creates no source-structure budget disposition.

## Verification

- Tested tree: dirty at HEAD `3a2b0bf71528108085ebdce8ce053d647fd5a330`.
- Environment: macOS 27.2.0 arm64, CPython 3.12.6, pytest 9.0.3.
- Exact correction test:
  `python3.12 -m pytest -q tests/test_liss_0593_guard_composition_red.py::test_g05_copy_parser_dependencies_projects_only_matching_unitarity_shape --tb=short`
  Result: 2 expected Red / 1 pass. The two failures are `[parser-only]` (`unitarity facade missing`) and `[pre]` (`unapproved unitarity facade bytes`), both at the current unconditional successor copy followed by a required post-shape assertion.
- Focused composition module:
  `python3.12 -m pytest -q tests/test_liss_0593_guard_composition_red.py --tb=short`
  Result: 237 passed / 2 expected Red; only the two new cases failed.
- Inherited consumers:
  `python3.12 -m pytest -q tests/test_liss_0591_guard_migration_red.py tests/test_liss_0592_guard_migration_red.py tests/test_liss_0593_guard_composition_red.py --tb=short`
  Result: 343 passed / 2 expected Red; only the two new cases failed. No prior known failure category appeared in this run.
- Ruff: passed. `scripts/check-test-lifecycle.py --root . --as-of 2026-12-03`: passed with 11 active entries. `git diff --check`: passed.
- Document lifecycle check: passed (`1 register`).
- Test artifact SHA-256: `2669f7a75ea919aec8d9e76de2b6669025879892f41bfeebc63f905c5d67d5d0`.
- Root blocking suite and spec-verification suite: not run in this test-review step; the approved request requires those post-review checks after human acceptance and before Phase 2 resumes. No Green or all-blocking claim is made.

## Spec-to-test mapping and result

| Approved condition | Test evidence |
|---|---|
| Parser-only and non-post roots do not receive orphan successors | `...[parser-only]` and `...[pre]`; both currently fail at the known unconditional composition. |
| Exact post-split facade receives all six exact successors | `...[post]`; passes and validates the full post-source shape, including hashes. |
| Preserve old node IDs and historical evidence | No existing test IDs or fixtures changed in this correction. |

## Review disposition

**Same-context review passed.** This is not Adjudicator acceptance or implementation approval. Next approval requested: acceptance of the exact Phase 1 Red artifact SHA above. After that, run the focused, inherited consumer, adjacent, root blocking, spec, and lifecycle checks required by the approved packet before resuming Phase 2.

## Post-review finding — 2026-12-03

During the authorized Phase 2 attempt, the new test was found to call a
test-generated candidate (`carrier_module(1, True)`) rather than the live
`tests.liss_0591_guard_support` implementation. Thus the test review above
validated the candidate's shape behavior but did not prove the accepted Red
test would observe changes to the live helper. The implementation trial was
reverted. A separate bounded Phase 1 correction is proposed in
[`2026-12-03-liss-0595-live-copy-helper-red-correction-request.md`](2026-12-03-liss-0595-live-copy-helper-red-correction-request.md).
The review pass remains evidence for the test as written at its accepted SHA;
it is insufficient for Phase 2 validation until the proposed live-helper
correction is approved, executed, reviewed, and accepted.
