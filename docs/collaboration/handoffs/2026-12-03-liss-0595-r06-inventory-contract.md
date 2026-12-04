# Agent Handoff — LISS-0595 copied-root composition

## Current State

- Current phase: proposed bounded Phase 1 Red correction for the G05 expected-byte generator; approval pending. Phase 2 is paused.
- User request: finish the source decomposition/compatibility task, then change WP-0175 to group related in-file organization work.
- Scope: exact LISS-0595 copied-root compatibility. The exact live-helper Phase 1 test has been reviewed and accepted; a candidate-byte alignment issue was found during Green.
- Out of scope now: modifying tests or implementation before approval of the G05 candidate correction; committing or delivering mixed WIP.

## Completed

- The live-helper test binding was accepted at SHA `ea6a4540bcb9e0520ef449b318997194ad77f40715a2ac128066336cdb3f0a3a`; its same-context review passed.
- Post-review focused results: 0594/adjacent 50 passed; spec 161/161; composition 237 passed / 2 expected Red; inherited consumer suites 343 passed / 2 expected Red.
- Root baseline, run with cache cleared and JUnit XML: 3,464 passed, 11 deselected, 10 failed, 142 errors in 436.45s. Exact test IDs are captured in `/private/tmp/liss-0595-phase1-live-helper-post-review-baseline.json`, with XML at `/private/tmp/liss-0595-live-helper-pre-green.xml`.
- A Phase 2 trial made the live helper's three shape cases pass but caused G05 exact-byte candidate comparison to fail. The implementation trial was reverted; no Phase 2 source change remains.
- [G05 candidate correction request](../reviews/2026-12-04-liss-0595-live-helper-projection-red-correction-request.md) proposes updating the test-side generated candidate and Active-Red registration. Wait for approval.

## Changed Files

- `tests/test_liss_0593_guard_composition_red.py` (accepted test SHA; do not change before approval)
- `docs/testing/active-red-tests.toml`
- `docs/issues/LISS-0595-unitarity-source-split-guard-compatibility.md`
- `docs/collaboration/reviews/2026-12-04-liss-0595-live-helper-projection-red-correction-request.md`
- `docs/collaboration/reviews/2026-12-04-liss-0595-live-copy-helper-red-review.md`
- `docs/collaboration/traces/2026-12-03-liss-0595-r06-inventory-contract.md`
- `docs/collaboration/process-lessons-log.md`

## Context Ledger

- Included: S01–S11, six pinned successor hashes, actual shared copier, pre/post shapes, G05 candidate-byte composition, JUnit baseline IDs.
- Omitted: broad LISS-0594 review and unrelated refactor candidates.
- Assumptions: parser-only and historical pre-split roots receive no successor modules; exact post-split facade roots receive all six pinned modules.
- Open decisions: accept reviewed test SHA `9123c3b8c25ddc142ac9ef0c34accab1728b841ca9ab22088ee28ec4f0403a3d`; then run post-acceptance consumer/root/spec checks and compare root IDs to the recorded baseline; Phase 2 requires separate approval.
- Review isolation: `same_context` per runtime routing.
- Implementation isolation: `host` per runtime routing.
- Requested model identifiers: none; capability-class routing.

## Next Safe Action

- Await Adjudicator acceptance of the reviewed exact test SHA. After acceptance, run inherited consumer, root-baseline, and spec verification; do not resume Phase 2 before those checks and a separate Phase 2 approval.

## Blockers

- Acceptance of the reviewed G05 candidate correction is pending.
- Root blocking remains failed at 10 failures / 142 errors; full Green has not been established.
