# WP-0176: 責務分割の大規模バッチ計画

| Field | Value |
|---|---|
| Status | LISS-0596 Phase 1 Red constructor-port correction accepted; Phase 2 implementation approval pending |
| Phase | Phase 2 Green approval pending |
| Initial / current size | XL / XL |
| Related | WP-0175; [LISS-0596](../issues/LISS-0596-typechecker-parser-residual-body-split.md); execution base `d79fd9cf7eaaf705c5d97d76c2ec1a34657d10d4` |
| Scope approval | User authorized a consolidated parent plan and batch proposal on 2026-12-04; Phase 0 accepted 2026-12-04 |
| Implementation allowed | No; Phase 1 correction is accepted, but renewed Phase 2 approval remains |
| Branch | `codex/liss-0596-residual-bodies` from merged main `d79fd9cf7eaaf705c5d97d76c2ec1a34657d10d4` |

## Goal

Reduce the cognitive load of maintaining large Python source files by moving
existing responsibilities behind clear module boundaries while preserving
behavior, imports, diagnostics, ordering, and compatibility. Physical line
count reduction is not the success criterion; the main source bodies should be
readable by responsibility without opening a multi-thousand-line file.

Use one parent plan to coordinate large responsibility batches. Do not create a
separate LISS for each moved file or helper. A batch may cover multiple source
files and tests when they form one responsibility boundary. Keep Phase 0,
Phase 1 Red, test review/acceptance, Phase 2 implementation, Phase 3 review, and
final verification as distinct approval gates.

## Current source-size baseline

Measured from the current checkout on 2026-12-04 by physical Python lines under
`compiler/staqex/`: 228 files, 52,848 lines. These are baseline measurements,
not mandatory deletion or reduction targets.

| Candidate | Current file | Lines | Disposition |
|---|---|---:|---|
| A | `compiler/staqex/typecheck.py` | 4,416 | First responsibility batch; inventory already-moved TypeChecker families before selecting residual bodies |
| B | `compiler/staqex/parser.py` | 3,584 | Second responsibility batch; inventory grammar, cursor, recovery, profile and existing successor boundaries |
| C | `compiler/staqex/scientific_semantic/legacy.py` | 1,720 | Candidate only after consumer and compatibility evidence |
| C | `compiler/staqex/backend/qasm/lowering/legacy.py` | 1,520 | Candidate only after consumer and compatibility evidence |
| C | `compiler/staqex/quantum_semantic_ir_legacy.py` | 1,372 | Candidate only after consumer and compatibility evidence |
| C | `compiler/staqex/hir_legacy.py` | 1,135 | Candidate only after consumer and compatibility evidence |
| C | `compiler/staqex/pipeline_legacy.py` | 1,096 | Candidate only after consumer and compatibility evidence |
| C | `compiler/staqex/ast_nodes_legacy.py` | 1,064 | Candidate only after consumer and compatibility evidence |
| C | `compiler/staqex/finite_binder_legacy.py` | 1,027 | Candidate only after consumer and compatibility evidence |

The first two batches represent 8,000 current source lines. The seven
conditional candidates represent another 8,934 lines, but are not approved for
movement or deletion by this plan. The current measured figures may differ from
main until the current branch is delivered; refresh the baseline against the
approved implementation base before execution.

Other sizable files include `runtime/evaluator.py` (929),
`backend/qasm/emitter.py` (917), `qpu_ir.py` (737), and `cli.py` (669). Do not
add them to the first execution batch based on size alone.

## Proposed execution batching

### Parent batch: Core source responsibility decomposition

Keep one overarching Issue/specification and approval packet for the first two
large owners. Their initial 8,000 physical facade lines include family
forwarders; current residual private-method spans total 6,365 inclusive AST
lines and already exclude the accepted operator successors. Many existing
family modules remain thin forwarders, so inventory implementation ownership,
not package names or facade size alone. The Phase 0 inventory must include
shared/private consumers and exact inherited guard projections. Avoid
individual LISS records for each module or extracted helper.

1. **TypeChecker batch — 4,416-line starting facade (86 direct methods).** Inventory residual
   operator, declaration, expression, call, unit-check, and orchestration
   bodies; exclude already-separated implementations from duplicate movement.
   Preserve recursive private calls, shared state, error order, diagnostics,
   aliases, and inherited consumers. The work is not a promise to move every
   method if evidence shows a body belongs in the facade/orchestrator.
2. **Parser batch — 3,584-line starting facade (125 direct methods).** Inventory residual grammar
   families and token/cursor/recovery state. Reuse or account for existing
   successor modules. Do not partition on keyword strings alone; preserve
   token consumption, diagnostics, recovery, and parse ordering.

The two owner sections may share one parent Phase 0, Red review/acceptance,
implementation, Refactor/review, and final-verification approval packet when
their artifacts are ready together. They remain individually traceable
subsections, and a failure in one must not be hidden by the other's passing
results. Inherited exact-source guard adaptation is part of the same bounded
cohort. If Phase 0 finds a dependency or consumer boundary that makes a
combined phase unsafe, request an explicit scope amendment before Phase 1.

### Later candidate inventory

After A/B, revisit the seven conditional legacy candidates and other owners
using actual consumers, private imports, serialization/diagnostic contracts,
and source-structure evidence. Create later execution batches only for proven
responsibility boundaries. `legacy` in a filename is not evidence that code is
dead or safe to remove.

## Approval sequence

This plan changes task grouping, not the repository's typed approval model.

1. Current authorization covers this Phase 0 plan/design work only.
2. Phase 0 scope/spec and the named A/B batch boundary were accepted by the
   Adjudicator on 2026-12-04 (`続けて` response to the unique acceptance ask).
3. Separate Phase 1 Red execution approval covers the full named batch's
   acceptance-test authoring. Red review and test acceptance remain separate.
4. Separate Phase 2 implementation approval covers the accepted batch scope.
5. Phase 3 refactor/review and final verification remain explicit gates.
6. Commit, push, PR, CI and merge permissions are not included in this plan.

One approval packet may cover all ready artifacts in a named batch. It must
still report focused and all-blocking verification separately, identify the
tested SHA/environment, inventory actual consumers (including private imports),
and rerun blockers after the final commit. Review/CI success is not human
acceptance.

## Model and tool routing proposal

The current target routing is implementation `host` and review `same_context`,
with no pinned model identifier. Keep deterministic repository tools as the
authority for counts, AST/import searches, hashes, lifecycle checks, linters,
and tests.

- **Default for this program:** recommend `GPT-6 Luna` at `medium` reasoning.
  Raise to `high` only when a specific cross-module ambiguity or review gap
  remains. Keep one parent plan and narrow each model request to a single
  owner, exact consumers, acceptance clauses, and deterministic results. Do
  not repeatedly load both full source files into every turn.
- **Escalation:** if Luna misses a dependency, conflicts with a deterministic
  result, or cannot produce a complete boundary after one focused attempt,
  propose `GPT-6.2 Sol` for that bounded decision/review. Reserve `GPT-6.2
  Astra` for unresolved architecture or correctness questions that Sol cannot
  settle. Escalation is not automatic and does not change phase approval.
- **Phase 1/2/3:** use Luna as the host model under this proposal; use
  deterministic tests and structural checks for behavioral claims. Keep the
  configured same-context review unless the Adjudicator separately accepts a
  routing change or the host provides a required separate reviewer.
- **Model selection status:** proposed only. No `runtime-routing.toml` change
  or model-selection approval is recorded here. Model identity/reasoning must
  be recorded as actually displayed for each substantial attempt; token usage
  must remain `N/A` if the environment does not expose an attributable metric.

This keeps the largest safe work unit human-approved while avoiding repeated
LLM inspection: deterministic tools gather file/consumer/test evidence once;
Luna handles the bounded cross-module design and implementation; escalate only
on concrete evidence; each phase gets one consolidated review packet per named
batch.

## Applied process lessons

- `split-consumer-inventory-must-validate-exact-successors`: enumerate exact
  pre/post module paths and real consumers; do not relax old guards broadly.
- `red-test-must-exercise-live-implementation-boundary`: Phase 0 must identify
  live implementation and consumer entrypoints before Red tests are accepted.
- `migration-test-shape-invariance`: exercise fixtures and consumers against
  both original and extracted shapes.
- `structural-guard-complete-ownership`: account for nested definitions,
  private imports/calls, and unique implementation ownership.
- `historical-inventory-return-with-successor-validation`: preserve
  predecessor evidence while validating exact successor shapes separately.

## Phase 0 deliverables and verification

- Current-branch source snapshot and per-owner line counts.
- Exact TypeChecker/Parser responsibility inventory, including moved families,
  public/private consumers, import/call edges, shared state and diagnostics.
- Candidate module boundaries and complete in/out file/test path lists.
- Dependency graph and risks for changing both owners in one batch.
- Named acceptance clauses and test/consumer/regression verification plan.
- Architecture/implementation-readiness findings and unresolved boundaries.
- Model proposal review; no routing file mutation without selection approval.
- Exact pre/post inventories for `tests/liss_0590_guard_support.py` through
  `tests/liss_0593_guard_support.py`, their copied roots and dependent tests;
  predecessor fixture bytes remain immutable.
- Record that the facades and existing successor packages have identical
  bytes between current HEAD and cached `origin/main`; future execution still
  refreshes its base and source/guard evidence after delivery.

No source or test edits are authorized in Phase 0. Unknown runtime reachability,
coverage gaps, missing consumer probes, or unavailable review evidence must be
reported as gaps rather than assumptions.

## AI planning record

- ID: AIP-WP-0176-001
- Status: proposed
- Created: 2026-12-04
- Planning size: XL
- Intended route: host with strong reasoning for architecture/cross-module
  work; deterministic tools for inventory and verification; same-context
  review per current routing
- Displayed model/reasoning: current authoring identifiers are not exposed in
  repository evidence; user reports current selection `GPT-6 Luna`; proposed
  work model is `GPT-6 Luna` (`medium`, conditionally `high`); `GPT-6.2 Sol`
  and then `GPT-6.2 Astra` are evidence-based escalation options
- Token estimate: N/A; no calibrated repository-specific estimator or stable
  actual usage metric is available
- Basis: two active owners totaling 8,000 current source lines, extensive
  compatibility consumers, multiple phase artifacts, and blocking full-suite
  verification
- Assumptions: current checkout line counts represent the proposed design
  baseline only; refresh on the execution base SHA
- Confidence: high for measured line counts and current routing; medium for
  batch cohesion until complete Phase 0 consumer inventory
- Revises: none
- Superseded by: none

## Next approval

- Phase 2 implementation approval was received 2026-12-04, then paused before
  source edits after the nine-method relative-import conflict. The user chose
  Option 1 and accepted its Phase 0 amendment on 2026-12-04.
- A Phase 2 attempt exposed a baseline-oracle defect: zero of 195 recorded AST
  hashes match the accepted immutable source snapshots. The attempt was
  reverted; see the new bounded [Phase 1 correction request](../collaboration/reviews/2026-12-04-liss-0596-phase1-hash-oracle-correction-request.md).
- The Adjudicator accepted the Phase 0 post-split C05 amendment on 2026-12-09
  (`続けて` response to the unique request). This is design acceptance only.
- The Adjudicator accepted the Phase 1 C05 correction on 2026-12-10; evidence
  is recorded in
  `../collaboration/reviews/2026-12-09-liss-0596-c05-post-split-phase1-request.md`.
- ADR 0229 accepted the Parser constructor-port names and registration
  contract on 2026-12-10.
- The constructor-port Phase 1 Red correction was accepted and committed as
  `88909b2907ba6d4fe9eba3ea44ca88cb26069595`; focused, inherited consumer,
  root blocking, spec, lifecycle and diff checks were rerun on that SHA.
- Current next approval: renewed Phase 2 implementation approval in
  `../collaboration/reviews/2026-12-04-liss-0596-phase2-renewal-request.md`.
  Phase 3 and final verification remain separate gates.
- Post-review required: yes; Phase 2 review, Phase 3 review, final
  verification, and delivery each remain separate gates.
