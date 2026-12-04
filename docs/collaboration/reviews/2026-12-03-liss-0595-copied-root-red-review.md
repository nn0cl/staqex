# LISS-0595 copied-root composition: Phase 1 Red review

## Review Summary

- Scope: stage the exact six LISS-0594 successor modules in inherited consumer roots and make the staged LISS-0590 reader use the accepted facade projection.
- Canonical documents re-read: LISS-0595 S01–S11, the approved copied-root correction request, `docs/collaboration/verification-policy.md`, and `docs/collaboration/runtime-routing.md`.
- Changed files: `tests/liss_0593_guard_support.py` and `tests/test_liss_0593_guard_composition_red.py` only for this correction. No production files, fixtures, baselines, or predecessor test node IDs changed.
- Test artifact SHA-256: `9d51a97169c5b68fabdd0fb4ab31576470a3cf0727a66d941ee5d72bfa0a553c`.
- Expected-carrier support SHA-256: `1214dac0ec1d7aaffeb8d5f0412e13192df9e29dbf853b867caffc1563dc70cb`.
- Adjudicator authorized this Phase 1 correction on 2026-12-03. Human acceptance remains pending.
- Adjudicator accepted this exact test artifact SHA on 2026-12-03.
- Review route: `same_context`, weaker isolation than `separate_context`; configured route has no model override. `review-change.py` reports dirty-tree metrics unknown, so no clean-diff size claim is made.

## Findings and dispositions

1. B03/B07 and R06 roots contain the changed facade but omit all six successor modules; their O07 reader correctly rejects this mixed tree. **Disposition: apply.** G05's expected carrier now includes an exact six-path copy and SHA validation followed by a full post-shape validation. The current implementation intentionally lacks this behavior, so G05 is Red.
2. F09/G07 roots contain the six source files but staged the old LISS-0590 reader without the accepted facade delegation. **Disposition: apply.** LISS-0593 `carrier_after` now composes the historical-facade delegate before the existing semantic-source delegate; G01 asserts the full generated carrier bytes.
3. No historical carrier fixture, baseline, prior node ID, unrelated G01–G09 assertion, or broad path allowance changed. **Disposition: already closed with evidence.** The diff is limited to the two approved expected-carrier generators and their exact assertions.

## Deterministic verification

- Focused G01/G05 command: G01 passed; G05 failed at the exact expected-versus-live carrier assertion, as intended before Phase 2.
- Declared combined cohort (`test_liss_0594_unitarity_family_red.py`, LISS-0591 B03/B07, LISS-0592 R06, LISS-0593 F09/G07): 360 passed, 17 failed in 88.64s. Sixteen are the existing O07 source-shape failures; the seventeenth is the expected G05 Red for the not-yet-implemented exact successor copy.
- Ruff for both changed Python files: passed.
- Active-Red lifecycle: passed, 9 entries.
- Document lifecycle: passed.
- `git diff --check`: passed.

## Evidence scope and limitations

- Tested at dirty worktree HEAD `3a2b0bf71528108085ebdce8ce053d647fd5a330`; no commit was made. Results are provisional.
- Environment: macOS 27.2.0 arm64, CPython 3.12.6, pytest 9.0.3.
- All 17 failures are tied to the planned Phase 2 Red: the six successor files are not copied yet, and therefore the current source implementation cannot pass G05. No unrelated failure category appeared.
- No all-blocking root suite was run for this Phase 1 correction.

## Next gate

Human Phase 1 Red acceptance of this exact test artifact is required before Phase 2 resumes. The prior Phase 2 implementation approval remains separate and is not inferred from this review.
