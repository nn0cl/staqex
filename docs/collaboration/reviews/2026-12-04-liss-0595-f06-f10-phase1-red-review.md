# Review Summary — LISS-0595 S12/S13 Phase 1 Red

## Scope and phase

- Approved scope: F06 exact successor-path correction, F10 exact-carrier
  composition coverage, and Active-Red registration under accepted S12/S13.
- Current phase: Phase 1 Red supplement for F06/F10.
- Review isolation: `same_context`, weaker than `separate_context`. The host
  could not switch model in-session and reviewed the exact on-disk artifacts.
- Implementation permission: none. Phase 2 must wait for Adjudicator
  acceptance of both exact test SHAs.
- Next requested approval: Phase 1 Red acceptance for
  `tests/test_liss_0593_pure_families_red.py` SHA
  `41117e99726b5e0888d96b6f9ba07c2780a0c630eced3d7f0f4c456a459ee320` and
  `tests/test_liss_0593_guard_composition_red.py` SHA
  `01823976ccd50bb9f9bd2a9a577db6b63dc30e819addf437165755d643d34a8f`.

## Re-read artifacts

- `docs/specs/unitarity-source-split-guard-compatibility.md`, accepted S12/S13.
- `docs/issues/LISS-0595-unitarity-source-split-guard-compatibility.md`.
- `tests/test_liss_0593_pure_families_red.py`, changed F06 assertion and
  unchanged F10 assertion.
- `tests/test_liss_0593_guard_composition_red.py`, exact candidate and
  one-byte negative-control test.
- `tests/liss_0591_guard_support.py`, exact successor inventory, hashes,
  post-shape validator, and historical facade projection.
- `tests/liss_0593_guard_support.py`, current historical carrier projection,
  which correctly rejects the new candidate as expected Red.
- `docs/testing/active-red-tests.toml` and the Phase 1 execution request.

## Findings and disposition

1. **F06 exact path boundary — pass.** The test derives the allowed successor
   set from the reviewed LISS-0591 inventory only after the real source-shape
   validator passes. It retains all historical production digest checks and
   uses historical facade bytes for the changed facade.
2. **F10 candidate and negative control — pass as Red coverage.** The new test
   builds the exact G05 candidate, proves a one-byte-extended carrier is
   rejected, then asserts that the exact candidate projects to historical
   evidence. The final assertion is the intended expected Red because the
   current LISS-0593 projection accepts only its older carrier shape.
3. **Existing F10 coverage — expected Red.** Its existing node remains
   unchanged and is registered in Active-Red. It rejects the currently
   installed exact LISS-0595 carrier for the same missing projection rule.
4. **Scope — pass.** Only the F06 assertion, the G01 exact hash pin for that
   changed test file, the new F10-focused test, and Active-Red records changed
   for this supplement. No support helper, fixture, production source, or
   unrelated assertion changed in Phase 1.
5. **Open expected failures — none beyond the two registered F10 nodes.**
   The initial F06 failure during test construction was caused by reading the
   changed facade through the old projection; the test now uses the validated
   LISS-0591 historical facade reader and passes.

## Deterministic verification

Environment: macOS 27.2.1 arm64, CPython 3.12.6, pytest 9.0.3, Ruff.

- Focused F06/F10 selector: **1 passed, 2 expected Red**.
- LISS-0593 pure-family + composition suites: **337 passed, 2 expected Red**.
- Inherited LISS-0591/0592/0593 guard suites: **345 passed, 1 expected Red**;
  only the new composition test is present in this selection.
- Active-Red lifecycle: passed, `ACTIVE_RED_LIFECYCLE_OK entries=2`.
- Ruff: passed.
- Document lifecycle: passed.
- `git diff --check`: passed.
- Root, adjacent, and spec verification: not rerun after Phase 1 test edits;
  these are required after human acceptance and before Phase 2 resumes.
- The prior Phase 2 root run before this Phase 1 correction is
  `/private/tmp/liss-0595-phase2-root.xml`: 3,625 passed, 2 failed, 0 errors.
  Both failures are the two F10 boundaries now represented by Active-Red.
- The Adjudicator accepted both Phase 1 test SHAs on 2026-12-04. Post-
  acceptance: focused F06/F10 selector 1 pass / 2 expected Red; inherited
  guard suites 345 pass / 1 expected Red; adjacent consumers 50/50; spec
  161/161. Root with the two approved F10 deselections passed 3,626 with 0
  failures and 0 errors. Compared with the previous root (3,625 pass, F06 and
  F10 failed), F06 is resolved and the two F10 nodes are accepted Red
  exclusions. JUnit: `/private/tmp/liss-0595-s12-s13-postacceptance.xml`.
- Phase 2 implementation request is recorded in
  `2026-12-04-liss-0595-s12-s13-phase2-implementation-request.md`; no S12/S13
  implementation edit has been made.

## Blockers and decision

No test-design blocker found. The two F10 failures are intentional and
implementation-dependent. Human acceptance is recorded; implementation still
requires its separate Phase 2 approval.

- [x] Same-context review completed.
- [x] Adjudicator accepts both exact Phase 1 test artifacts.
- [x] Post-acceptance root, consumer, and spec verification completed.
- [ ] Phase 2 approval/continuation confirmed separately.
