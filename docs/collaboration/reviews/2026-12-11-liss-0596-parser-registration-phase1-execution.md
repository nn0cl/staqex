# LISS-0596 Parser registration — Phase 1 Red execution

## Design and readiness

- Current phase: Phase 1 Red correction.
- Approval type: AI-delegated Phase 1 execution approval under the human
  LISS-0596 refactor-only grant.
- Phase 0 amendment: accepted by the Adjudicator on 2026-12-11; see the
  [accepted amendment](2026-12-11-liss-0596-parser-registration-phase0-amendment-request.md).
- Approved scope: test/support-only correction for the single exact
  `_register_parser_constructor(Parser)` call immediately after the `Parser`
  class. Reuse existing C05 IDs. Keep the accepted 17 production paths
  untouched.
- Implementation permission: no. No product code is authorized.
- Exact paths: `tests/test_liss_0596_residual_body_split_red.py` and
  `tests/liss_0596_guard_support.py`. No fixture, manifest, guard, or other
  test path is included.
- Starting SHA-256 values captured before this correction:
  - test: `3264d223281726804140b9ab0880defb1eb8d0e99944d6898c62f3b195ac9df0`
  - support: `27e73348b546b3fad51b0720d5f17922fabc0467dace2da80acfe6e2595c9ccc`
- Code baseline: accepted source `d79fd9cf7eaaf705c5d97d76c2ec1a34657d10d4`;
  branch `codex/liss-0596-residual-bodies`, HEAD
  `91f0f7a1268536095ec6f15130004f36201d7709`.
- Applicable process lessons: exact facade aliases; copied-root generators
  represent both source shapes; invalid successors fail closed; shared
  declarations and method bodies have separate exact owner checks.
- Readiness: the accepted Phase 0 amendment names the exact call, location,
  positive and negative controls, preserved assertions, and no product paths.

## Test-only correction

1. C05 accepts a post-split Parser facade only when there is exactly one
   `_register_parser_constructor(Parser)` expression immediately after the
   public `Parser` class, in addition to the exact private import alias.
2. Reject absent, duplicate, misplaced, wrong-target, wrong-argument, and
   additional unreviewed module statements.
3. The synthetic successor builder includes the exact registration import
   and call. The predecessor projector removes only that accepted call and
   restores the immutable pre-split facade shape.
4. Preserve every existing test ID, assertion, fixture byte, exclusion, and
   C01–C10/T01–T06/P01–P06 contract. No tests are weakened or deleted.

## Verification and review

- Run focused LISS-0596 and the relevant C05 positive/negative controls.
- Run inherited LISS-0590–0594 readers, all-blocking tests, spec verification,
  lifecycle, syntax, and diff checks after the final correction.
- Report focused and all-blocking results separately with exact dirty HEAD,
  environment, expected Reds, exclusions, and comparison to the accepted
  Phase 1 baseline.
- Same-context review and AI-delegated acceptance are required before any
  Phase 2 renewal. This execution decision grants no implementation authority.

## Decision

- [x] AI-delegated Phase 1 Red execution approved 2026-12-11 under the human
  LISS-0596 refactor-only grant, limited to these two test/support paths.
- Implementation permission: no.
- Post-review required: yes; same-context review/acceptance, then renewed
  Phase 2 decision.

## Result and acceptance

- Focused LISS-0596: 82 passed, 10 named expected Reds, no unexpected failures.
- Inherited LISS-0590–0594: 807/807 passed.
- All-blocking: 3,628/3,628 passed with the active LISS-0596 Red module run
  separately. Spec verification: 161/161.
- Active-Red lifecycle, document lifecycle, py_compile, and `git diff --check`
  passed.
- Accepted artifacts and review: see the
  [Phase 1 Review Summary](2026-12-11-liss-0596-parser-registration-phase1-review-summary.md).
- AI-delegated Phase 1 correction acceptance: accepted 2026-12-11. Production
  implementation remains unauthorized pending the separate Phase 2 renewal.
