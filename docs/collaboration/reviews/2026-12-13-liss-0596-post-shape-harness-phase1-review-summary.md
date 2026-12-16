# Review Summary — LISS-0596 post-shape harness Phase 1 correction

## Review packet

- Scope: accepted C08/C09 post-shape harness correction, limited to the two
  test/support paths approved in Phase 0.
- Canonical documents: accepted
  [Phase 0 amendment](2026-12-12-liss-0596-post-shape-harness-phase0-amendment.md),
  [Phase 1 execution record](2026-12-13-liss-0596-post-shape-harness-phase1-execution.md),
  LISS-0596 spec/Issue, and refactor-autonomy policy.
- Changed files: `tests/liss_0596_guard_support.py` and
  `tests/test_liss_0596_residual_body_split_red.py` for Phase 1; lifecycle
  status synchronization in Issue/WP/spec/Active-Red is recorded separately.
- Findings:
  - Successor builder previously copied mutable live production and duplicated
    moved shared declarations after Phase 2. It now restores all 15 pinned
    predecessor source snapshots, removes the two successor-only modules, and
    builds the synthetic post-shape deterministically.
  - Comment-only negative controls were invisible to AST validation. Facade,
    moved-owner, and shared-type controls now mutate executable AST and are
    rejected by the existing exact projection/ownership validators.
  - A new repeatability test verifies two synthetic successor trees are
    byte-identical across the production package.
- Dispositions: applied within the human-accepted Phase 0 paths. No product,
  fixture, manifest test ID, immutable source snapshot, hash entry, owner map,
  assertion goal, exclusion, or blocking suite was changed. One new test was
  added; all previous test IDs remain.
- Remaining blockers: renewed Phase 2 decision under the LISS-0596 grant;
  Phase 2 verification and review, Phase 3, and final verification remain
  separate.
- Verification result: focused LISS-0596 **103 passed**. The former 12 C08/C09
  failures are resolved. `source_shape`, exact owner/shared-symbol layout,
  relative-import manifest, document lifecycle, Active-Red lifecycle, and
  targeted `git diff --check` pass. Inherited consumers and all-blocking are
  not run until the renewed Phase 2 decision.
- Tested SHA/environment: base HEAD
  `91f0f7a1268536095ec6f15130004f36201d7709` with uncommitted worktree;
  CPython 3.12.6, pytest 9.0.3. Test SHA-256:
  `7b54d5a0d98fe23f5f544771bec219a641ae05a0a0e43e694b9f8d3c8bfc6151`;
  support SHA-256:
  `77e245e2bc6ac56e4484e5889508fa1135c534e5b20bfa10401fe6072d41e0af`.
- Immutable evidence remains unchanged: baseline SHA-256
  `291c7528b8c3f11b53a44bc6b0e3d75cfa806e227e3512bd1179d9738390a836`;
  source snapshot SHA-256 values remain `2f3f76f79bdbdb54d367397e9474677566801adf0ffaec20642df3b134ed9d7a`
  and `1a474155cc0567390123e8cf9bde45a058a2067bdfff22c1b1309e36b2d7ce6f`.
- New/resolved failures: all 12 prior focused failures were C08/C09 harness
  setup/negative-control failures. The revised focused run has no failures.
  Root, inherited, and spec suites remain unassessed at this phase.
- Spec-to-change mapping and assertion/behavior changes: C08 deterministic
  post-shape construction and C09 semantic invalid-tree rejection. Existing
  test IDs/assertion goals are retained; one repeatability regression is added.
  No production behavior is changed in this correction.
- Consumer/structure disposition: this phase edits test support only; public
  and private production consumer compatibility is not claimed by the 103
  focused pass result. The current implementation candidate still measures
  TypeChecker 1,132 lines, Parser 1,007 lines, and owner files up to 706 lines;
  dispositions belong in Phase 2/3 review.
- Effective review route: `same_context`, weaker than separate-context
  review. Reviewer role re-read the amendment, execution record, test diff,
  hashes, and deterministic output from disk. No separate-context reviewer
  was available.
- AI decision: Phase 1 Red correction accepted on 2026-12-13 under the human
  LISS-0596 refactor-only grant and accepted Phase 0 scope amendment.
- Next approval required: AI-delegated renewed Phase 2 implementation
  decision under the same bounded grant. This Review Summary does not itself
  grant Phase 2 permission.

## Evidence links

- Canonical Register: `docs/issues/LISS-0596-typechecker-parser-residual-body-split.md`
- Representative Trace: `docs/collaboration/traces/2026-12-12-liss-0596-post-shape-harness-amendment.md`
- Detailed Evidence: `2026-12-13-liss-0596-post-shape-harness-phase1-execution.md`
