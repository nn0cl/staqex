# 2026-10-23 — LISS-0594 Unitarity family Phase 0 design

## Request

- Date: 2026-10-23 Asia/Tokyo
- User request: continue after closing LISS-0593; prepare the next source
  decomposition candidate.
- Current phase: Phase 0 design proposal only.
- Canonical issue: [LISS-0594](../../issues/LISS-0594-unitarity-check-family-separation.md)
- Specification: [proposed U01–U10](../../specs/unitarity-check-family-separation.md)
- AI planning record: AIP-0594-001, proposed in the issue.

## Context and routing

- Included: accepted WP-0175 inventory, target implementation, pipeline
  caller, direct/inherited tests, relevant LISS-0411/LISS-0436 safeguards,
  local issue/spec conventions, verification and structure policies, runtime
  routing, and process lessons already applied in the design-intake context.
- Omitted: unrelated implementation families, broad historical deletion
  audit, full root test execution, dynamic external-consumer claims, and all
  test/source edits.
- Assumption: “continue” after the prior closeout authorizes only the next
  candidate's Phase 0 investigation/design; it does not accept a new spec or
  authorize Red/implementation.
- Open decisions: exact module grouping; disposition of classical
  measurement eligibility and shared `_children`; later human acceptance of
  U01–U10.
- Route: Codex host; deterministic repository inspection; implementation not
  requested. Runtime review isolation is `same_context`; implementation is
  `host`, but no implementation phase is authorized.
- Privacy: repository-local source and test evidence only; no external/private
  payload.

## Attempt 1

- Environment: local macOS desktop repository, branch
  `codex/liss-0594-unitarity-family-design`, base
  `93a2548ae168a70a3c3340bf79533de95828dc39`.
- Model/reasoning as displayed: N/A; not exposed in task context.
- Scope: map the current responsibility and consumer boundary and prepare a
  dedicated Phase 0 acceptance proposal.
- Result: prepared proposed issue/spec and this trace; no test or production
  changes and no execution verification claimed.
- Decision boundary: U01–U10 and the bounded responsibility proposal are
  accepted; Phase 1 still needs distinct approval.
- Adjudicator decision: explicitly accepted LISS-0594 Phase 0 U01–U10 on
  2026-10-23. This does not authorize Phase 1 Red.
- Token use: N/A; unavailable to the agent.

## Verification / next safe action

- Checks: `git status`, branch and HEAD inspection; source/caller/test search;
  manual cross-check of issue/spec links and approval wording.
- Result: design evidence only. No tests run because no code/tests were
  changed or authorized.
- Changed files: issue, proposed spec, trace, and WP-0175 status pointer.
- Next: [LISS-0594 Phase 1 Red execution approval](../../issues/LISS-0594-unitarity-check-family-separation.md)
  was received 2026-10-25; test-only cohort and lifecycle registration are now
  underway. The authored cohort has one expected structural Red and 23 focused
  passes, but six inherited exact-path guard nodes fail because they reject the
  new test module as an undeclared path. No predecessor guard was modified.
  A bounded compatibility-supplement design decision is required before
  modifying the accepted path contracts; Phase 1 review/acceptance remains
  pending.

## Phase 1 execution record — 2026-10-25

- Current tree: dirty, HEAD `93a2548ae168a70a3c3340bf79533de95828dc39`;
  macOS 27.0.1 arm64, CPython 3.12.6, pytest 9.0.3.
- Focused new plus direct/adjacent consumers: 23 passed / 1 expected Red.
- Spec verification: 161/161 PASS; active-Red lifecycle: one entry, PASS.
- Broad pytest excluding only the new active-Red module: 3,583 passed / 6
  failed. All failures share the predecessor guard's exact new-test-path
  assertion (LISS-0591 P10, LISS-0592 R06, LISS-0593 F09 pre/post and G07
  pre/post); they are induced by this new path. No prior equivalent root run
  was captured, so no unrelated baseline comparison is claimed.
- No implementation or prior guard changes. `git diff --check` PASS.

## Phase 2 implementation attempt — 2026-12-01

- Adjudicator explicitly approved Phase 2 Green/implementation on 2026-12-01.
- Implementation route: host; review route: `same_context` per the live
  runtime-routing file. Review isolation is weaker than separate context.
- Scope: move the accepted Unitarity implementation functions behind the
  existing `check_unitarity` entry point, preserving their AST bodies and
  consumer behavior. No semantic, diagnostic, threshold, or policy edits.
- Candidate ownership: public orchestration facade; AST traversal;
  closed-expression probes; quantum/classical lineage; Evolve transparency;
  expression-site diagnostics; Operator matrix/Hermiticity checks.
- Immutable-source comparison: all 22 original function ASTs were found in
  the split modules/facade; none are missing. `_eval_closed_arith` has one
  readability-only AST change: local names `l`/`r` became
  `left_value`/`right_value`. Every other function AST is unchanged.
- Focused behavior and consumers after import corrections:
  `python3.12 -m pytest tests/test_liss_0594_unitarity_family_red.py
  tests/test_liss_0411_static_operator_resolution_red.py
  tests/test_liss_0436_evolve_times_block_transparency_red.py
  tests/test_liss_0376_unitarity_superpose_dispatch_red.py -q
  -k 'not phase1_structure_moves_recursive_walker_out_of_public_module'`:
  29 passed, 1 deselected before the final test correction; the complete
  corrected focused set then passed 30/30. Compilation, Ruff, and spec
  verification (161/161) passed. The corrected structure test was separately
  run against the immutable original facade and produced the intended Red.
- Blockers discovered: the accepted structural test's global owner check
  reports an unrelated pre-existing `physical_axioms._op_name` as a duplicate
  after the Unitarity `_op_name` moves. The inherited LISS-0591/0592/0593
  copied-root consumers also freeze the old `unitarity_check.py` bytes and
  reject this authorized source split. These are test/spec compatibility
  boundaries; no assertion, snapshot, or predecessor guard was changed.
- The corrected Phase 1 test passed same-context re-review and was accepted
  by the Adjudicator on 2026-12-01 for SHA-256
  `6a2d6e00d960161205185c36ae4de24a34d9ed23abfbf536b257aa270e767007`.
  LISS-0595 S01–S11 guard-compatibility Phase 0 proposal was also accepted on
  2026-12-01. Separate Phase 1 Red execution approval for LISS-0595 is still
  required.
- The structural cohort now passes against the split-source worktree, so its
  Active-Red exclusion was retired. Current lifecycle reports zero active Red
  entries. This is not full Phase 2 Green because inherited guard
  compatibility remains unresolved.
- No broad final verification, Phase 3 review, commit, push, PR, or merge is
  claimed. The copied-root guard failures remain unresolved; predecessor
  guards and fixtures were not modified.
- Actual token usage: unavailable to the agent.
