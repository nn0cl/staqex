# Adjudicator Review — LISS-0595 S12/S13 Phase 2 implementation

## Review Target

- Artifact: exact F10 historical carrier projection in
  `tests/liss_0593_guard_support.py::historical_carrier_bytes`.
- Current phase: Phase 2 Green supplement for F06/F10; Phase 0 and Phase 1
  acceptance are complete.
- Requested approval: authorize the bounded F10 projection implementation.
- Approval type: implementation.
- Approved scope if accepted: add one exact SHA-256 pin for the generated
  LISS-0595 carrier composition of `tests/liss_0591_guard_support.py` and
  accept it as an additional carrier shape only for
  `tests/liss_0591_guard_support.py`. Preserve original and existing
  LISS-0593 carrier behavior; `historical_carrier_bytes()` must continue
  returning the original LISS-0593 evidence bytes. Reject the one-byte-mutated
  candidate and all unlisted changes. No production-source edits, fixtures,
  test assertions, or unrelated helper changes.
- Candidate carrier SHA-256, independently computed from the accepted G05
  generator: `b467e45bb436357d65307637e403759512c4985ee6844f9825f707b874b45cd7`.
- Implementation allowed: no until this approval is granted. Phase 3 review
  and final verification remain separate gates.
- Post-review required: targeted F10 and G05 tests, LISS-0593 pure/composition
  suites, inherited consumers, adjacent consumers, spec verification, Active-
  Red lifecycle, and root blocking with no F10 exclusions. Compare exact
  failure IDs against `/private/tmp/liss-0595-phase2-root.xml` and
  `/private/tmp/liss-0595-s12-s13-postacceptance.xml`; verify all 3,628 tests
  pass before claiming Green.
- Execution batch ID: N/A.

## What Changed / Evidence

- Accepted Phase 1 tests: pure-family SHA
  `41117e99726b5e0888d96b6f9ba07c2780a0c630eced3d7f0f4c456a459ee320`;
  composition SHA
  `01823976ccd50bb9f9bd2a9a577db6b63dc30e819addf437165755d643d34a8f`.
- Focused Phase 1 result: F06 passes; the existing F10 node and the exact
  candidate projection node are expected Red. Combined suites: 337 passed / 2
  expected Red. Inherited guard suites: 345 passed / 1 expected Red.
- Adjacent consumers: 50/50. Spec verification: 161/161.
- Root with the two exact Active-Red F10 nodes deselected: 3,626 passed, 0
  failed, 0 errors. The pre-supplement root was 3,625 passed / 2 failed / 0
  errors; F06 is resolved and F10 remains under the two accepted Red nodes.
- The exact candidate is confirmed by the accepted G05 test against the live
  `tests/liss_0591_guard_support.py` carrier.

## Why It Matters

The copier and exact production successor inventory now pass focused and
root-level compatibility checks. This final narrow projection allows the
legacy LISS-0593 reader to recognize the exact approved live carrier while
preserving its historical byte view and rejecting near matches.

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

## Implementation and review record

- The Adjudicator approved this bounded implementation on 2026-12-04.
- Implementation SHA: `99fda93632a733bd2583f863cd86980eb5199fcb4dcec8ed5731046140719363`.
- Exact candidate SHA: `b467e45bb436357d65307637e403759512c4985ee6844f9825f707b874b45cd7`.
- All requested Phase 2 verification passed; details are in
  `2026-12-04-liss-0595-s12-s13-phase2-review.md`.
- Adjudicator acceptance of the Phase 2 review result remains pending.
