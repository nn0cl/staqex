# AI Work Trace — LISS-0596 post-shape harness amendment

## Current State

- Issue: LISS-0596 / WP-0176
- Branch: `codex/liss-0596-residual-bodies`
- Base HEAD: `91f0f7a1268536095ec6f15130004f36201d7709`
- Phase: Phase 2 Green paused pending human Phase 0 amendment acceptance
- Requested decision: scope amendment for the two test/support paths named in
  the linked request
- Implementation permission: none for the proposed test correction until
  Phase 0 acceptance and a separate Phase 1 Red decision
- Delivery permission: none

## Work Completed

- Moved the accepted 195 method bodies and shared declarations within the
  exact 17 production paths in the renewed Phase 2 packet.
- Preserved facade class identities, method signatures/decorators/docstrings,
  and the accepted parser constructor registration port.
- Resolved import and shared-symbol metadata issues found during initial
  smoke checks.
- The CPython 3.12.6 focused suite reported 90 passed / 12 failed. Failures
  are confined to C08/C09 test support that assumes a pre-split live package
  and uses comment-only mutations against AST-based shape checks. The suite
  excluding C08/C09 reported 87 passed / 15 deselected.
- `compileall`, facade import smoke, `source_shape`, exact owner/hash/shared
  symbol checks, and `git diff --check` pass on the current candidate.
- All-blocking, inherited-consumer, and spec verification are not run because
  focused verification is not green.

## Current Blocker

The test helper `write_successor_shape()` copies the live package, then adds
shared declarations. That is valid before Phase 2 but duplicates declarations
when the live package is already post-split. C09 comment-only mutations also
cannot distinguish AST shapes. The proposed correction uses immutable
predecessor snapshots and executable AST mutations while preserving existing
rejection goals.

The refactor-autonomy policy requires a human scope amendment before changing
the accepted tests. See
[`2026-12-12-liss-0596-post-shape-harness-phase0-amendment.md`](../reviews/2026-12-12-liss-0596-post-shape-harness-phase0-amendment.md)
and its [Review Summary](../reviews/2026-12-12-liss-0596-post-shape-harness-phase0-review-summary.md).

## 2026-12-13 inherited-consumer stop and next action

The inherited command `python3.12 -m pytest tests/test_liss_059[0-4]*.py -q`
reported 746 passed / 61 failed at dirty HEAD
`91f0f7a1268536095ec6f15130004f36201d7709`. A bounded Phase 0 amendment was
accepted by the Adjudicator via `続けて`; the AI approved test/support-only
Phase 1 Red under the existing LISS-0596 grant. The exact paths, pre-edit
hashes, C11–C13 coverage, exclusions, and checks are recorded in the
[Phase 1 execution request](../reviews/2026-12-13-liss-0596-inherited-consumer-phase1-execution-request.md).

The correction preserved frozen snapshots and accepted assertions, including
O03/O04 factory exception timing. The focused LISS-0596 suite passed 109/109;
the inherited LISS-0590–0594 command passed 807/807. Spec verification passed
161/161, Active-Red and document lifecycle checks passed, and `git diff
--check` passed. Same-context review passed and the AI accepted Phase 1 under
the active LISS-0596 grant. A later root run found three LISS-0584
mutation-projection failures; the additional bounded Phase 0/1 correction is
recorded in the [projection Phase 0 amendment](../reviews/2026-12-13-liss-0596-0584-projection-phase0-amendment.md)
and its [Phase 1 Review Summary](../reviews/2026-12-13-liss-0596-0584-projection-phase1-review-summary.md).
That correction was accepted, and Phase 2 was renewed for the exact 17
production paths. Final CI-equivalent root verification then passed 3,628/3,628
on dirty HEAD `7a8a38c5802e7356f85119e3eca194802e3bfef0`; focused LISS-0596
passed 109/109, inherited cohort 807/807, and spec verification 161/161.
Same-context review accepted Phase 2 Green and approved Phase 3 disposition
review within the same 17 production paths. Commit-SHA verification remains
pending; see the [Phase 2 result review](../reviews/2026-12-13-liss-0596-phase2-result-review-summary.md).
