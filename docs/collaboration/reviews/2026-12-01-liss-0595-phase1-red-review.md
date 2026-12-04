# LISS-0595 Phase 1 Red review

## Review packet

- Scope: review the S01–S11 guard-compatibility acceptance tests after explicit
  Phase 1 Red execution approval.
- Canonical documents re-read: LISS-0595 Issue, accepted S01–S11 spec,
  LISS-0594 corrected-test review, `verification-policy.md`,
  `source-code-quality.md`, runtime routing, Active-Red lifecycle checker,
  and the test artifact below.
- Changed test artifact: the already-declared
  `tests/test_liss_0594_unitarity_family_red.py`, SHA-256
  `df2cc4c352df76724bfb8503a9ca70295b24380b33a2e1cd0479cf20e913862d`.
  Lifecycle artifact: `docs/testing/active-red-tests.toml`, with nine exact
  intended Red nodes. No predecessor fixture, guard support, carrier, or
  production source was edited for LISS-0595.

## Findings and dispositions

- S01: predecessor baselines are read without modification; pre-split bytes
  come from the pinned Git commit and are checked against the frozen digest.
  Inherited suites keep their prior test IDs and semantic cohorts.
- S02–S03: the successor inventory is the facade plus six explicit modules,
  each pinned by path and SHA-256 in the test. Pre- and post-split roots are
  independently constructed and their paths asserted before reads.
- S04–S05: positive expectations require the old facade projection and exact
  successor production inventory. Both currently fail against the unchanged
  predecessor consumer, as intended Red.
- S06: static private-helper import edges are enumerated; external imports
  through `unitarity_check` are constrained to `check_unitarity`. The existing
  LISS-0594 tests exercise the public facade, pipeline import, and diagnostics.
  Static discovery cannot prove dynamic or external consumers; that remains a
  documented limitation.
- S07: the actual LISS-0591 B03/B07, LISS-0592 R06, and LISS-0593 F09/G07
  copied-root consumers were run. Their 16 failures all terminate at the same
  frozen LISS-0590 O07 facade-SHA assertion. 326 other consumer cases pass.
- S08: missing-source controls pass; changed-byte controls fail for each of
  the seven successor paths, as intended Red. Unexpected path rejection is
  present. The positive exact-inventory test independently fails today, so
  the negative path check is not being treated as proof of positive support.
- S09: the established single follow-on path and historical cohort controls
  remain in the existing module. No second test path was added.
- S10: no historical carrier snapshot or live guard support was changed.
- S11: final-SHA all-blocking verification is not applicable in Phase 1 and
  remains required after implementation and final commit.

## Deterministic verification

- Focused command:
  `python3.12 -m pytest -q tests/test_liss_0594_unitarity_family_red.py --tb=short`
  — 26 passed, 9 expected Red, 2.21s.
- Actual inherited consumers:
  `python3.12 -m pytest -q tests/test_liss_0591_guard_migration_red.py tests/test_liss_0592_guard_migration_red.py tests/test_liss_0593_guard_composition_red.py --tb=short`
  — 326 passed, 16 failed, 87.21s. The failure IDs are the B03/B07 eight
  variants, R06 four variants, and F09/G07 four variants recorded in the
  LISS-0595 issue. No other failure category appeared.
- `python3.12 scripts/check-test-lifecycle.py --as-of 2026-12-01` — passed,
  9 Active-Red entries. `git diff --check` — passed.
- Environment and tested tree: dirty worktree, HEAD
  `3a2b0bf71528108085ebdce8ce053d647fd5a330`; macOS 27.2.0 arm64,
  CPython 3.12.6, pytest 9.0.3. This is focused Red evidence, not all-blocking
  verification.

## Review disposition and approval gate

- Review route: `same_context` per `docs/collaboration/runtime-routing.toml`;
  weaker isolation than separate-context review. Reviewer role re-read the
  artifacts and deterministic results from disk. No model switch was available
  or requested by routing.
- No assertions were weakened, predecessor fixtures regenerated, or failures
  excluded. The nine expected failures are registered individually; the 16
  inherited consumer failures remain separately identified by root cause.
- Review result: pass for Phase 1 Red test quality and expected failure
  classification. The source-hash pins describe the currently proposed exact
  successor shape; if Phase 3 changes those bytes or paths, the tests require
  a fresh review and acceptance before implementation continues.
- Adjudicator acceptance of this exact Phase 1 Red cohort was received on
  2026-12-01 for SHA-256
  `df2cc4c352df76724bfb8503a9ca70295b24380b33a2e1cd0479cf20e913862d`.
  Following S09, the GU01 digest was reconciled in the accepted LISS-0594
  specification. Historical test evidence remains untouched.
- Next approval type: separate Phase 2 Green/implementation approval for the
  exact guard-carrier scope. Phase 1 acceptance does not grant implementation
  permission.
