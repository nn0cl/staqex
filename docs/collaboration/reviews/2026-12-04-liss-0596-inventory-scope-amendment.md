# LISS-0596 inherited inventory scope amendment request

## Review Target

- Artifact: [LISS-0596 specification](../../specs/typechecker-parser-residual-body-split.md) and this amendment request
- Current phase: Phase 0 scope amendment proposed; Phase 1 Red paused pending Phase 0 amendment acceptance and separate Phase 1 execution approval
- Requested approval: accept the amended Phase 0 path set for carrier 16 and its exact original-byte fixture
- Approval type: phase — Phase 0 amendment acceptance (the Adjudicator has already approved the scope amendment)
- Approved scope: current LISS-0596 scope and the 15 carriers listed in the initial accepted specification; the Adjudicator approved adding the exact-inventory consumer as carrier 16 on 2026-12-04
- Proposed amendment: add the LISS-0591 migration test as carrier 16; update only its closed test-path inventory construction to include the exact LISS-0596 test and fixture paths. Preserve its historical baseline, assertions, positive path, and extra/missing negative controls. Record exact pre/post bytes and validate the projected carrier SHA in LISS-0596 support.
- Implementation allowed: no
- Post-review required: yes; Phase 0 amendment acceptance, then continue Phase 1 Red. Red review/acceptance and Phase 2 implementation approval remain separate gates.
- Execution batch ID: `WP-0176-LISS-0596-core-facades`

## What Changed

- The combined inherited cohort now passes 424 tests; its only inherited failures are the two pre/post copied-root variants of `test_b08_closed_new_test_inventory_rejects_extra_or_missing_paths`.
- That existing consumer constructs its expected path listing from `NEW_TESTS`, `NEW_FIXTURES`, and the LISS-0594 follow-on path. It does not consult the separate successor-path projection added for LISS-0596, so its listing rejects the newly inventoried paths.
- The failing test file is not among the 15 Phase 1 carriers accepted in the LISS-0596 Phase 0 specification. Changing it or normalizing its result in the test harness would exceed the accepted closed path set or hide the actual consumer contract.
- The existing 15-carrier adjustments preserve LISS-0593/0594 semantic inventory separation and the 26-path predecessor cohort. The proposed sixteenth carrier is the narrowest correction that keeps that boundary intact.

## Why It Matters

The predecessor's exact path-listing consumer is part of the behavior being preserved. The current Phase 0 carrier inventory omitted that consumer's test module even though it directly exercises the inherited inventory contract. Red acceptance cannot be claimed until the copied-root consumer and both negative controls run against the exact LISS-0596 successor inventory.

## Adjudicator Checklist

- [ ] The phase is correct: this asks for a Phase 0 scope amendment, not Phase 1 acceptance or implementation.
- [ ] The included context is sufficient.
- [ ] The omitted context is acceptable.
- [ ] Assumptions are visible.
- [ ] Open decisions are either answered or intentionally deferred.
- [ ] Deterministic verification is adequate for this step.
- [ ] The approval type and scope are explicit.
- [ ] Implementation permission is explicit and is not inferred from scope approval.
- [ ] Any post-review requirement and execution batch are recorded.

## Decision

- [x] Approved — scope amendment and Phase 0 acceptance, 2026-12-04
- [ ] Approved with comments
- [ ] Rejected
- [ ] Needs ADR
