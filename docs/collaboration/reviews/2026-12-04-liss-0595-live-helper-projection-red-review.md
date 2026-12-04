# Review Summary — LISS-0595 G05 candidate-byte projection Red correction

## Scope and phase

- Approved scope: bounded Phase 1 test correction only, as recorded in
  `2026-12-04-liss-0595-live-helper-projection-red-correction-request.md`.
- Current phase: Phase 1 Red projection correction.
- Review isolation: `same_context`; weaker than `separate_context`. The host
  could not switch model in-session, so this review used the same host/model.
- Implementation permission: none. Phase 2 remains paused until the
  Adjudicator accepts the exact reviewed test artifact.
- Next requested approval: Phase 1 Red acceptance for test SHA
  `9123c3b8c25ddc142ac9ef0c34accab1728b841ca9ab22088ee28ec4f0403a3d`.

## Re-read artifacts

- `docs/specs/unitarity-source-split-guard-compatibility.md`, requirements
  S01–S11 and G05 composition contracts.
- `docs/issues/LISS-0595-unitarity-source-split-guard-compatibility.md`.
- `tests/test_liss_0593_guard_composition_red.py`, including the candidate
  generator, three-shape behavior test, exact-byte G05 node, and fixtures.
- `tests/liss_0591_guard_support.py`, the live helper called by the behavior
  test; it remains unchanged by this correction.
- `docs/testing/active-red-tests.toml` and the bounded approval request.

## Findings and disposition

1. **Candidate projection matches the approved shape contract — pass.** The
   candidate generator returns without adding successors for parser-only and
   historical-facade roots; for the exact post-split facade it validates the
   allowed existing successor set, copies only hash-pinned successors, and
   validates the complete post shape.
2. **The tests exercise the live helper and exact candidate composition —
   pass as Red coverage.** The three-shape test directly calls
   `tests.liss_0591_guard_support.copy_parser_dependencies`; the existing G05
   byte-pin compares the live carrier to the regenerated candidate.
3. **Test IDs and unrelated assertions — no change found.** The existing G05
   node is registered; the shape parameter cases are individually registered
   as Active-Red. No production implementation file was changed for this
   correction.
4. **Expected Red nodes — accepted as the Phase 1 result, subject to human
   acceptance.** Parser-only and pre-facade behavior fail because the live
   helper currently copies successors unconditionally; G05 exact-byte fails
   because the live carrier has not yet adopted the candidate projection.
   The post-facade case passes.
5. **Isolation limitation — disclosed.** A separate-context review was not
   performed; this same-context review is weaker and does not replace
   Adjudicator acceptance.

## Deterministic verification

Environment: repository worktree `/Users/nn0cl/Documents/git/qpex`, Python
3.12, pytest, Ruff. Tested test-file SHA:
`9123c3b8c25ddc142ac9ef0c34accab1728b841ca9ab22088ee28ec4f0403a3d`.

- Focused three-shape plus G05 byte-pin: **3 failed, 1 passed**, exactly the
  three registered expected-Red nodes; the post-shape case passed.
- Full LISS-0593 composition suite: **236 passed, 3 failed**, exactly those
  same expected-Red nodes.
- Inherited consumer suites and root blocking: **not run in this review**;
  required post-review and post-acceptance, before Phase 2 resumes.
- Spec verification: **not run in this review**; required post-acceptance.
- Active-Red lifecycle: passed, `ACTIVE_RED_LIFECYCLE_OK entries=12`.
- Ruff: passed.
- Document lifecycle: passed.
- `git diff --check`: passed.

The inherited/root comparison baseline for the previously accepted live-helper
artifact is recorded at
`/private/tmp/liss-0595-phase1-live-helper-post-review-baseline.json` (3,464
passed, 11 deselected, 10 failed, 142 errors). The current artifact has one
additional Active-Red case, so root verification must use the current exact
manifest deselection count and compare failure/error IDs to that baseline.

## Blockers and decision

No test-design blocker found within the approved scope. The three Red failures
are intentional and implementation-dependent. Human acceptance of the exact
SHA is still required; no implementation permission is inferred.

- [x] Same-context review completed.
- [ ] Adjudicator accepts this exact Phase 1 test artifact.
- [ ] Post-acceptance consumer/root/spec verification completed.
- [ ] Phase 2 approval received separately.
