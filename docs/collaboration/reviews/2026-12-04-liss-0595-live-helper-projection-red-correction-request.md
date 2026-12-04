# Adjudicator Review — LISS-0595 live-helper projection Red correction

## Review Target

- Artifact: `tests/test_liss_0593_guard_composition_red.py` G05 exact live-generator case and `g_liss0595_support()` candidate composition; Active-Red lifecycle entry for the existing G05 node.
- Current phase: Phase 2 is paused after the accepted live-helper test exposed a second test-harness coupling.
- Requested approval: authorize one bounded Phase 1 Red correction, followed by review and acceptance of the exact corrected test artifact.
- Approval type: phase.
- Approved scope: update only `g_liss0595_support()` in the existing LISS-0593 composition test module so its generated candidate models the approved source-shape-sensitive copy rule: parser-only roots and historical-facade roots do not get successors; an exact post-split facade may receive the six exact hash-pinned successors and then pass full shape validation. Register the already-existing `test_g05_live_generator_and_installed_caller_match_exact_repaired_bytes` node as an expected Active-Red case for this correction. Preserve all test IDs, existing shape scenarios, historical fixtures, and unrelated assertions. Synchronize all LISS-0595 Active-Red phase fields with the issue phase.
- Implementation allowed: no until the corrected test artifact is reviewed and accepted.
- Post-review required: run the four affected Red nodes (three shapes plus the G05 byte pin), full composition, inherited consumer suites, root blocking, spec verification, and lifecycle checks. Compare root IDs with `/private/tmp/liss-0595-phase1-live-helper-post-review-baseline.json` before resuming Phase 2.
- Execution batch ID: N/A.

## What Changed / Evidence

- The Adjudicator accepted the live-helper test artifact at SHA
  `ea6a4540bcb9e0520ef449b318997194ad77f40715a2ac128066336cdb3f0a3a`.
  Its new three-shape test correctly calls the live `tests.liss_0591_guard_support` module.
- A Phase 2 implementation trial changed only the live support helper. The
  three direct behavior cases passed, but the accepted G05 exact-byte case
  failed because `g_liss0595_support()` still generates the previous
  unconditional copy implementation. The trial was reverted; no Phase 2 code
  change remains.
- Current test state after reverting the implementation trial: the live G05
  exact-byte test passes; the three-shape test has 2 expected Red / 1 pass.
  The current test artifact remains at SHA
  `ea6a4540bcb9e0520ef449b318997194ad77f40715a2ac128066336cdb3f0a3a`.
- Post-review root baseline for that artifact is captured in
  `/private/tmp/liss-0595-phase1-live-helper-post-review-baseline.json` with
  JUnit XML at `/private/tmp/liss-0595-live-helper-pre-green.xml`: 3,464
  passed, 11 deselected, 10 failed, 142 errors. The exact failed/error IDs are
  recorded there; failures are LISS-0590 O09 (8) and LISS-0593 F06/F10 (2),
  while setup errors span copied-root consumers in LISS-0585 through LISS-0590.

## Why It Matters

The accepted test calls the live implementation, but G05 also verifies that
the installed copied-root support carrier equals a pinned candidate byte for
byte. If the candidate generator remains unconditional, a correct Green
implementation will fail that exact-byte test. Updating the candidate and
registering the exact-byte assertion as expected Red makes both behavioral
and composition contracts observable before implementation.

## Review follow-up

- Bounded Phase 1 correction approved by the Adjudicator on 2026-12-04.
- Corrected test SHA: `9123c3b8c25ddc142ac9ef0c34accab1728b841ca9ab22088ee28ec4f0403a3d`.
- Same-context review: `2026-12-04-liss-0595-live-helper-projection-red-review.md`.
- Verification: focused 3 expected failures / 1 pass; full composition 236
  passes / the same 3 expected failures. Root, inherited consumers, and spec
  verification remain pending Phase 1 acceptance.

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
