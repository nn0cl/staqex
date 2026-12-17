# Review Summary — LISS-0596 inherited-consumer Phase 0 amendment

## Review packet

- Scope: investigate and specify the inherited LISS-0590–0593 failures after the LISS-0596 Phase 2 candidate; no implementation or test edits authorized.
- Canonical documents: LISS-0596 specification, Issue, WP-0176, accepted 2026-12-10 inherited-reader Phase 0 design, refactor-autonomy policy, verification policy, runtime routing, source-code-quality, and process lessons.
- Changed files: two review artifacts only; no source/test/fixture edits were made during diagnosis.
- Findings: inherited cohort reports 746 passed / 61 failed; sampled failures identify owner-binding instrumentation, missing parent package context, partial-root false classification, and successor dependency leakage into parser-only roots.
- Dispositions: stop Phase 2 completion; the user accepted the bounded Phase 0 scope amendment on 2026-12-13. Preserve production paths and accepted behavior assertions. Treat O03/O04 monkeypatch target as an explicit ambiguity boundary; if it is judged a supported public compatibility contract, stop before changing its test observer.
- Remaining blockers: Phase 1 Red correction is approved and in progress; test review/acceptance and renewed Phase 2 remain separate.
- Verification result: `python3.12 -m pytest tests/test_liss_059[0-4]*.py -q` completed with 746 passed, 61 failed in 669.75s. Four representative failures reproduced individually. No root all-blocking run. Spec/lifecycle checks are not part of this amendment review.
- Tested SHA/environment, focused versus all-blocking evidence: HEAD `91f0f7a1268536095ec6f15130004f36201d7709`, dirty worktree; CPython 3.12.6, pytest 9.0.3. Focused LISS-0596 was previously 103 passed; inherited cohort 746/61; all-blocking not run.
- New/resolved failures, root causes, affected/unassessed suites and exclusions: 61 inherited failures grouped in the request. LISS-0594 was included in the command and had no reported failures. No root suite evidence.
- Spec-to-change mapping and assertion/behavior changes: no tests or production changed. Proposed Phase 1 observer retarget for O03/O04 preserves the factory-count/identity/error assertions and requires explicit acceptance; all other assertions, snapshots, and exclusions remain frozen.
- Consumer import compatibility and structural-budget dispositions: production consumers were not modified; pending projection and owner-binding compatibility evidence.
- Effective review route, measurement evidence and unavailable review/budget gaps: `same_context`; weaker than `separate_context`. Reviewer re-read current request, the accepted Phase 0 design and Phase 2 summary, verification policy, runtime routing and settings, source-code-quality, support implementations, representative failure output, and matching process lessons. Host cannot switch models in-session. No clean diff/structure measurement claimed.
- Next approval required: AI-delegated Phase 1 test review/acceptance after execution. This request grants no product implementation, commit, push, PR, or merge permission.

## Evidence links

- Canonical Register: [LISS-0596](../../issues/LISS-0596-typechecker-parser-residual-body-split.md)
- Representative Trace: [LISS-0596 inherited-guard trace](../traces/2026-12-10-liss-0596-phase0-handoff.md)
- Detailed Evidence: [scope amendment request](2026-12-13-liss-0596-inherited-consumer-phase0-amendment-request.md), [accepted inherited-reader Phase 0 design](2026-12-10-liss-0596-inherited-guard-phase0-design.md), [Phase 2 renewal summary](2026-12-13-liss-0596-phase2-renewal-review-summary.md)
