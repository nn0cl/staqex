# LISS-0596 additional owner modules — Phase 0 design

## Design intake

[DESIGN CHECK]
- Scope and expected behavior: Move 54 already-accepted private method bodies
  (about 1,103 AST lines) from seven existing owner modules into eight named
  sibling modules, preserving runtime behavior, diagnostics, order, public API,
  and private facade hooks. This continues the existing LISS-0596 batch.
- Specifications and files inspected: LISS-0596 spec/Issue/WP, the 2026-12-13
  scope-amendment request and Phase 3 disposition review, the accepted Phase 2
  Review Summary, source files, accepted `baseline.json`, test/support readers,
  historical guard composition, `project-conventions.md`, runtime routing,
  verification policy, implementation readiness, and process lessons.
- Component boundaries, ports/adapters, and VO/DTO candidates: internal Python
  parser grammar owners and TypeChecker rule owners; no new port, VO/DTO,
  runtime dependency, or external boundary.
- Applicable constraints: QPEx repository only. Preserve exact method ASTs
  under CI-pinned CPython 3.12.6. Keep `Parser` and `TypeChecker` identities,
  state ownership, private facade bindings, all accepted consumer behavior,
  and dependency direction. No feature removal or test weakening.
- Decisions, assumptions, and unresolved ambiguities: the user's 2026-12-14
  instruction to continue is recorded as acceptance of the requested eight
  exact production paths. Each proposed owner may be narrowed if source review
  shows it is incohesive. The 1,007/1,132-line facades and cohesive residual
  owners above 300 lines require explicit disposition; 300 is a target, not a
  mechanical split command. No ninth path is authorized by this amendment.
- Included and omitted AI context: included LISS-0590–0594 actual consumers,
  accepted predecessor fixtures and guard projection layers. Omitted unrelated
  dirty worktree changes, WP-0175 defects, upstream template, behavior/spec
  changes, delivery, and all source/test edits in Phase 0.
- Task routing (model/assistant/tool): host agent, same-context review; AST,
  path, import and line measurements use deterministic repository tools.
- Input/output evidence contract: each owner decision maps to the exact
  source methods, AST hash inventory, consumers and guard clauses below.
- Verification plan: Phase 0 checks the design/path inventory, AST owner
  membership, consumer/guard coverage and document lifecycle. Do not execute
  tests in this design phase. Phase 1 Red will verify the structural oracle;
  Phase 2 and final all-blocking verification remain later gates.

## Scope amendment and current phase

- Human grant: LISS-0596 behavior-preserving responsibility split on
  `codex/liss-0596-residual-bodies`; delegated phase decisions remain bounded
  by the issue and its path inventory.
- Scope amendment: the user's 2026-12-14 “continue refactoring” response to
  the exact eight-path amendment request is treated as approval to design and
  add those paths to the LISS-0596 inventory. It does not approve source/test
  edits by itself; those proceed only through the delegated Phase 1 and Phase 2
  decisions after design review.
- Production inventory: previous 17 paths plus the eight exact new paths below
  (25 successor production paths total). No wildcard or unlisted path.
- Phase: Phase 0 design. Implementation permission: no in this phase.
- Current tested baseline: dirty worktree on HEAD
  `7a8a38c5802e7356f85119e3eca194802e3bfef0`; the previous Phase 2 result is
  provisional until final commit-SHA verification.

## Owner decisions

All listed methods already have entries in the accepted
`tests/fixtures/liss_0596/baseline.json` method/AST inventory. Phase 1 changes
only their expected owner paths; it must not regenerate their AST hashes.
The two existing methods with accepted relative-import normalization remain
checked by their exact resolved-target manifest. Moving within the same
`parsing` or `typechecking` package adds no new relative-import exception.

| New exact owner path | Methods moved from the accepted owner | Body lines | Rationale |
|---|---|---:|---|
| `compiler/staqex/parsing/dirac.py` | `_ket_or_outer`, `_bra_or_inner`, `_take_ket_lit`, `_is_paper_var_label`, `_dirac_operand`, `_inner_call`, `_algebra_call`, `_comma_expr_items`, `_comma_op_expr_items` from `parsing/expressions.py` | 81 | Bra/ket, Dirac labels, inner/outer products and their argument grammar form one syntax family. |
| `compiler/staqex/parsing/evolution.py` | `_superpose_expr`, `_evolve_expr`, `_evolve_explicit_block`, `_evolve_bounded_body`, `_evolve_hamiltonian_block`, `_render_seeds_hint`, `_suzuki_policy`, `_evolve_body` from `parsing/expressions.py` | 195 | Evolution/superposition bodies and Suzuki policy parse one related grammar. |
| `compiler/staqex/parsing/operator_domains.py` | `_static_index_endpoint`, `_static_index_sum`, `_static_index_primary`, `_binder_domain`, `_set_power_domain`, `_set_comprehension`, `_op_binder` from `parsing/operators.py` | 123 | Operator index and binder-domain grammar is independent of the precedence/guard parser. |
| `compiler/staqex/parsing/scientific_workflow.py` | `_parse_workflow_fields`, `_parse_scientific_body_declarations`, `_check_scientific_scope_graph`, `_register_scientific_state_names`, `_check_scientific_bind_collisions`, `_normalize_contract_value` from `parsing/scientific.py` | 130 | Workflow-field normalization, body collection, graph checks and collision registration form a bounded validation pass. H1 grammar stays in `scientific.py`. |
| `compiler/staqex/parsing/type_references.py` | `_generic_bounds`, `_param`, `_type_ref` from `parsing/top_level.py` | 67 | Type expressions and parameter bounds are a reusable type-reference grammar within top-level declarations. |
| `compiler/staqex/typechecking/array_bindings.py` | `_bind_product_components`, `_try_desugar_omitted_bind`, `_commit_omitted_bind`, `_fill_bind_ty`, `_check_float_array_bind`, `_check_bool_array_bind`, `_check_float_partial_bind`, `_validate_float_tensor_literal`, `_peel_indexed`, `_require_full_rank_coeff` from `typechecking/dimensions.py` | 223 | Shape validation and array binding are one assignment-time validation responsibility. `_validate_local_dimension_surface` remains with the cohesive dimension rules to avoid coupling the new owner back to its importing facade. |
| `compiler/staqex/typechecking/operator_domains.py` | `_operator_index_type`, `_valid_index_domain`, `_valid_basis_domain`, `_check_index_endpoint_expr`, `_check_index_domain_expr`, `_operator_domain`, `_operator_domain_payload` from `typechecking/operators.py` | 100 | Operator index/domain validation is distinct from operator expression rule evaluation. |
| `compiler/staqex/typechecking/units.py` | `_infer_unit_convert`, `_check_mixed_units`, `_promoted_result_unit`, `_infer_binop` from `typechecking/inference.py` | 184 | Unit conversion and binary-result dimensional compatibility form a single inference sub-responsibility. Keep shared `_payload_for_dim` and `_promote` in `inference.py` to preserve the accepted shared-symbol owner contract. |

The body-line total is a measurement of the current function spans, not a
prediction of final file size. Phase 3 must measure physical lines including
imports/docstrings and record exceptions. Expected residuals before edits are
approximately: `expressions.py` 430, `operators.py` 276, `scientific.py` 359,
`top_level.py` 352, `dimensions.py` 318, `typechecking/operators.py` 516, and
`inference.py` 330 lines, plus unchanged public facades `parser.py` 1,007 and
`typecheck.py` 1,132. The latter facade sizes need a compatibility/cohesion
disposition; this Phase 0 does not authorize new paths to split their class
surface further.

## Compatibility invariants

1. Preserve all 195 accepted method AST hashes and all current exact method
   signatures, decorators, docstrings, descriptor behavior and relative import
   targets. Apply the existing normalized AST comparison only to its two
   already pinned methods. The 54 moved methods have exactly one definition in
   their declared owner and remain callable through their existing facade
   binding.
2. `Parser`, `ParseError`, `TypeChecker`, `Ty`, public exports, facade module
   identities and singleton mutable state retain their established contracts.
   Private methods used by production, tests, callbacks or aliases stay
   reachable from the facade with the same binding semantics.
3. Parser cursor/token consumption, nested Parser construction, parse/error
   timing, diagnostics, source spans and AST construction order remain stable.
4. Type inference/assignment must preserve inferred `Ty`, dimensions, diagnostics
   and their order, environment/array state changes, callback override behavior
   and exception propagation.
5. No owner module imports a facade that imports it. New imports follow the
   existing package direction and create no cycles.
6. Immutable predecessor source snapshots, baseline hashes and historical
   carrier bytes stay unchanged. The successor inventory recognizes exactly
   the 25 declared production paths. Existing copied-root readers project
   original predecessor bytes and reject missing, extra, duplicate or mutated
   successor methods/modules.

## Consumer and guard inventory

- Production facade consumers already inventoried in the canonical spec:
  `pipeline_legacy.py`, `hir_legacy.py`, `access.py`, and `modules.py`.
- Public/private static consumers: existing LISS-0546/0547/0590/0591/0592
  characterization and behavior suites; preserve bound/unbound calls,
  subclass/instance override, direct private-hook, error-trace and cold-import
  cases.
- Historical guard stack: `tests/liss_0590_guard_support.py` through
  `tests/liss_0593_guard_support.py`, plus actual LISS-0584/0585/0587/0588/0589
  and LISS-0590–0594 tests. Preserve their composition order and immutable
  fixtures. New LISS-0596 successor modules are omitted when constructing a
  historical root; they are present only in the validated 25-path successor.
- Active structural oracle: `tests/test_liss_0596_residual_body_split_red.py`,
  `tests/liss_0596_guard_support.py`, and `tests/fixtures/liss_0596/baseline.json`.
  Phase 1 must update the owner map/path inventory and repeatable successor
  builder for the exact 8 additions; old source snapshots and their hash table
  remain byte-exact.
- Dynamic reachability is not fully provable from static search. Phase 1/2
  retains actual entrypoint, private callback, copied-root and cold-import
  coverage; residual reflective access risk remains explicit.

## Phase 1 plan and acceptance additions

Phase 1 is a test/support-only correction after this design is accepted. It
will update exact ownership for the 54 methods; assert unchanged method AST
hashes and signatures; require the eight new files and reject missing/extra
owners; update `successor_production_paths` from 17 to exactly 25; update the
synthetic successor builder to remove all eight on predecessor construction
and synthesize them from immutable method snapshots; preserve alias and
historical root controls. It must not modify the 195 AST hash values, frozen
source/carrier fixtures, behavior assertions, or blocking exclusions.

Existing shared acceptance clauses C01–C07, TypeChecker T01–T06 and Parser
P01–P10 remain. Add:

- R01: each of the 54 methods has one exact new owner; its AST hash and
  signature/decorator/docstring remain equal to the accepted source.
- R02: each new module exists in a validated successor and none exists in the
  reconstructed predecessor; no path outside the exact 25-path inventory is
  admitted.
- R03: public facade identity and all existing private alias/descriptor,
  callback, override and error-timing contracts remain unchanged.
- R04: actual parser/typechecker entrypoints and inherited guard consumers
  preserve behavior and exact historical projections.
- R05: line counts include implementation owners, private helpers and facade
  bodies; each >300 file receives a responsibility-based disposition.
- R06: focused, inherited, adjacent, spec/lifecycle and all-blocking checks
  pass; exclusions do not expand; final commit-SHA verification is required.

Declared verification for the later implementation/review: focused LISS-0596;
actual Parser/TypeChecker consumer smoke; inherited LISS-0590–0594 plus adjacent
LISS-0584/0585/0587/0588/0589; spec verification; Active-Red/document lifecycle;
syntax/import/cycle and source-size review; CI-equivalent root command with
manifest-derived exclusions, with focused exclusions separately covered. The
previous root result was 3,628 passed and is a provisional dirty-tree baseline,
not proof for this follow-on.

## Process lessons applied

- `status-drift`: synchronize Issue/spec/WP/Active-Red current phase in the same
  change; retain chronological history.
- `internal-refactor-boundary-vs-architecture-gate`: the user-approved path
  extension covers internal ownership choices; do not ask again per method.
- `ast-dump-hash-is-interpreter-versioned`: verify the unchanged 195 hashes
  under pinned CPython 3.12.6; do not regenerate snapshots.
- `shared-global-ownership-needs-structural-oracle`: keep `_payload_for_dim` and
  `_promote` at their accepted inference owner; assert each moved method and
  facade alias exactly once.
- `successor-reader-fallback-must-fail-closed` and
  `phase1-carrier-generator-is-a-real-consumer`: validate full successors,
  preserve known partial historical roots, and update every copied-root stage
  with exact paths and negative controls.
- `phase-approval-path-overlaps-dirty-carriers`: before Phase 1, record exact
  pre-edit hashes for every overlapping dirty test/support path and preserve
  unrelated user bytes.

## Phase 0 verification status

- Path inventory arithmetic: 17 accepted production paths + 8 exact new paths
  = 25 declared successor paths.
- Owner membership: all 54 names and current AST hash entries are present in
  the accepted baseline; no method body hash regeneration is needed. Existing
  accepted relative-import normalizations are honored only for their exact
  manifest entries and absolute targets.
- Test execution: not run (design phase; no source or test edits).
- Lifecycle/spec/diff checks: run after review-record synchronization.
- Current review route: `same_context`, weaker than separate-context; required
  review summary will state this limitation.
- Next delegated phase after same-context design review: Phase 0 acceptance,
  then Phase 1 Red execution. Phase 2 implementation remains prohibited until
  Phase 1 review and acceptance.
