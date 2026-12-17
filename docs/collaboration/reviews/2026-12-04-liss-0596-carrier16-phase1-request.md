# LISS-0596 carrier 16 Phase 1 Red execution request

## Review Target

- Artifact: [accepted LISS-0596 specification](../../specs/typechecker-parser-residual-body-split.md) and this request
- Current phase: Phase 1 Red authorized for the amended carrier 16 correction
- Requested approval: execution approval received 2026-12-04; this packet records the exact authorized work and post-run evidence
- Approval type: phase — Phase 1 Red execution
- Approved scope: amended Phase 0 path set, including 16 existing carriers; Adjudicator approved Phase 1 Red execution on 2026-12-04
- Implementation allowed: no
- Post-review required: yes; test review and Red acceptance before Phase 2. Phase 2 implementation remains a separate approval.
- Execution batch ID: `WP-0176-LISS-0596-core-facades`

## Exact Phase 1 Red Changes

- Add the immutable original bytes of `tests/test_liss_0591_guard_migration_red.py` as `tests/fixtures/liss_0596/carrier-15.txt`, and add its original SHA-256 to the closed LISS-0596 baseline manifest.
- Update only `test_b08_closed_new_test_inventory_rejects_extra_or_missing_paths` so the exact expected listing composes `tests.liss_0593_guard_support.new_test_paths()` with the existing LISS-0591 sets. Keep the baseline-return assertion and extra/missing path negative controls unchanged.
- Extend the LISS-0596 carrier allowlist and exact carrier-shape checks to include carrier 16. Only the exact proposed test-line composition is accepted; all other byte changes reject.
- Keep the existing 15-carrier paths, predecessor fixture bytes, semantic cohort counts, and all other test assertions unchanged.

## Why It Matters

The copied-root LISS-0591 inventory consumer independently constructs its expected test listing. Without this exact successor projection, its pre/post consumer checks reject the new LISS-0596 paths. The first 15 carriers alone cannot update this caller without either leaving a real inherited failure or weakening the test harness.

## Verification After Execution

- Review original and candidate carrier bytes and candidate SHA.
- Run the direct B08 positive and extra/missing negative controls.
- Run the exact copied-root pre/post consumers and inherited focused cohort.
- Run Active-Red lifecycle validation and the repository CI pytest command with only the registered LISS-0596 Red module excluded.
- Report expected LISS-0596 Red separately from inherited failures. Do not enter Phase 2 before test review and acceptance.

## Decision

- [x] Approved — Phase 1 Red execution, 2026-12-04
- [ ] Approved with comments
- [ ] Rejected
- [ ] Needs revision
