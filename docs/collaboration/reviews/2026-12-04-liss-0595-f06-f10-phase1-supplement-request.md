# Adjudicator Review — LISS-0595 F06/F10 guard projection supplement

## Review Target

- Artifact: proposed F06/F10 supplement to the LISS-0595 S01–S11 guard-compatibility specification.
- Current phase: LISS-0595 Phase 2 implementation is in progress but not Green; request a bounded scope/Phase 0 supplement before preparing new Red tests.
- Requested approval: approve the two residual guard boundaries below as part of LISS-0595 and accept this Phase 0 supplement.
- Approval type: scope and Phase 0 acceptance.
- Approved scope if accepted: F06 may recognize only the six exact, hash-pinned LISS-0594 successors in `tests/liss_0591_guard_support.UNITARITY_SUCCESSORS`, after validating the post-split source shape. F10 may recognize only the exact LISS-0595 composition of `tests/liss_0591_guard_support.py` as an additional carrier shape and must continue returning the original LISS-0593 evidence bytes for historical reads. No other source path, carrier byte, fixture, or test cohort is admitted.
- Implementation allowed: no. A separate Phase 1 Red execution approval is required before editing tests. Existing Phase 2 implementation remains limited to already-approved LISS-0595 scope and must not be broadened until this supplement's Phase 1 gates are complete.
- Post-review required: write/update the F06/F10 acceptance tests; review exact test SHA; obtain Phase 1 acceptance; then implement only after separate phase authorization or confirmation that the prior Phase 2 approval covers this accepted supplement. Run focused, inherited consumer, adjacent, spec, and all-blocking suites with exact failure-ID comparison.
- Execution batch ID: N/A.

## Design check

- Expected behavior: the LISS-0593 guard accepts the approved six source successors while rejecting every unlisted production path; historical carrier reads remain projected to old bytes, while the exact live LISS-0595 carrier composition is recognized as the only additional accepted carrier state.
- Evidence inspected: S01–S11, the F06/F10 definitions, `tests/liss_0593_guard_support.py`, `tests/liss_0591_guard_support.py`, G05 exact-byte candidate, root JUnit result, and prior root baseline.
- Boundary: test guard/projection only; no compiler runtime behavior or production source change.
- Assumption: the exact currently approved successor inventory and exact G05 candidate are authoritative; additions require another scope/spec review.
- Omitted context: unrelated dirty LISS-0594 source and WP-0175 documentation changes.

## What Changed / Evidence

- The accepted G05 Phase 1 artifact was accepted on 2026-12-04 at test SHA
  `9123c3b8c25ddc142ac9ef0c34accab1728b841ca9ab22088ee28ec4f0403a3d`.
- Under the existing Phase 2 implementation authorization, the shared
  `copy_parser_dependencies()` helper now projects only to matching
  parser-only, pre-split, or exact post-split roots. The focused G05 selector
  passes 4/4; LISS-0593 composition passes 239/239; the three inherited guard
  suites pass 345/345; adjacent consumers pass 50/50; spec verification passes
  161/161.
- All 12 former LISS-0595 Active-Red IDs passed and were retired.
- Root blocking now reports 3,625 passed, 0 errors, 2 failed (0 deselected)
  in 474.23s. The failures are F06 (exact production path inventory) and F10
  (exact historical carrier projection). The earlier accepted Phase 1 root
  baseline had 3,464 passed, 11 deselected, 10 failed, 142 errors; its failure
  and error IDs are recorded in
  `/private/tmp/liss-0595-phase1-live-helper-post-review-baseline.json`.
- The exact F06/F10 failure IDs and their specifications are included in the
  following proposed red cases; the proposed Phase 1 correction has not yet
  been implemented.

## Why It Matters

The copied-root setup errors caused by unconditional successor copying are
resolved. The remaining two blockers are existing consumer guards whose
accepted source and carrier inventories still describe the pre-split boundary.
The supplement makes the only additional accepted shape explicit and testable
before altering those guards.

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

- [x] Approved
- [ ] Approved with comments
- [ ] Rejected
- [ ] Needs ADR

## Decision record

- The Adjudicator approved the exact S12/S13 scope and Phase 0 acceptance on
  2026-12-04.
- This acceptance does not authorize test edits or implementation. Phase 1 Red
  execution approval remains a separate gate.
