# Adjudicator Review — LISS-0594 S05 / LISS-0592 R06 contract alignment

## Review Target

- Artifact: accepted test `tests/test_liss_0594_unitarity_family_red.py::test_s05_production_inventory_accepts_only_the_exact_successor_modules` and its interface assertion.
- Current phase: LISS-0595 Phase 2 Green is paused after a conflicting accepted test was found.
- Requested approval: authorize one bounded Phase 1 correction to the accepted LISS-0594 S05 test, then re-review and accept that test artifact.
- Approval type: phase.
- Approved scope: align S05 with the now-accepted LISS-0595 R06 compatibility contract. Keep the historical `production_paths()` result equal to `historical`; assert the exact six successor modules through `unitarity_source_paths(root)`; continue passing the exact `candidate = historical | successors` inventory to `production_paths()` so the guard validates the full combined inventory. Keep the test ID, historical fixtures, source hashes, and negative controls unchanged.
- Implementation allowed: no additional implementation until the corrected S05 test is reviewed and accepted. The prior LISS-0595 Phase 2 implementation approval remains recorded but paused.
- Post-review required: run S05, all LISS-0594 focused acceptance tests, and the LISS-0591/0592/0593 copied-root consumers; review the exact artifact SHA and obtain explicit acceptance before Phase 2 resumes.

## What Changed

- The Adjudicator accepted the R06 Phase 1 test artifact SHA
  `0fcf3061664ea4a4ea698113fba3a145d8e367d4f268c391ac562015eee0c360`.
- During Phase 2, a one-line candidate change made the LISS-0594 focused suite
  report 49 passed / 1 failed: its accepted S05 assertion expects
  `production_paths()` to return the combined historical-plus-successor set,
  while the accepted R06 contract and unchanged R06 test require the historical
  set as the return value. That one-line implementation change was reverted.
- With the implementation reverted, the focused S05 test passes, but the
  unchanged R06 consumer fails because it sees the six added paths in the
  returned value. This is a direct contract conflict, not an unrelated code
  failure.

## Why It Matters

Changing either accepted assertion without a new Phase 1 correction approval
would bypass the repository's test-review gate. The proposed change preserves
the exact combined-inventory validation while making the old and new projections
separate and observable.

## Adjudicator Checklist

- [ ] The phase is correct.
- [ ] The included context is sufficient.
- [ ] The omitted context is acceptable.
- [ ] Assumptions are visible.
- [ ] Open decisions are either answered or intentionally deferred.
- [ ] Deterministic verification is adequate for this step.
- [ ] The approval type and scope are explicit.
- [ ] Implementation permission is explicit and is not inferred from scope approval.
- [ ] Any post-review requirement and execution batch are recorded.

## Decision

- [x] Approved — Adjudicator response: “承認” (2026-12-03)
- [ ] Approved with comments
- [ ] Rejected
- [ ] Needs ADR

## Execution and Review

- Candidate test SHA-256: `1e40392f719281382924a6a6369d62d01e7f1e576aecb9da6439ac094a69fac8`.
- Review summary: [S05/R06 Phase 1 review](2026-12-03-liss-0594-s05-r06-red-review.md).
- LISS-0594 module: 34 passed / 1 expected Red at S05; adjacent tests: 15 passed.
- LISS-0591/0592/0593 consumers: 341 passed / 1 known G05 mismatch.
- Ruff, Active-Red lifecycle, document lifecycle, and `git diff --check` passed.
- Adjudicator accepted this exact test artifact on 2026-12-03. GU01 has been reconciled to the accepted digest; Phase 2 may resume under its prior, separate approval.
- Same-context review passed; see `2026-12-03-liss-0594-s05-r06-red-review.md`.
