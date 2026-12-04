# Adjudicator Review — LISS-0595 copied-root helper scope correction

## Review Target

- Artifact: `tests/test_liss_0593_guard_composition_red.py` copied-root projection and `g_liss0595_support`'s expected `copy_parser_dependencies` composition.
- Current phase: Phase 2 Green is paused after the declared root blocking suite exposed cross-issue consumer errors.
- Requested approval: authorize one bounded Phase 1 Red correction to the existing LISS-0593 composition test module; then review and accept that exact test artifact.
- Approval type: phase.
- Approved scope: specify and test when the shared `copy_parser_dependencies()` adds LISS-0594 Unitarity successors. Parser-only roots and roots without the exact post-split facade must not receive orphan successor files. A root that carries the exact reviewed post-split facade may receive all six successors with exact hashes and a final post-shape assertion. Add the needed regression control in the already-declared `tests/test_liss_0593_guard_composition_red.py` path; do not add another test module. Preserve historical fixtures, source hashes, unrelated guard behavior, and existing test IDs.
- Implementation allowed: no code implementation until the corrected Red test is reviewed and accepted. The prior Phase 2 approval remains recorded but paused.
- Post-review required: run the new copy-scope control, LISS-0591/0592/0593 consumer suites, the LISS-0594 focused suite, and root blocking suite; review the exact artifact SHA and obtain human acceptance before resuming Phase 2.

## What Changed / Evidence

- The S05/R06 test correction was accepted at SHA
  `1e40392f719281382924a6a6369d62d01e7f1e576aecb9da6439ac094a69fac8`.
  GU01 has been reconciled to that accepted artifact.
- Phase 2 changed only the `production_paths()` return to preserve the
  historical inventory while retaining exact combined-set validation. The
  focused behavioral suite then passed 50/50 and the three inherited guard
  suites passed 342/342.
- Root blocking command, with the nine Active-Red deselections, ended
  `3463 passed, 9 deselected, 10 failed, 142 errors` in 449.92s.
- Representative setup traceback: an LISS-0585 parser-only fixture called
  `copy_parser_dependencies()`. The helper unconditionally copied six
  Unitarity successors and then called `unitarity_source_shape()`, which failed
  because the destination intentionally had no `unitarity_check.py` facade.
  The root cache shows corresponding failures across LISS-0585 through
  LISS-0590 and LISS-0593 copied-root consumers. Detailed root output is
  provisional because the working tree is dirty; failure IDs remain recorded
  in `.pytest_cache/v/cache/lastfailed` until the next pytest run.
- The focused G05 exact-byte test currently expects the unconditional helper
  composition, so implementation-only correction would leave the reviewed
  test contract stale. This request authorizes only the new Red tests and their
  exact expected projection, not implementation.

## Why It Matters

The shared parser dependency copier serves older parser guard tests as well as
LISS-0595 source-split consumers. Copying Unitarity siblings into every temp
root adds files unrelated to that root's purpose and breaks old consumers. The
copy boundary must be explicit and tested before implementation changes resume.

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

Decision: Adjudicator approval received 2026-12-03 for the bounded Phase 1
Red test correction described above. Implementation permission: no. The
same-context review passed at test artifact SHA
`2669f7a75ea919aec8d9e76de2b6669025879892f41bfeebc63f905c5d67d5d0`; see
[review summary](2026-12-03-liss-0595-copy-helper-scope-red-review.md).
Next separate gate: Adjudicator acceptance of that exact test artifact.
