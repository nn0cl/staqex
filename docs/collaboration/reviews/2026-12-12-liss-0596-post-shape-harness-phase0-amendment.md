# LISS-0596 post-shape test harness Phase 0 amendment

## Review Target

- Artifact: bounded test-harness correction proposal for C08/C09.
- Current phase: Phase 2 Green paused at verification.
- Requested approval: accept this Phase 0 scope amendment.
- Approval type: scope.
- Approved scope: design and, only after a later Phase 1 decision, correct the
  post-shape test harness in the two paths listed below. Preserve every
  accepted behavior, ownership, hash, consumer, and negative-control contract.
- Implementation allowed: no. This request authorizes neither test edits nor
  product edits nor test execution.
- Post-review required: yes. After acceptance, the AI records a separate
  Phase 1 Red correction decision under the LISS-0596 refactor-only grant;
  test review/acceptance is required before Phase 2 resumes.
- Refactor autonomy grant: LISS-0596 on
  `codex/liss-0596-residual-bodies`; production paths remain the accepted 17.
  The amendment proposes exactly two test/support paths and does not broaden
  production scope.

## What Changed

The first Phase 2 candidate moved the accepted 195 bodies and shared
declarations into their designated owners. The focused suite now has 90
passing cases and 12 failures. All 12 failures occur in C08/C09 test helpers
that assume the live package is still the pre-split source:

1. `write_successor_shape()` copies the current live package and appends the
   shared declarations. Once the live package is already post-split, this
   duplicates `Ty` and other moved declarations in the synthetic candidate.
2. C09 negative controls append comments. The post-shape verifier is
   intentionally AST-based, so comments do not change the projected AST and
   cannot serve as a semantic invalid-tree control.

The non-C08/C09 focused subset passes 87/87. Runs use dirty worktree based on
HEAD `91f0f7a1268536095ec6f15130004f36201d7709`, CPython 3.12.6, pytest 9.0.3.
No all-blocking, inherited-consumer, or spec run has been attempted against
this candidate because the focused suite is not green.

## Proposed bounded correction

Only these paths may change after the requested scope amendment and a separate
Phase 1 Red decision:

- `tests/liss_0596_guard_support.py`
- `tests/test_liss_0596_residual_body_split_red.py`

The correction would:

- Rebuild synthetic post-shape trees deterministically from the immutable
  predecessor snapshots in `tests/fixtures/liss_0596/predecessors/`, removing
  only the two Phase 2 successor-only modules before recreating the reviewed
  post-shape. It would not derive fixtures from mutable live source.
- Keep the C08 source projection and all inherited-reader assertions intact.
- Replace comment-only C09 mutations with executable AST mutations that the
  existing exact facade, owner, and shared-declaration checks must reject.
  Preserve the same missing/extra/changed facade/changed owner/shared-owner
  failure cases and their expected rejection behavior.
- Keep all existing test IDs, immutable source snapshots, all 195 AST hashes, the method
  owner inventory, coverage, and expected outcomes unchanged. No assertion,
  fixture, exclusion, or blocking suite would be weakened or removed.
- Add one focused post-shape builder regression proving that repeated candidate
  construction does not duplicate shared declarations.

## Why It Matters

The accepted Phase 1 harness must exercise both the immutable predecessor and
the real post-split source shape. Its current C08/C09 setup only works while
the live tree is pre-split, so Phase 2 cannot be fully verified without a
bounded harness correction. The proposed change makes the structural controls
stable across both shapes while preserving their rejection criteria.

## Adjudicator Checklist

- [x] The phase and current failure are clear.
- [x] The proposed test/support paths are exact.
- [x] The proposed correction preserves accepted assertions and coverage.
- [x] Implementation permission is explicitly withheld.
- [x] Phase 1 Red and test review remain separate recorded gates.
- [x] No architecture, dependency, technology, or product scope decision is
  requested.
- [x] Scope amendment accepted by the Adjudicator on 2026-12-13; the unique
  pending request received `続けて`.

## Decision

- [x] Approved
- [ ] Approved with comments
- [ ] Rejected
- [ ] Needs revision

## Disposition

The Adjudicator accepted this scope amendment on 2026-12-13 with the unique
reply `続けて`. The separate AI-delegated Phase 1 Red correction was executed,
reviewed, and accepted; see the
[Phase 1 Review Summary](2026-12-13-liss-0596-post-shape-harness-phase1-review-summary.md).
The next gate is a renewed Phase 2 decision under the original grant.
