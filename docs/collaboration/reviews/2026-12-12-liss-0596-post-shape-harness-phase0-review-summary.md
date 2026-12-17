# Review Summary

## Review packet

- Scope: phase-gate request to make accepted C08/C09 harness scenarios stable
  after the live tree reaches the post-split shape.
- Canonical documents: `docs/collaboration/refactor-autonomy-policy.md`,
  `docs/specs/typechecker-parser-residual-body-split.md`,
  `docs/issues/LISS-0596-typechecker-parser-residual-body-split.md`, and the
  accepted Phase 2 renewal packet.
- Changed files: the Phase 0 amendment request, this Review Summary, current-
  state synchronization in LISS-0596, WP-0176, the spec, the trace, and the
  Active-Red lifecycle row. No test, fixture, or product-source edits are part
  of the amendment request itself.
- Findings:
  - C08 candidate generation is not repeatable from a post-shape live tree;
    immutable predecessor fixtures are available for deterministic setup.
  - C09 comment mutations do not alter AST shape and therefore do not test
    post-shape rejection. Semantic AST mutations preserve the intended negative
    controls.
  - Phase 2 cannot complete focused verification until the test harness is
    corrected. Policy requires a human scope amendment before any out-of-scope
    test edit.
- Dispositions: both harness gaps are captured in the bounded Phase 0 request;
  production paths and approved behavior remain unchanged.
- Remaining blockers: human acceptance of the Phase 0 test/support path
  amendment, then a separate AI-delegated Phase 1 Red correction decision,
  review, acceptance, and renewed Phase 2 decision.
- Verification result: focused suite 90 passed / 12 failed on the current
  dirty candidate; the 12 failures are confined to C08/C09 setup and
  comment-only mutation controls. Excluding C08/C09, 87 passed / 15
  deselected. `compileall`, facade import smoke, `source_shape`, exact method
  owner/hash check, shared-symbol layout, and `git diff --check` passed after
  the corresponding import corrections.
- Tested SHA/environment, focused versus all-blocking evidence: base HEAD
  `91f0f7a1268536095ec6f15130004f36201d7709`, with uncommitted production
  candidate; CPython 3.12.6 / pytest 9.0.3. All-blocking, inherited-consumer,
  and spec checks have not run against this candidate because focused
  verification failed.
- New/resolved failures, root causes, affected/unassessed suites and
  exclusions: 12 C08/C09 failures arise because structural test helpers were
  authored against a pre-split live root. No unrelated failures are reported;
  broader suites remain unassessed.
- Spec-to-change mapping and assertion/behavior changes: proposed test-only
  correction supports C08/C09 post-shape execution; it retains all existing
  test IDs and rejection goals, adds one builder regression, and preserves
  exact method hashes and consumer checks. No product behavior change is
  requested.
- Consumer import compatibility and structural-budget dispositions: runtime
  import smoke passes. Current candidate facades measure TypeChecker 1,132 and
  Parser 1,007 physical lines; owner modules range from 36 to 706 lines. These
  measurements are provisional until Phase 2 verification and Phase 3 review.
- Effective review route, measurement evidence and unavailable review/budget
  gaps: `same_context` per runtime routing; this is weaker than a separate
  reviewer. I re-read the canonical policy, issue/spec, test helper, test
  failures, and request from disk. No separate-context reviewer was available.
- Next approval required: human scope acceptance of
  `2026-12-12-liss-0596-post-shape-harness-phase0-amendment.md`. This is not
  implementation or Phase 1 execution approval.
- Same-context reviewer disposition: the scope request is bounded to the two
  named test/support paths, preserves the existing rejection goals and all
  accepted product contracts, and separates Phase 0 acceptance from Phase 1
  execution. No review finding blocks presenting it to the Adjudicator.
  Review isolation is `same_context`, weaker than `separate_context`; this
  disposition is not Phase 0 acceptance or implementation permission.

## Evidence links

- Canonical Register: `docs/issues/LISS-0596-typechecker-parser-residual-body-split.md`
- Representative Trace: `docs/collaboration/traces/2026-12-12-liss-0596-post-shape-harness-amendment.md`
- Detailed Evidence: `2026-12-12-liss-0596-post-shape-harness-phase0-amendment.md`
