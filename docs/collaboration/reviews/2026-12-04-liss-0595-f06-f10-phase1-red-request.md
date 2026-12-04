# Adjudicator Review — LISS-0595 S12/S13 Phase 1 Red execution

## Review Target

- Artifact: Phase 1 Red corrections for accepted S12/S13 in
  `docs/specs/unitarity-source-split-guard-compatibility.md`.
- Current phase: Phase 1 Red supplement; Phase 0 accepted 2026-12-04.
- Requested approval: authorize the bounded F06/F10 acceptance-test update and
  Active-Red registration.
- Approval type: phase.
- Approved scope if accepted:
  - Update only the existing LISS-0593 F06 assertion in
    `tests/test_liss_0593_pure_families_red.py` to expect the historical
    production inventory plus exactly the six paths in
    `tests.liss_0591_guard_support.UNITARITY_SUCCESSORS`, validate the complete
    post-split shape and hashes, and preserve all historical source digest
    checks.
  - Register the existing F10 node
    `test_f10_no_production_test_guard_or_historical_fixture_edit_during_red`
    as expected Active-Red while `historical_carrier_bytes()` still rejects
    the exact G05 LISS-0595 candidate composition.
  - Add at most one focused test to the existing LISS-0593 composition module
    for the exact approved carrier candidate and a one-byte-mutated negative
    control, only if the existing G05 exact-byte assertion does not provide
    both observations.
  - Preserve existing test IDs, fixtures, production assertions, and all
    unrelated content. No support-helper or production implementation edits.
- Implementation allowed: no. Phase 2 changes to guard support require Phase
  1 review and acceptance.
- Post-review required: run F06/F10 focused cases, full LISS-0593 pure-family
  and composition suites, inherited consumers, Active-Red lifecycle, Ruff,
  and document lifecycle; review exact test SHA and wait for human acceptance.
  After acceptance, Phase 2 must update only the exact inventory and carrier
  projection guards, then rerun consumers and root against the previous
  failure-ID baseline.
- Execution batch ID: N/A.

## What Changed / Evidence

- Phase 1 execution approved by the Adjudicator on 2026-12-04. The F06
  assertion now derives the exact post-split successor set from the reviewed
  LISS-0591 source-shape validator; historical source digest checks remain.
  The existing F10 node is registered as Active-Red pending its exact-carrier
  projection implementation.
- Current focused G05 and helper projection checks pass; full LISS-0593
  composition is 239/239, inherited guard suites 345/345, adjacent consumers
  50/50, and spec verification 161/161.
- Current unfiltered root: 3,625 passed, 2 failed, 0 errors. The failures are
  F06 exact production inventory and F10 exact historical carrier projection.
- Baseline root before the latest approved projection: 3,464 passed, 11
  deselected, 10 failed, 142 errors. Exact IDs are in
  `/private/tmp/liss-0595-phase1-live-helper-post-review-baseline.json`; the
  current root JUnit is `/private/tmp/liss-0595-phase2-root.xml`.
- Phase 1 Red results and exact test hashes are recorded in
  `2026-12-04-liss-0595-f06-f10-phase1-red-review.md`: focused 1 pass / 2
  expected Red; combined LISS-0593 suites 337 pass / the same 2 expected Red;
  inherited guards 345 pass / the new expected Red; lifecycle, Ruff, document
  lifecycle, and diff check pass.

## Why It Matters

The approved source-shape-aware copier removed the 142 inherited setup errors.
The remaining root failures expose two stale compatibility boundaries. This
Phase 1 update makes F06 recognize only the exact approved successor inventory
and keeps F10 red until the exact live carrier projection is supported.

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

- The Adjudicator approved Phase 1 Red execution on 2026-12-04.
- The exact test artifacts were reviewed and accepted on 2026-12-04.
- Implementation permission is not included.

## Phase 1 acceptance record

- The Adjudicator accepted both exact test SHAs on 2026-12-04.
- Post-acceptance root/consumer/spec results are recorded in the review summary.
- S12/S13 Phase 2 requires a separate implementation approval.
