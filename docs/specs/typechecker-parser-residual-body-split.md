# TypeChecker / Parser 残存本体の責務分割

## 2026-12-14 class-body batch status

The approved class-body batch has passed its same-context Phase 2 and Phase 3
review. C15 confirms that declared function bodies and class methods (including
`init`) remain typechecked after unit setup extraction and before main checking.
Focused verification is 118/118 and spec verification is 161/161. The
Active-Red exclusion has been retired; final all-blocking verification without
exclusions passed 3,746/3,746 on dirty HEAD
`7a8a38c5802e7356f85119e3eca194802e3bfef0`. Commit-SHA verification remains
pending. See the [Phase 2/3 Review Summary](../collaboration/reviews/2026-12-14-liss-0596-class-body-phase2-result-review-summary.md).

The 53-body owner-split batch has dirty-tree final-verification evidence in
[`owner-splits final verification`](../collaboration/reviews/2026-12-14-liss-0596-owner-splits-final-verification-summary.md).
The Adjudicator approved Phase 0 design for a subsequent residual class-body
batch. Candidate ownership groups cover Parser and TypeChecker method families
and their large `parse` / `check_unit` coordinators, while preserving facade
identity, instance state and behavior. See
[`class-body Phase 0 design`](../collaboration/reviews/2026-12-14-liss-0596-class-body-split-phase0-design.md).
Phase 0 design was accepted by AI after same-context review; the Adjudicator
approved the exact 16-path production extension. Phase 1 Red was reviewed and
accepted by AI; Phase 2 Green is approved by AI under the task-local grant for
the exact 16 added paths and existing facades. See the
[Phase 1 execution record](../collaboration/reviews/2026-12-14-liss-0596-class-body-phase1-red-execution.md)
and [Phase 1 Review Summary](../collaboration/reviews/2026-12-14-liss-0596-class-body-phase1-red-review-summary.md)
and [Phase 2 implementation decision](../collaboration/reviews/2026-12-14-liss-0596-class-body-phase2-implementation-decision.md).

| Field | Value |
|---|---|
| Status | Operator helper batch verified on working tree |
| Owner | [WP-0176](../work-plans/WP-0176-responsibility-split-batch-program.md) / [LISS-0596](../issues/LISS-0596-typechecker-parser-residual-body-split.md) |
| Operating path | Architecture Path for the combined source and guard boundary; subsequent work uses AT-TDD phases |
| Current execution baseline | `d79fd9cf7eaaf705c5d97d76c2ec1a34657d10d4` (merged PR #629) |
| TypeChecker facade | current dirty worktree `compiler/staqex/typecheck.py`, 298 physical lines |
| Parser facade | current dirty worktree `compiler/staqex/parser.py`, 246 physical lines |
| Implementation permission | Completed class-body paths verified on dirty tree; any new production path requires a human-approved scope amendment. No delivery authority. |

Phase 0 acceptance: Adjudicator replied `続けて` on 2026-12-04 to the unique
request to accept this Phase 0 scope. This records acceptance of the design
scope only; it is not Phase 1 Red execution approval.

Current execution status (2026-12-14): the user approved the exact eight-path
LISS-0596 scope-amendment design by replying `リファクタを続けて` to the
bounded request. The candidate ownership map and compatibility/consumer
invariants are in
[`2026-12-14-liss-0596-owner-splits-phase0-design.md`](../collaboration/reviews/2026-12-14-liss-0596-owner-splits-phase0-design.md).
The AI accepted the design on 2026-12-14 after same-context review. The 54
owner candidates matched accepted AST hashes under CPython 3.12.6; the exact
25-path successor inventory and test/support impacts are recorded in the
[Phase 0 Review Summary](../collaboration/reviews/2026-12-14-liss-0596-owner-splits-phase0-review-summary.md).
Phase 1 Red, including the previous-owner duplicate control, was accepted on
2026-12-14: focused 109 pass/four expected Reds, inherited 807/807 and
adjacent 317/317. See the
[Phase 1 Review Summary](../collaboration/reviews/2026-12-14-liss-0596-owner-splits-phase1-execution-review-summary.md).
The eight-owner add-on still has no implementation edits; Phase 2 review is
the next gate.

### 2026-12-14 scope amendment: additional owner modules

The user approved Phase 0 design for exactly these eight new production paths:

| New path | Responsibility moved from the current owner |
|---|---|
| `compiler/staqex/parsing/dirac.py` | Bra/ket, Dirac operands, inner/outer products and their argument grammar from `parsing/expressions.py` |
| `compiler/staqex/parsing/evolution.py` | Superposition, evolution bodies and Suzuki parsing policy from `parsing/expressions.py` |
| `compiler/staqex/parsing/operator_domains.py` | Static index, binder-domain and set-comprehension grammar from `parsing/operators.py` |
| `compiler/staqex/parsing/scientific_workflow.py` | Workflow field normalization, body collection and scientific graph/collision checks from `parsing/scientific.py` |
| `compiler/staqex/parsing/type_references.py` | Generic bounds, parameters and type references from `parsing/top_level.py` |
| `compiler/staqex/typechecking/array_bindings.py` | Product/array binding, shape and coefficient-index validation from `typechecking/dimensions.py` |
| `compiler/staqex/typechecking/operator_domains.py` | Operator index and domain validation from `typechecking/operators.py` |
| `compiler/staqex/typechecking/units.py` | Unit conversion, mixed-unit checks, result promotion and binary inference from `typechecking/inference.py` |

The detailed method names and the boundary rationale are in the
[`Phase 0 design`](../collaboration/reviews/2026-12-14-liss-0596-owner-splits-phase0-design.md).
The previous 17 production paths plus these eight form an exact 25-path
successor inventory. The 54 moved method AST hashes remain unchanged;
`_payload_for_dim` and `_promote` remain owned by `typechecking/inference.py`.
Phase 0 acceptance, Phase 1 Red, and Phase 2 implementation are separate
delegated decisions. No test or source edit is authorized during this design.

Add these acceptance clauses to the existing C/T/P criteria:

- R01: the 54 methods have exactly one declared new owner, with unchanged
  accepted AST hashes, signatures, decorators and docstrings.
- R02: the eight new paths are exact successor-only paths; the 25-path
  successor is complete and missing, extra or duplicate ownership rejects.
- R03: public facade identity, private aliases, descriptor behavior, callbacks,
  overrides and error timing remain stable.
- R04: real parser/typechecker entrypoints and inherited guard consumers
  preserve behavior and exact predecessor projections.
- R05: all implementation bodies are counted; every file above 300 receives a
  responsibility-based disposition, including the two public facades.
- R06: focused, inherited, adjacent, spec/lifecycle and all-blocking checks
  pass without expanding exclusions; final commit-SHA verification is required.

Current execution status (2026-12-13): Phase 2 passed on dirty worktree HEAD
`7a8a38c5802e7356f85119e3eca194802e3bfef0` in Darwin 27.2.0 arm64 / CPython
3.12.6 / pytest 9.0.3. Focused LISS-0596 passed 109/109; LISS-0584 boundary
6/6; carrier consumer nodes 6/6; inherited LISS-0590–0594 807/807; spec
161/161; and root all-blocking 3,628/3,628. Lifecycle, invisible Unicode,
compileall, and diff checks passed. Same-context review accepted Phase 2 and
authorized Phase 3 disposition review on the exact 17 production paths.
Commit-SHA verification remains necessary after commit. Phase 3 review found
the exact path inventory has no unused destination modules while several
separate responsibilities remain above the size goal. Review details and the
bounded amendment request are in
[`2026-12-13-liss-0596-phase3-disposition-review.md`](../collaboration/reviews/2026-12-13-liss-0596-phase3-disposition-review.md)
and
[`2026-12-13-liss-0596-next-batch-scope-amendment-request.md`](../collaboration/reviews/2026-12-13-liss-0596-next-batch-scope-amendment-request.md).

Historical execution note (2026-12-12): Phase 2 was paused after focused
verification exposed post-shape C08/C09 harness limitations. The proposed
test/support scope amendment is recorded in
[`2026-12-12-liss-0596-post-shape-harness-phase0-amendment.md`](../collaboration/reviews/2026-12-12-liss-0596-post-shape-harness-phase0-amendment.md).
It requests scope acceptance only; test edits and Phase 1 execution remain
unauthorized pending their separate gates.

Accepted inherited-consumer Phase 0 amendment (2026-12-13): the Phase 2
candidate then failed 61 inherited LISS-0590–0593 cases. The Adjudicator
accepted a bounded test/support-only correction. The AI approved Phase 1 Red
execution under the refactor-only grant for the exact paths in the
[execution request](../collaboration/reviews/2026-12-13-liss-0596-inherited-consumer-phase1-execution-request.md).
The correction must keep accepted assertions and snapshots, distinguish full
successor roots from known partial copied roots, preserve package context,
compose the historical reader projections, and keep parser-only dependency
copies shape-correct. Root verification exposed three LISS-0584 structural
projection failures. The in-scope Phase 1 correction was reviewed and
accepted; LISS-0584 6/6, focused 109/109, inherited 807/807, spec, and
lifecycle checks pass. Phase 2 is renewed for the exact 17 production paths;
root all-blocking verification remains pending.

### Internal-boundary discretion (2026-12-13)

The task-local grant delegates internal decomposition choices within the
accepted production inventory. The AI may revise private owner mappings, move
or reorganize responsibilities, and adjust private interfaces without asking
the Adjudicator to approve each move. If that changes structural test oracles,
use a reviewed AI-delegated Phase 0/1 correction and retain behavior,
public-contract, dependency-direction, and consumer coverage. The exact
approved production paths remain a hard boundary; new paths and observable
contract changes require a human scope decision.

On 2026-12-04, the Adjudicator approved a scope amendment after inherited
consumer execution exposed an omitted exact-inventory test, then accepted the
amended Phase 0 carrier inventory. Phase 1 Red was separately authorized and
accepted on 2026-12-04. Phase 2 implementation was authorized, then paused
before source edits when C03's exact AST oracle conflicted with nine required
relative-import depth changes. The Adjudicator selected the normalized-oracle
approach and accepted its Phase 0 amendment on 2026-12-04. The corrected Phase
1 Red was separately authorized, reviewed, and accepted; Phase 2 was then
reapproved. A later Phase 2 verification initially reported that all 195
baseline method AST hashes disagreed with their immutable source snapshots.
Cross-version investigation on 2026-12-11 showed the baseline was generated
under CPython 3.12.6 and matches all 195 hashes under the CI-pinned runtime;
CPython 3.14/3.15 `ast.dump` output differs. The proposed fixture rewrite was
superseded, and accepted baseline bytes remain unchanged. A Phase 2 attempt then exposed that C05 requires
the live facades to remain byte-identical to their pre-split snapshots, making
the accepted tests fail on the legitimate post-split shape. Production edits
were reverted. A bounded Phase 0 amendment now defines the pre/post facade
projection and was accepted on 2026-12-09. Phase 1 Red correction execution
was approved, reviewed, and accepted on 2026-12-10. The accepted tests preserve
the expected single C03 structural Red; evidence and SHA values are recorded in
the [Phase 1 correction review](../collaboration/reviews/2026-12-09-liss-0596-c05-post-split-phase1-request.md).
The Phase 0 Parser constructor-port design was accepted on 2026-12-10 and is
recorded in [ADR 0229](../architecture/adr/0229-parser-nested-constructor-port.md).
It names `register_parser_constructor` and `create_nested_parser`, preserves
the two moved method ASTs, and keeps the public class as the sole constructor
owner. The bounded Phase 1 Red correction is described in
[the constructor-port test request](../collaboration/reviews/2026-12-10-liss-0596-parser-constructor-port-phase1-request.md).
The Phase 1 constructor-port correction has been accepted. The earlier Phase
2 attempt passed focused checks but exposed predecessor-reader conflicts; its
production edits were returned to baseline with the user's approval. The
inherited-reader Phase 0 design was accepted, its Phase 1 carrier extension
was executed/reviewed/accepted, and a renewed Phase 2 packet now includes that
compatibility evidence. Phase 0's `SHARED_SYMBOL_OWNERS` inventory already
assigns shared classes, helpers, and constants to existing context/family
modules. A 2026-12-11 Phase 1 correction is aligning the facade projection and
owner oracle with that accepted design. It preserves facade bindings and class
metadata, validates exact moved ASTs, and retains historical copied-root
projections. The correction was reviewed and accepted, then the renewed Phase 2
decision was reviewed and approved against the corrected artifact hashes. Before
source edits, Phase 2 was paused when same-context review found that the accepted
Phase 1 facade projection rejects ADR 0229's required post-class registration
call. The Adjudicator accepted a bounded Phase 0 amendment on 2026-12-11, and
AI-delegated Phase 1 Red execution was limited to the test and support paths in
the [execution record](../collaboration/reviews/2026-12-11-liss-0596-parser-registration-phase1-execution.md). The correction was accepted after 82 pass / 10 expected Red focused results, inherited/root/spec/lifecycle verification, and a same-context review. The renewed Phase 2 decision was approved against those hashes and the original 17 production paths, then paused before source edits when review found that the accepted shared-symbol AST oracle rejects the relative-import depth increase needed to preserve `_call_op_name`'s resolved target. The Adjudicator accepted a Phase 0 amendment for only this helper; the correction is proceeding under a separate Phase 1 Red execution decision.

The constructor-port Phase 1 correction was approved, reviewed, accepted, and
committed as `88909b2907ba6d4fe9eba3ea44ca88cb26069595` on 2026-12-10. The
accepted test SHA-256 is
`029a0abad58e781262057578d8af15f4956308e7a76ea6ed99cb2a993b3f6037`; support
SHA-256 is
`4839466b06b38371f97ec36e62315794c5b03cef2da806154f8a0fbad97e49cb`. On that
commit, focused LISS-0596 was 55 passed plus the five declared C03/C05 Red
cases; inherited consumers were 457 passed; root blocking was 3,628 passed;
spec verification was 161/161; lifecycle passed. Runs used HEAD
`88909b2907ba6d4fe9eba3ea44ca88cb26069595` with the accepted evidence
fixtures untracked, so they are not clean-tree commit-SHA evidence. Staging the
pinned `source-parser.txt` revealed exactly three trailing-whitespace lines
under generic `git diff --check`; its exact bytes are required by the accepted
source SHA and remain unchanged.
The Adjudicator's 2026-12-11 refactor-autonomy grant delegates in-scope phase
decisions for LISS-0596. Phase 2 still requires the accepted Red correction,
review, and a recorded AI-delegated decision against the exact authorized
paths.

Latest phase update: the user accepted the inherited-reader Phase 1 Red
extension on 2026-12-10 after reviewing the same-context packet. The acceptance
includes the disclosed limitation that the pre-existing dirty carrier test
file could not be reconstructed byte-for-byte from its recorded starting SHA.
Focused Red, inherited consumers, root blocking, spec verification, lifecycle,
and `git diff --check` evidence is recorded in
[`2026-12-10-liss-0596-phase1-carrier-test-review-summary.md`](../collaboration/reviews/2026-12-10-liss-0596-phase1-carrier-test-review-summary.md).
This latest decision supersedes earlier Phase 0-only status text above. The
C05/C10 alias-oracle and inherited-reader Phase 1 corrections are accepted.
The shared-symbol ownership Phase 1 correction has been reviewed and accepted;
see its [Review Summary](../collaboration/reviews/2026-12-11-liss-0596-shared-symbol-phase1-correction-review-summary.md).
It aligns the facade projection with the accepted `SHARED_SYMBOL_OWNERS` map
and preserves behavior metadata. The current phase is review of a renewed
Phase 2 decision against those corrected artifact hashes. The grant preserves
the exact 17 mutable production paths.

## Goal

Move residual type-checking and parsing implementation bodies from their public
facades into the existing responsibility packages, so a reader can locate a
family's implementation without reading the complete `typecheck.py` or
`parser.py`. Preserve all current Staqex behavior and compatibility contracts.
The public facades may retain public symbols, the single state owner, short
orchestration, and explicit compatibility hooks. Aim for about 300 physical
lines per source file as a cognitive-load review target; total project line
count need not decrease. Split smaller files when distinct responsibilities
can be separated without needless indirection, and record cohesive exceptions.

This is one coordinated work unit under one local Issue, with separate
TypeChecker, Parser, and inherited-guard clauses. It is not two unrelated
features. If Phase 1 establishes that their assertions or dependencies cannot
be reviewed together, stop and request a scope amendment before Phase 2.

## Evidence baseline

The current execution branch is based on merged main `d79fd9cf7eaaf705c5d97d76c2ec1a34657d10d4`.
The accepted source and guard snapshots below are pinned to that SHA. All
current line counts are planning evidence; Phase 1 does not modify production
source.

| Measure | TypeChecker | Parser |
|---|---:|---:|
| Facade physical lines | 4,416 | 3,584 |
| Direct methods on main class | 86 | 125 |
| AST inclusive spans of residual private method definitions | 3,433 | 2,932 |
| Methods spanning at least 50 lines | 20 | 17 |
| Existing internal package physical lines | 452 | 301 |
| Existing package body concentration | `typechecking/operators.py` has the accepted 310-line operator body; declaration/dimension/inference/evolution entrypoints are mostly 12–14-line delegators | `parsing/operators.py` has the accepted 143-line operator-primary body; expression, statement, top-level, scientific, and recovery entrypoints are mostly 12–14-line delegators |

The 8,000 facade lines therefore overstate new movement work: the 6,365 AST
span total already excludes the operator algorithm moved under LISS-0590/0591,
and some family methods are short compatibility bridges. The principal
remaining bodies still reside in their facades. Phase 0 acceptance authorizes
no implementation and does not decide the eventual line counts or number of
successor files.

### Residual TypeChecker concentrations

| Family | Current body anchors | Current largest spans |
|---|---|---:|
| Orchestration and unit dispatch | `check_unit` | 582 lines; retain only dispatch/state coordination unless Red-reviewed evidence says otherwise |
| Expression and call inference | `_legacy_infer_expression`, `_legacy_infer_call`, `_infer_binop`, `_infer_pipe`, `_infer_attr`, `_infer_unit_convert` | 436, 305, 217, 107, 49, 101 lines |
| Declaration and function checking | `_legacy_check_declaration`, `_check_duplicate_declarations`, `_check_impl_contract`, access/visibility helpers | 170 lines largest listed body |
| Evolution and effect validation | `_legacy_check_evolution`, `_check_suzuki_policy`, `_check_evolve_until_contract`, `_check_call_effects` | 118, 71, 21, 16 lines |
| Dimensions, array/bind and shape | local-dimension helpers, array bind checks, partial binds, rank checks, assign checks | 103 lines largest listed adjacent body; exact membership requires Phase 0 call-edge review |

The operator body already owned by `typechecking/operators.py` is excluded from
repeat extraction. The known missing `_legacy_check_dimensions` callback
recorded under WP-0175 is an independent defect and must not be silently
repaired or used to justify weakening any existing assertion in this work.

### Residual Parser concentrations

| Family | Current body anchors | Current largest spans |
|---|---|---:|
| Parse orchestration | `parse`, top-level recovery | 246, 25 lines; retain orchestration and one token cursor owner |
| Expressions and calls | `_legacy_parse_expression`, `_call`, `_when_expr`, `_superpose_expr`, evolution expression helpers | 212, 116, 57, 49, 60 lines |
| Statements and binds | `_legacy_parse_statement`, `_type_first_bind`, `_second_quantized_rhs_is_op_dsl`, block/measure/snapshot | 79 lines largest listed body |
| Scientific declarations | `_legacy_parse_scientific_scope`, H1 theory/experiment body, `_scientific_scope_decl`, workflow fields | 119 lines largest listed body |
| Top-level declarations and types | imports, namespace, functions, class/interface/impl, type references | 75 lines largest listed body |
| Operator remainder and recovery | binder/index/set helpers plus top-level resynchronization | 60 lines largest listed body; already-moved operator-primary body remains excluded |

Exact member ownership is determined by the accepted Phase 0 method-to-owner
inventory, not by these indicative name groupings.

### Accepted relative-import comparison amendment

For the nine methods enumerated in
[`LISS-0596 relative-import Phase 0 amendment`](../collaboration/reviews/2026-12-04-liss-0596-relative-import-phase0-amendment.md),
the baseline records each original relative import's level, module, imported
names, aliases, and source order. A moved owner may increase only the pinned
import level by one. The source package resolution must remain identical,
proven with `importlib.util.resolve_name`; module, names, aliases, and order
remain exact. C03 normalizes only those nine pinned levels before comparing
with the immutable original method AST. All other method nodes and imports
remain exact. Test-oracle correction execution requires separate approval.

### Proposed family destination map

| Owner | Destination | Responsibility |
|---|---|---|
| TypeChecker | `typechecking/declarations.py` | declaration/function/interface contracts and access validation |
| TypeChecker | `typechecking/dimensions.py` | local dimensions, assignments, arrays/tensors and rank checks |
| TypeChecker | `typechecking/evolution.py` | evolution/effect/Suzuki checks |
| TypeChecker | `typechecking/inference.py` | expression, pipe, attribute, unit conversion and binary inference |
| TypeChecker | `typechecking/calls.py` (new) | call inference and call-effect checking |
| TypeChecker | `typechecking/operators.py` | accepted operator walk plus remaining operator/QFT/index helper bodies |
| TypeChecker | `typechecking/statements.py` (new) | foreach and statement/bind-specific checking that does not belong to dimensions |
| Parser | `parsing/top_level.py` | package/import/declaration dispatch and module metadata |
| Parser | `parsing/scientific.py` | scientific/H1 scope and workflow grammar |
| Parser | `parsing/statements.py` | block, statement, bind, measure and snapshot grammar |
| Parser | `parsing/expressions.py` | value expression, call, pipe, when, superpose and evolve grammar |
| Parser | `parsing/operators.py` | accepted operator-primary body plus residual binder/index/set parsing |
| Parser | `parsing/recovery.py` | top-level recovery policy |
| Parser | `parsing/cursor.py` | cursor primitives, retaining one Parser-owned cursor state |

This is the proposed architecture boundary for Phase 0 acceptance. Before Red,
the test-only method-to-owner manifest must list each moved method and any
compatibility alias. A method whose semantics cross two families stays with
the existing coordinator or returns for a documented scope decision; do not
force it into the table by name alone.

## Dependency and consumer inventory

Static AST and source searches found these production entrypoints:

| Owner | Production consumers / boundary | Known direct imports or calls |
|---|---|---|
| `TypeChecker` | `compiler/staqex/pipeline_legacy.py`, `compiler/staqex/hir_legacy.py` | `pipeline_legacy` constructs the checker for compile flow; HIR reads checker/type state |
| `Parser` | `compiler/staqex/access.py`, `compiler/staqex/modules.py`, `compiler/staqex/pipeline_legacy.py` | access inspection, module loading, and compile flow construct/use the parser |

Static repository scans also found 11 files referring to/importing the public
`TypeChecker` class and 13 referring to/importing `Parser`, including:

- TypeChecker consumers/tests: `tests/test_liss_0546_typechecker_families_red.py`,
  `tests/test_liss_0584_opaque_wire_arithmetic_red.py`,
  `tests/test_liss_0590_operator_behavior_red.py`,
  `tests/test_liss_0590_operator_consumers_red.py`,
  `tests/test_liss_0590_operator_ownership_red.py`,
  `tests/test_liss_0591_consumers_red.py`,
  `tests/test_encapsulation_and_module_info.py`,
  `tests/spec_verification/suites/sv22_typed_product.py`.
- Parser consumers/tests: `tests/test_liss_0477_ast_dto_authority_retirement_red.py`,
  `tests/test_liss_0547_parser_families_red.py`,
  `tests/test_liss_0590_operator_behavior_red.py`,
  `tests/test_liss_0591_behavior_red.py`,
  `tests/test_liss_0591_consumers_red.py`,
  `tests/test_liss_0591_ownership_red.py`,
  `tests/liss_0591_behavior_support.py`,
  `tests/test_liss_0592_serialization_red.py`,
  `tests/spec_verification/suites/sv31_module_linker.py`.
- Accepted lower-level contracts include direct calls to private hooks,
  bound/unbound invocation, subclass and instance overrides, error timing,
  cold import order, object identity and parse/check flows. Preserve these
  observed contracts; static reference absence is not proof of non-use.

The static scan does not prove complete dynamic reachability. Phase 1 must
exercise current consumer entrypoints and guard-created roots, and must retain
an explicit residual-risk statement for reflective access not discoverable in
the source.

## Historical guard and copied-root boundary

Changing either facade invalidates existing source projections unless the
accepted readers are taught to validate the full successor shape and project
the exact predecessor evidence. Known guard-owner modules are:

- `tests/liss_0590_guard_support.py` — TypeChecker operator inverse and
  predecessor consumers.
- `tests/liss_0591_guard_support.py` — Parser operator-primary inverse and
  copied-root consumers.
- `tests/liss_0592_guard_support.py` — ParseError repair composed through the
  LISS-0591 parser inverse.
- `tests/liss_0593_guard_support.py` — predecessor carrier composition for
  semantic source splits.

The current static consumer search finds dependent tests in
`tests/test_liss_0584_repair_boundary_red.py`,
`tests/test_liss_0585_tensor_guard_migration_red.py`,
`tests/test_liss_0587_partial_ownership_red.py`,
`tests/test_liss_0588_closed_ownership_red.py`,
`tests/test_liss_0589_capture_ownership_red.py`,
`tests/test_liss_0590_operator_consumers_red.py`,
`tests/test_liss_0590_operator_guard_migration_red.py`,
`tests/test_liss_0590_operator_ownership_red.py`,
`tests/test_liss_0591_behavior_red.py`,
`tests/test_liss_0591_consumers_red.py`,
`tests/test_liss_0591_guard_migration_red.py`,
`tests/test_liss_0591_ownership_red.py`,
`tests/test_liss_0592_boundary_red.py`,
`tests/test_liss_0592_consumers_red.py`,
`tests/test_liss_0592_guard_migration_red.py`,
`tests/test_liss_0593_guard_composition_red.py`,
`tests/test_liss_0593_pure_families_red.py`, and
`tests/test_liss_0594_unitarity_family_red.py`.

Fixtures under `tests/fixtures/liss_0590/` through `liss_0593/` contain
immutable predecessor evidence. Phase 0 must map each reader, copied root,
carrier and fixture to an explicit exact pre/post shape. Phase 1 may update
only the resulting accepted test/helper path set. Preserve historical fixture
bytes and assertions. No broad source-path allowance, regenerated baseline,
or unreviewed hash refresh is permitted.

The list above is a read-only static discovery result, not an approved
Phase 1 allowlist. Phase 0 acceptance must include the final closed path list
after direct import, private name, test lifecycle, copy helper, and raw evidence
consumer searches are reconciled.

### Proposed closed Phase 1 path set

New test-only paths:

- `tests/test_liss_0596_residual_body_split_red.py`
- `tests/liss_0596_guard_support.py`
- `tests/fixtures/liss_0596/baseline.json`
- `tests/fixtures/liss_0596/source-typecheck.txt`
- `tests/fixtures/liss_0596/source-parser.txt`
- `tests/fixtures/liss_0596/carrier-00.txt` through
  `tests/fixtures/liss_0596/carrier-15.txt` (one exact original for each
  accepted existing carrier below)
- `docs/testing/active-red-tests.toml`

Existing carriers that may receive only the reviewed projection plumbing:

1. `tests/liss_0590_guard_support.py`
2. `tests/liss_0591_guard_support.py`
3. `tests/liss_0592_guard_support.py`
4. `tests/test_liss_0584_repair_boundary_red.py`
5. `tests/test_liss_0585_tensor_guard_migration_red.py`
6. `tests/test_liss_0587_partial_ownership_red.py`
7. `tests/test_liss_0588_closed_ownership_red.py`
8. `tests/test_liss_0589_capture_ownership_red.py`
9. `tests/test_liss_0590_operator_ownership_red.py`
10. `tests/test_liss_0591_ownership_red.py`
11. `tests/test_liss_0592_boundary_red.py`
12. `tests/test_liss_0592_guard_migration_red.py`
13. `tests/liss_0593_guard_support.py`
14. `tests/test_liss_0593_guard_composition_red.py`
15. `tests/test_liss_0594_unitarity_family_red.py`
16. `tests/test_liss_0591_guard_migration_red.py`

The exact union of the four predecessor baseline `carriers` maps is paths
1–12. Paths 13–16 carry exact follow-on inventory and copied-root consumer
contracts; they must be reviewed as a unit for the LISS-0596 successor. Carrier
16's only permitted change is to compose the exact LISS-0596 path set into
`test_b08_closed_new_test_inventory_rejects_extra_or_missing_paths`; its
historical baseline, return-value assertion, and extra/missing negative
controls remain unchanged. No other existing test,
support, fixture, manifest or source path may change under Phase 1 without a
new scope/Phase 0 acceptance. All existing evidence files under
`tests/fixtures/liss_0590/` through `liss_0593/` remain immutable.

### Proposed closed Phase 2 production path set

- Facades: `compiler/staqex/typecheck.py`, `compiler/staqex/parser.py`.
- TypeChecker package: `compiler/staqex/typechecking/__init__.py`,
  `context.py`, `declarations.py`, `dimensions.py`, `evolution.py`,
  `inference.py`, `operator_context.py`, `operators.py`, and the two named new
  modules `calls.py` and `statements.py`.
- Parser package: `compiler/staqex/parsing/__init__.py`, `context.py`,
  `cursor.py`, `expressions.py`, `operator_context.py`, `operators.py`,
  `recovery.py`, `scientific.py`, `statements.py`, and `top_level.py`.
- Any production/test path outside these sets requires an explicit scope
  amendment. Existing successor files can be changed only where the accepted
  method-to-owner manifest names the behavior being moved.

## Proposed ownership and dependency constraints

- Keep public symbols and identity stable: `typecheck.TypeChecker`,
  `typecheck.Ty`, `typecheck.TypedExpr`, `parser.Parser`, and `parser.ParseError`.
- Each facade remains the sole live mutable state owner for its compilation
  phase. Extracted family modules do not clone environment/diagnostic maps or
  token cursor/index/previous-token state.
- Family implementations depend inward on narrow structural context
  interfaces; they must not import a facade that imports the family back.
- Keep dispatch/orchestration in the facade only where it coordinates families
  or owns the single mutable state. Do not leave full family bodies behind
  facades and call them from nominal successor wrappers.
- Existing `typechecking/` and `parsing/` family module names are the preferred
  homes. New sibling files require a named responsibility and consumer reason;
  no generic `utils.py`, `common.py`, or speculative future-provider layer.
- The accepted core decomposition guardrail applies: new implementation
  modules should normally remain below 1,200 physical lines; any method above
  150 lines requires a documented cohesion reason. The current runtime-routing
  file has no `[source_structure]` thresholds, so do not claim a configured
  numeric target beyond this accepted architecture guidance.
- Preserve all dynamically observed private callback behavior when the
  accepted tests show consumers rely on it. A private name's spelling alone
  does not require preserving its algorithm as a facade-owned body.

## Acceptance criteria for a future Phase 1 cohort

### Shared (C)

- C01 — Before/after public import and identity manifests match for all listed
  public symbols and actual consumers.
- C02 — Each facade has one explicit state owner; extracted units receive
  shared state without duplicate mutable copies or import cycles.
- C03 — A reviewed method-to-owner manifest proves each moved implementation
  has exactly one owner, including nested definitions and bound hooks. ASTs
  remain exact except for the nine manifest-pinned relative-import levels in
  the accepted amendment; their resolved absolute modules, imported names,
  aliases, and order are asserted exactly.
- C04 — Actual pipeline, HIR, access, module, cold-import, and copied-root
  consumers run through their entrypoints, not only direct new-module calls.
- C05 — All affected predecessor guard consumers validate the exact original
  and exact accepted successor shapes. Changed/missing/unexpected modules,
  carrier edits, comments/newlines, and incomplete copied roots reject.
- C06 — Focused, inherited consumer, adjacent, spec and all-blocking results
  are reported separately with actual tested SHA/environment and no exclusions.
- C07 — Successor module sizes and methods above the architecture guardrails
  have explicit responsibility dispositions; line counts alone do not decide
  boundaries.

### TypeChecker (T)

- T01 — Diagnostic code/message/span/order, inferred type/unit/effect, AST
  annotations and successful/error state effects are equivalent for the
  accepted characterization corpus.
- T02 — Ordered recursive inference/declaration/operator/evolution calls
  preserve live overrides, callback failure propagation and compatibility
  aliases demonstrated by existing LISS-0546/0590 consumers.
- T03 — The accepted residual families are owned by their declared
  `typechecking` modules; the facade contains no duplicate full bodies for
  those families.
- T04 — `check_unit` remains a transparent coordinator and preserves
  phase-level diagnostic and AST mutation order.
- T05 — Existing accepted operator body and its exact successor contract remain
  unchanged unless the new Phase 0 inventory explicitly identifies an
  unavoidable compatibility integration and Phase 1 accepts it.
- T06 — WP-0175 BUG-WP-0175-001 callback repair and unrelated behavior changes
  stay out of scope; discovered blocked cases are reported without waiver.
- T07 — Declared function bodies with return types and class method bodies
  with return types or `init` are checked after declaration/impl setup and
  before main-body checking; diagnostics and state effects remain equivalent.

### Parser (P)

- P01 — `Parser`, `ParseError`, and public import identity remain stable.
- P02 — The accepted residual grammar methods have exactly one declared
  implementation owner in their family module; the facade retains only
  orchestration, live cursor/state ownership and compatibility forwarding.
- P03 — Accepted/rejected source, AST class/fields, source spans, token
  consumption/remainder, ordered diagnostics, error recovery and exceptions
  match the characterization corpus exactly.
- P04 — Recursive grammar callbacks and private live overrides preserve
  invocation identity, cursor mutations and exception timing demonstrated by
  existing LISS-0547/0591 consumers.
- P05 — Existing operator-primary body and ParseError serialization contract
  remain unchanged unless explicitly included in the accepted Phase 0 method
  inventory; no LISS-0592 repair regression is permitted.
- P06 — WP-0175 BUG-WP-0175-002 callback repair and unrelated grammar changes
  stay out of scope; discovered blocked cases are reported without waiver.

## In and out of scope

**In:** Phase 0 completion; one consolidated local Issue/spec; body movement
from the two facades to existing/new named family modules; exact historical
guard adaptation approved in Phase 1; existing public/private compatibility
and consumer regression tests.

**Out:** correcting BUG-WP-0175-001/002, language/diagnostic behavior changes,
public API removals, `Ty` or AST redesign, legacy-file deletion, runtime or
QASM extraction, Rust migration, provider work, broad test cleanup, commit,
push, PR, CI dispatch, and merge.

## Verification plan

Phase 1 acceptance-test execution and review must declare focused TypeChecker
and Parser cohorts, exact guard-copy consumers, adjacent regressions, language
spec verification, lifecycle/sanity checks, and the complete blocking test
suite. Current recorded post-commit baseline for the starting commit is
`python3.12 -m pytest tests/ -q --cache-clear` with 3,628 passing tests; the
next implementation base must rerun and refresh the baseline rather than
assuming this count remains current. Final commit requires all blockers rerun
against the exact final SHA.

No test, source, fixture, guard, or manifest edits are authorized by this
proposal. Separate Phase 1 Red execution approval and corrected-test review/
acceptance are required before implementation approval.

## LISS-0596 history repair — accepted 2026-12-17

At f3cf2832 R06 and pre/post F09 and G07 apply an already committed change
twice (3746 pass, 5 fail). Read the behavior test from the SHA-pinned
LISS-0591 manifest base and validate its SHA-256 before substitutions.
Reject missing or modified history. Preserve exact changes and retained-test
fingerprint. Keep historical and live R06 carrier digests distinct. Only
tests/test_liss_0592_boundary_red.py (82 lines), liss_0593_guard_support.py
(314), test_liss_0593_guard_composition_red.py and
test_liss_0596_residual_body_split_red.py (1264) under tests are in scope.
The inherited test modules stay intact to preserve their identities.
Check direct and staged callers, negative controls, full tests, spec and lifecycle.
