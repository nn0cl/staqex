# AI-delegated Phase 2 implementation decision — LISS-0596 class-body split

## Decision

- Decision maker: Codex, using the active human refactor-autonomy grant for LISS-0596.
- Phase 1: accepted after the same-context review in [Phase 1 Review Summary](2026-12-14-liss-0596-class-body-phase1-red-review-summary.md).
- Requested approval type: Phase 2 Green / implementation.
- Decision: approved for the exact in-scope Parser and TypeChecker class-body split.
- Implementation permission: yes, limited to the existing LISS-0596 source files and the 16 human-approved added production paths below.
- Not authorized: behavior/API changes, assertion or fixture edits, new production paths, feature removal, WP-0175 repair, commit, push, PR, CI dispatch, or merge.
- Required next step: Phase 2 implementation review and verification; Phase 3 and final verification remain separate AI-delegated decisions. Delivery remains a human gate.

## Exact added production paths

Parser:

- `compiler/staqex/parsing/parser_declarations.py`
- `compiler/staqex/parsing/parser_scientific.py`
- `compiler/staqex/parsing/parser_statements.py`
- `compiler/staqex/parsing/parser_expressions.py`
- `compiler/staqex/parsing/parser_operator_dsl.py`
- `compiler/staqex/parsing/parser_cursor.py`
- `compiler/staqex/parsing/parser_unit.py`

TypeChecker:

- `compiler/staqex/typechecking/checker_declarations.py`
- `compiler/staqex/typechecking/checker_bindings.py`
- `compiler/staqex/typechecking/checker_operators.py`
- `compiler/staqex/typechecking/checker_inference.py`
- `compiler/staqex/typechecking/checker_unit_setup.py`
- `compiler/staqex/typechecking/checker_operator_bindings.py`
- `compiler/staqex/typechecking/checker_typed_bindings.py`
- `compiler/staqex/typechecking/checker_state_bindings.py`
- `compiler/staqex/typechecking/checker_unit.py`

The already inventoried `parser.py` and `typecheck.py` facades may be edited to compose the mixins and preserve the public class objects. No path outside the existing LISS-0596 source inventory and these 16 additions is authorized.

## Phase 2 acceptance and implementation constraints

- Preserve outputs, diagnostics, ordering, exception type/timing, parser cursor and typechecker state ownership, public facade identity/module, constructor behavior, aliases and private module-global seams.
- Implement each mixin method from the accepted Phase 1 descriptor snapshot. The prior function-owner implementation stays in its current exact owner; do not duplicate business logic in the facade or mixin.
- Preserve `Parser.parse` and `TypeChecker.check_unit` behavior and ordering while moving coordinator steps into their reviewed coordinator modules.
- Add only imports required by the moved descriptors and their annotations. Do not copy broad facade import blocks.
- Do not edit accepted tests, support, baseline or fixtures during Green. If an accepted oracle is shown to contradict a compatibility contract, stop for a separately reviewed Phase 0/1 correction.
- Keep all created implementation modules cohesive and near the project target of about 300 physical lines where responsibility permits. Record any larger coordinator or mixin disposition.

## Declared verification gates

Run and report separately on the dirty worktree SHA and environment:

1. Focused Red contract: `python3.12 -m pytest -q tests/test_liss_0596_residual_body_split_red.py`.
2. Existing behavior/consumer tests: `python3.12 -m pytest -q tests/test_liss_0546_typechecker_families_red.py tests/test_liss_0547_parser_families_red.py`.
3. Inherited guards and consumer suites: `python3.12 -m pytest -q tests/test_liss_0590_operator_behavior_red.py tests/test_liss_0590_operator_consumers_red.py tests/test_liss_0590_operator_guard_migration_red.py tests/test_liss_0590_operator_ownership_red.py tests/test_liss_0591_behavior_red.py tests/test_liss_0591_consumers_red.py tests/test_liss_0591_guard_migration_red.py tests/test_liss_0591_ownership_red.py tests/test_liss_0592_boundary_red.py tests/test_liss_0592_consumers_red.py tests/test_liss_0592_guard_migration_red.py tests/test_liss_0592_serialization_red.py tests/test_liss_0593_guard_composition_red.py tests/test_liss_0593_pure_families_red.py tests/test_liss_0594_unitarity_family_red.py`.
4. Adjacent regression: LISS-0584/LISS-0585/LISS-0587/LISS-0588/LISS-0589 suites identified in the existing LISS-0596 verification record; record their exact command and outcome separately.
5. Spec and lifecycle: `python3.12 tests/spec_verification/run_all.py`, `python3.12 scripts/check-document-lifecycle.py`, `python3.12 scripts/check-test-lifecycle.py`, `python3.12 -m compileall -q compiler/staqex`, `git diff --check`.
6. All-blocking: match CI's active-Red exclusions using `python3 scripts/check-test-lifecycle.py --pytest-ignore-args`, then run `python3 -m pytest tests/ -q` with those returned arguments. The LISS-0596 active Red file remains separately run as focused evidence.

Consumer coverage must include cold imports, Parser and TypeChecker compilation entrypoints, serialization, constructor/subclass/instance behavior, and tests that monkeypatch the original module globals. Root all-blocking must be reported separately from focused and inherited runs. Final commit-SHA verification is still required after any authorized commit.

## Readiness and review

- Readiness sources: `docs/architecture/implementation-readiness.md`, `docs/architecture/project-structure.md`, `docs/architecture/testing-strategy.md`, `docs/at-tdd/process.md`, `docs/collaboration/verification-policy.md`, `docs/collaboration/source-code-quality.md`, and `docs/collaboration/runtime-routing.toml`.
- Process lessons applied: separate original function-body owners from facade/mixin descriptor owners; pin AST hashes under CPython 3.12.6; preserve minimal imports and copied-root historical projections; synchronize Issue/WP/spec/Active-Red after each delegated gate.
- Reviewer route: `same_context`, weaker than separate-context; review summary records the limitation.
- No unresolved Phase 1 failure remains. No all-blocking root suite was run during Phase 1; it is a required Phase 2 gate.
