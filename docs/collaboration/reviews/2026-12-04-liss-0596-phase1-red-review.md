# LISS-0596 Phase 1 Red review summary

## Review packet

- Scope: Phase 1 Red only for the accepted TypeChecker/Parser residual-body split, exact predecessor projections, and the amended 16-carrier inventory.
- Canonical documents: [spec](../../specs/typechecker-parser-residual-body-split.md), [Issue](../../issues/LISS-0596-typechecker-parser-residual-body-split.md), [WP-0176](../../work-plans/WP-0176-responsibility-split-batch-program.md), [Phase 0 amendment](2026-12-04-liss-0596-inventory-scope-amendment.md), [carrier 16 execution approval](2026-12-04-liss-0596-carrier16-phase1-request.md).
- Changed files: LISS-0596 Red module/support and 17 exact fixtures; Active-Red manifest; four inventory/carrier compatibility files (`tests/liss_0593_guard_support.py`, `tests/test_liss_0591_guard_migration_red.py`, `tests/test_liss_0593_guard_composition_red.py`, `tests/test_liss_0594_unitarity_family_red.py`); Issue/spec/WP and review records. No production source changed.
- Findings:
  1. The initial 15-carrier set omitted the LISS-0591 B08 test, which independently constructs the inventory list. Phase 0 was amended and accepted; carrier 16 is now included with an exact original snapshot and one candidate projection.
  2. LISS-0593 `NEW_TESTS`/`NEW_FIXTURES` semantic sets remain unchanged. The separate `new_test_paths()` projection composes successor test and fixture paths; LISS-0594 remains outside the 26-path semantic cohort.
  3. The candidate B08 carrier is pinned at SHA-256 `6994f0f3e70b6a88b5f90b795cb93366dce9eb93693809f85e6cebd256a4a606`; historical readers return only the original fixture bytes and reject any other byte shape.
- Dispositions: apply the exact 16-carrier projection; keep the expected C03 ownership failure as Red; do not weaken predecessor negative controls; do not change production code before the separate Phase 2 approval.
- Remaining blockers: Adjudicator test review/acceptance. The only Red failure is C03, because `calls.py` and `statements.py` do not exist yet. Phase 2 remains unauthorized.
- Verification result: focused LISS-0596 module — 14 passed, 1 expected failure (C03); inherited focused cohort — 511 passed, 1 expected failure (C03); direct carrier/inventory checks — 5 passed; Active-Red lifecycle — passed; `git diff --check` — passed. Repository root suite — 3,628 passed with the Active-Red module excluded per CI. Spec verification — 161/161 passed.
- Tested SHA/environment, focused versus all-blocking evidence: base SHA `d79fd9cf7eaaf705c5d97d76c2ec1a34657d10d4`; worktree dirty, so results are provisional, not commit-SHA evidence. Python 3.12.6, macOS 27.2.1 arm64. Commands: `python3.12 -m pytest tests/test_liss_0596_residual_body_split_red.py -q --tb=short`; inherited cohort command in the trace/verification record; CI-equivalent `python3.12 -m pytest tests/ -q --ignore=tests/test_liss_0596_residual_body_split_red.py --tb=short` (exit 0, 3,628 passed, 462.25s); `python3 tests/spec_verification/run_all.py` (exit 0, 161/161); `python3.12 scripts/check-test-lifecycle.py` (exit 0).
- New/resolved failures, root causes, affected/unassessed suites and exclusions: initial copied-root runs exposed the missing carrier 16 and stale expected candidate; both are corrected. Final inherited focused run has no inherited failures. The one excluded root-suite file is the registered Active-Red test module; its expected C03 Red was run separately. No pre-implementation commit exists, so dirty-worktree results do not establish final commit verification.
- Spec-to-change mapping and assertion/behavior changes: C01/C02 preserve facade identities and mutable state; C03 inventories exact unique owners and is expected Red before implementation; C04 tests actual compile and Parser entrypoints; C05 freezes facade and carrier evidence and path sets; P/T clauses preserve parser cursor/coordinator exposure. The sole predecessor assertion adjustment extends the B08 closed inventory with `new_test_paths()`; its historical return assertion and extra/missing controls are unchanged.
- Consumer import compatibility and structural-budget dispositions: actual production entrypoints `compile_source` and `Parser.parse` exercised; LISS-0590 through LISS-0594 inherited consumers exercised in the focused cohort and root suite. Dynamic/reflection residual risk remains as stated in the spec. No implementation bodies were moved, so no post-split per-file source budget disposition is claimed.
- Effective review route, measurement evidence and unavailable review/budget gaps: `runtime-routing.toml` selects `same_context`; no enabled `large_change` override. The in-session review is weaker than a separate-context review and does not replace Adjudicator acceptance. No model switch was available. The tree is dirty, so commit-based diff-size/structure measurements are unavailable.
- Next approval required: Adjudicator Phase 1 Red test review/acceptance. Phase 2 implementation requires separate approval.

## Same-context reviewer result

- Role: reviewer; specification, Phase 0 amendment, Phase 1 request, tests,
  carrier fixtures and current verification results were re-read from disk.
- Findings: no blocking Phase 1 Red defects found. Carrier 16 changes only the
  B08 expected inventory composition; the original baseline result and both
  negative controls remain present. The copied-root inventory projection
  preserves the 26-path semantic cohort and adds successor paths separately.
- Disposition: C03 remains the single expected Red because the accepted
  successor modules do not exist before Phase 2. No production change is
  present. Recommend Phase 1 Red acceptance; do not infer Phase 2 permission.
- Verification repeated during review: LISS-0596 Red module 14 passed / 1
  expected C03 failure; lifecycle passed; spec verification 161/161; diff
  check passed. The earlier CI-equivalent 3,628-test result remains applicable
  because subsequent edits were documentation-only.
- Isolation: `same_context`, weaker than a separate-context review and not a
  substitute for Adjudicator acceptance.
- Adjudicator decision: Phase 1 Red accepted 2026-12-04. Phase 2 implementation
  approval remains separate.

## Evidence links

- Canonical Register: repository canonical register (no rule change proposed).
- Representative Trace: [WP-0176 model proposal](../traces/2026-12-04-wp-0176-batch-model-proposal.md).
- Detailed Evidence: [LISS-0596 exact source and carrier fixtures](../../../tests/fixtures/liss_0596/), [carrier 16 Phase 1 request](2026-12-04-liss-0596-carrier16-phase1-request.md), [scope amendment](2026-12-04-liss-0596-inventory-scope-amendment.md).
