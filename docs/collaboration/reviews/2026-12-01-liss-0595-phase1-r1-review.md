# LISS-0595 Phase 1 Red S08 correction review

## Review packet

- Scope: review the explicitly approved one-assertion correction to S08's
  changed-source control. No Phase 2 implementation was performed.
- Canonical artifacts re-read: accepted LISS-0595 S01–S11 spec, LISS-0595
  Issue, the prior Phase 1 review, `tests/test_liss_0594_unitarity_family_red.py`,
  and its focused/inherited consumer output.
- Changed artifact: only the existing LISS-0594 follow-on test module; SHA-256
  `a7e802298eb09573d1e956823ec94257cc90f38567866d443199d921c1a0926c`.
  The S08 changed branch now requires `readonly_bytes` to raise `AssertionError`
  after appending unauthorized bytes. No production, guard support, fixture,
  predecessor consumer, or assertion outside that branch changed.

## Findings and dispositions

- Finding: the formerly accepted S08 changed branch asserted that the reader
  returned expected historical bytes after the source file had been mutated.
  That did not encode S08's requirement to reject a mutated successor artifact
  and would fail a correct rejecting implementation.
- Disposition: the one-line test correction changes the observable expectation
  to rejection via `pytest.raises(AssertionError)`. It does not relax the
  original SHA/path inventory or change S08's accepted behavior.
- The corrected Red is diagnostic: the unchanged reader returns mutated bytes,
  so the seven per-path changed controls fail as `DID NOT RAISE`. The exact
  facade-history and successor-inventory positives remain two additional Red
  nodes.
- S01–S07, S09–S11, historical fixtures, predecessor node IDs, and the GU01
  digest record were not changed by this correction. GU01 reconciliation for
  the new artifact remains after human acceptance.

## Deterministic verification

- Focused command:
  `python3.12 -m pytest -q tests/test_liss_0594_unitarity_family_red.py --tb=short`
  — 26 passed, 9 expected Red, 2.26s.
- Actual inherited consumers:
  `python3.12 -m pytest -q tests/test_liss_0591_guard_migration_red.py tests/test_liss_0592_guard_migration_red.py tests/test_liss_0593_guard_composition_red.py --tb=short`
  — 326 passed, 16 failed, 88.49s. All 16 still fail at the known O07 frozen
  facade SHA check; they are the same B03/B07 eight variants, R06 four, and
  F09/G07 four. No new failure category appeared.
- Ruff and `git diff --check` passed. Active-Red lifecycle was rerun after the
  Issue/manifest phase labels were advanced for this pending re-acceptance:
  9 entries passed. Document lifecycle passed.
- Environment: dirty worktree at HEAD
  `3a2b0bf71528108085ebdce8ce053d647fd5a330`; macOS 27.2.0 arm64,
  CPython 3.12.6, pytest 9.0.3. This is focused Red evidence, not all-blocking
  verification.

## Review disposition and gate

- Review route: `same_context` per runtime routing; weaker than separate
  context. The reviewer re-read the changed test and its output from disk.
- Review result: pass for the bounded S08 test correction. The failure now
  directly demonstrates the accepted rejection requirement.
- Next approval: Adjudicator acceptance of this exact corrected Phase 1 Red
  artifact, SHA-256 above. Previously granted Phase 2 approval remains scoped
  to S01–S11, but implementation must wait until this corrected Red cohort is
  accepted. GU01's accepted artifact digest is not updated until then.
