# Adjudicator Review — LISS-0595 live copy-helper test correction

## Review Target

- Artifact: `tests/test_liss_0593_guard_composition_red.py::test_g05_copy_parser_dependencies_projects_only_matching_unitarity_shape`.
- Current phase: Phase 2 Green is paused; the accepted Phase 1 Red case was found to exercise a generated candidate helper instead of the live `tests.liss_0591_guard_support` implementation.
- Requested approval: authorize one bounded Phase 1 Red correction, then re-review and accept the exact corrected test artifact.
- Approval type: phase.
- Approved scope: change only the new test's helper binding so it invokes the live `tests.liss_0591_guard_support` module. Preserve the test node ID, three `parser-only` / `pre` / `post` scenarios, exact facade and six-successor checks, existing test IDs, historical fixtures, and all unrelated test assertions. Keep the two expected Red cases registered in Active-Red and synchronize every LISS-0595 Active-Red phase entry with the issue's current correction phase.
- Implementation allowed: no until the corrected test is independently reviewed and accepted.
- Post-review required: run the exact selector, composition and inherited consumer suites, root blocking suite, spec verification, and lifecycle checks; compare failure IDs to the current post-acceptance root result before resuming Phase 2.
- Execution batch ID: N/A.

## What Changed / Evidence

- The preceding copied-root Phase 1 correction was accepted at test SHA
  `2669f7a75ea919aec8d9e76de2b6669025879892f41bfeebc63f905c5d67d5d0`.
- The accepted test currently obtains `primary` through
  `carrier_module(1, True)`. That path constructs a staged candidate with
  `g_liss0595_support()` and therefore does not execute the live
  `tests/liss_0591_guard_support.py::copy_parser_dependencies` function being
  implemented. A Phase 2 trial against the live helper showed the source
  change cannot make the candidate-generated helper pass; the test harness
  remains stale.
- The trial implementation was reverted immediately. No Phase 2 source edit
  from that trial remains. The accepted test artifact remains unchanged at the
  SHA above.
- The root blocking run after acceptance ended `3464 passed, 11 deselected,
  10 failed, 142 errors` in 447.18s. The 11 deselections include the two new
  expected Red cases. Representative errors still arise from parser-only
  copied roots receiving successors and failing the post-shape check; the same
  failure classes were present in the prior run (`3463 passed, 9 deselected,
  10 failed, 142 errors`).
- Corrected test proposal: bind `primary` to the actual imported live support
  module; keep the existing three shape cases and assertions. Before source
  implementation, parser-only and pre-split cases should fail at the current
  unconditional copy/post-shape assertion while the post-split case passes.

## Why It Matters

Phase 2 cannot be validated by a regression test that executes a detached
test-only candidate rather than the live shared helper. The bounded test
correction makes the Red/Green signal observe the implementation boundary
directly while preserving the reviewed source-shape contract.

## Adjudicator Checklist

- [x] The phase is correct.
- [x] The included context is sufficient.
- [x] The omitted context is acceptable.
- [x] Assumptions are visible.
- [x] Open decisions are either answered or intentionally deferred.
- [x] Deterministic verification is adequate for this step.
- [x] The approval type and scope are explicit.
- [x] Implementation permission is explicit and is not inferred from scope approval.
- [x] Any post-review requirement and execution batch are recorded.

## Decision

- [x] Approved
- [ ] Approved with comments
- [ ] Rejected
- [ ] Needs ADR

Decision: Adjudicator approved this bounded Phase 1 correction on 2026-12-04.
Implementation permission: no. Same-context review passed at test artifact SHA
`ea6a4540bcb9e0520ef449b318997194ad77f40715a2ac128066336cdb3f0a3a`; see
[review summary](2026-12-04-liss-0595-live-copy-helper-red-review.md).
Next separate gate: Adjudicator acceptance of that exact test artifact.

Adjudicator accepted test artifact SHA
`ea6a4540bcb9e0520ef449b318997194ad77f40715a2ac128066336cdb3f0a3a` on
2026-12-04. This accepts the Phase 1 test only. Post-review focused,
consumer, root, spec, and lifecycle verification remains required before
resuming the previously approved Phase 2 implementation.
