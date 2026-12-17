# LISS-0596 post-shape harness Phase 1 Red execution

## Review Target

- Artifact: execution record for the accepted C08/C09 Phase 0 amendment.
- Current phase: Phase 1 Red correction in progress.
- Requested approval: AI-delegated Phase 1 Red execution decision under the
  human refactor-only grant and accepted Phase 0 amendment.
- Approval type: phase.
- Approved scope: correct the post-shape synthetic-root helper and its
  semantic negative controls in exactly the two paths below.
- Implementation allowed: no product implementation. Test/support edits only.
- Post-review required: yes; focused tests, same-context review and Phase 1
  acceptance before renewed Phase 2.
- Refactor autonomy grant: LISS-0596 on
  `codex/liss-0596-residual-bodies`; the Phase 0 amendment was accepted by the
  Adjudicator on 2026-12-13 (`続けて`).

## Exact paths

- `tests/liss_0596_guard_support.py`
- `tests/test_liss_0596_residual_body_split_red.py`

No fixture, manifest, Issue, spec, production, or other test path may change
for this correction, except state-record synchronization required by lifecycle
checks.

## Change contract

- Reconstruct test candidate roots from the immutable 15 predecessor source
  snapshots and remove the two successor-only modules before generating the
  structural post-shape.
- Preserve all existing C08 inherited-reader assertions and existing test IDs.
- Change C09 comment-only negative controls to executable AST mutations that
  the exact facade projection or owner/hash validation rejects.
- Add one focused repeatability check for the synthetic post-shape builder.
- Preserve all accepted source snapshots, 195 AST hashes, owner inventory,
  consumer assertions, and blocking verification. No expected failure may be
  relabeled or excluded.

## Decision

- [x] AI-delegated Phase 1 Red execution approved on 2026-12-13 under the
  accepted LISS-0596 refactor-only grant and human-accepted Phase 0 amendment.
- Implementation permission: only the exact test/support paths above.
- Required post-review: same-context review, Phase 1 acceptance, then a
  renewed Phase 2 decision before any further product change or broad suite.

## Review and acceptance

- Focused LISS-0596: 103 passed under CPython 3.12.6 / pytest 9.0.3.
- Existing test IDs, snapshots, 195 AST hashes, owner inventory, and C08/C09
  rejection goals were preserved; one repeatability test was added.
- Same-context review and AI Phase 1 acceptance completed on 2026-12-13.
- Review Summary: [post-shape harness Phase 1 review](2026-12-13-liss-0596-post-shape-harness-phase1-review-summary.md).
- Next approval: renewed Phase 2 decision, separately recorded.
