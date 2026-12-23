# WP-0176: 責務分割の大規模バッチ計画

| Field | Value |
|---|---|
| Status | Batch C merged (#631). Batch D merged (#633). LISS-0606 retirement blocked by history checks |
| Phase | LISS-0606 C08 retirement of all eight legacy modules approved, verification pending |
| Initial / current size | XL / XL |
| Related | [LISS-0606](../issues/LISS-0606-legacy-retirement-audit.md), WP-0175, [LISS-0604](../issues/LISS-0604-legacy-owner-migration.md), [LISS-0605](../issues/LISS-0605-top-ten-responsibility-split.md) |
| Scope approval | 2026-12-18 LISS-0606 Option C, eight historical names |
| Implementation allowed | Retire the eight C08 modules and add the declaration. No remote delivery. |
| Branch | `codex/liss-0606-legacy-retirement-audit` from `fc468cbf` |

## Goal

Reduce the cognitive load of maintaining large Python source files by moving
existing responsibilities behind clear module boundaries while preserving
behavior, imports, diagnostics, ordering, and compatibility. Physical line
count reduction is not the success criterion; aim for about 300 physical lines
per source file while allowing cohesive exceptions and splitting distinct
responsibilities below 300 lines when that lowers cognitive load without
needless indirection.

Use one parent plan to coordinate large responsibility batches. Do not create a
separate LISS for each moved file or helper. A batch may cover multiple source
files and tests when they form one responsibility boundary. Keep Phase 0,
Phase 1 Red, test review/acceptance, Phase 2 implementation, Phase 3 review, and
final verification as distinct approval gates.

The 2026-12-11 shared-symbol Phase 1 correction was accepted after aligning the
C01/C03/C05 oracle with the accepted `SHARED_SYMBOL_OWNERS` map. It checks exact
definition ownership, same-object facade re-exports and preserved class
metadata, and updates predecessor projections. It changed test/support
artifacts only. Phase 2 is being renewed against the accepted correction hashes.

On 2026-12-12 the Phase 2 candidate reached the post-split shape, then focused
verification found 12 C08/C09 harness failures. The exact method owners and
shared symbols pass their structural checks; failures are in synthetic-root
construction and comment-only negative controls. The autonomy lane is paused
for human Phase 0 scope-amendment acceptance; see the
[request](../collaboration/reviews/2026-12-12-liss-0596-post-shape-harness-phase0-amendment.md)
and [Review Summary](../collaboration/reviews/2026-12-12-liss-0596-post-shape-harness-phase0-review-summary.md).

On 2026-12-13 the inherited cohort reported 746 passed / 61 failed, so Phase 2
was paused. The Adjudicator accepted a bounded Phase 0 amendment and the AI
approved the test/support-only Phase 1 correction under the existing grant.
The 15 test/support and five lifecycle paths are pinned in the
[execution request](../collaboration/reviews/2026-12-13-liss-0596-inherited-consumer-phase1-execution-request.md).
No product implementation is currently authorized; renew Phase 2 only after
the correction is reviewed and accepted.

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

## Approval sequence and refactor-autonomy grant

On 2026-12-11 the Adjudicator authorized the latest template refactor-only
policy for LISS-0596 and delegated its in-scope phase decisions. The grant is
limited to this Issue and branch `codex/liss-0596-residual-bodies`; it expires
when the Issue is completed, closed, or invalidated. It covers the exact 17
mutable production paths in the accepted Phase 2 renewal and each accepted
Phase 1 correction inventory. WP-0175 defects, unrelated dirty LISS-0593/0594
work, public behavior/API changes, test weakening, scope expansion, architecture
or technology choices, and delivery are excluded.

The goal is approximately 300 physical lines per source file, including code
behind facades. Record cohesive exceptions and split smaller files only when
responsibility boundaries improve comprehension. Keep the existing LISS units.

The AI records Phase 1, Phase 2, Phase 3, and final-verification decisions as
**AI-delegated approvals**, with reviewer findings and evidence. Existing phase
order, accepted specs, required reviews, consumer checks and all-blocking
verification remain mandatory. Human approval is required again only at a
grant stop condition or for delivery and other authority outside this grant.

### AI-delegated decision log

- **2026-12-14 — class-body path scope amendment approved by Adjudicator.**
  The exact 16 candidate production paths in
  `docs/collaboration/reviews/2026-12-14-liss-0596-class-body-path-scope-request.md`
  are added to the LISS-0596 allowlist. This is scope only.
- **2026-12-14 — class-body Phase 1 Red approved by AI under the grant.** The
  exact test/support/fixture set, pre-edit hashes, exclusions and Red intent
  are in
  `docs/collaboration/reviews/2026-12-14-liss-0596-class-body-phase1-red-execution.md`.
  Production implementation remains prohibited until Red review and
  acceptance.

- **2026-12-14 — next class-body Phase 0 design scope approved by the
  Adjudicator.** The bounded design inventories Parser and TypeChecker class
  method families and their large coordinators. It does not authorize tests,
  source edits, or delivery. Candidate owners, invariants and the consumer/guard
  inventory are recorded in
  `docs/collaboration/reviews/2026-12-14-liss-0596-class-body-split-phase0-design.md`.
  Same-context review and Phase 0 acceptance are recorded. The Adjudicator
  approved the exact 16 production paths; AI-delegated Phase 1 Red is limited
  to the accepted test/support/fixture set. Phase 1 review/acceptance, Phase 2,
  Phase 3 and final verification remain separate decisions under the grant.

- **2026-12-14 — eight-owner scope amendment accepted for Phase 0 design.**
  The user replied `リファクタを続けて` to the exact eight-path amendment
  request. The Phase 0 design is recorded in
  `docs/collaboration/reviews/2026-12-14-liss-0596-owner-splits-phase0-design.md`.
  This permits design review only; Phase 1 test edits and Phase 2 source edits
  remain separate AI-delegated decisions.

- **2026-12-14 — eight-owner Phase 0 accepted by AI under the grant.**
  Same-context review verified the 54-method AST inventory, exact 25-path
  successor shape, consumers, predecessor projections and exclusions. See
  `docs/collaboration/reviews/2026-12-14-liss-0596-owner-splits-phase0-review-summary.md`.
  Phase 1 Red execution is a separate delegated decision.

- **2026-12-13 — Phase 2 Green accepted; Phase 3 review delegated.** Focused
  LISS-0596 109/109, LISS-0584 6/6, carrier consumers 6/6, inherited
  LISS-0590–0594 807/807, spec 161/161, and CI-equivalent root 3,628/3,628
  passed on dirty HEAD `7a8a38c5802e7356f85119e3eca194802e3bfef0`.
  Lifecycle/Unicode/compile/diff checks passed. Phase 3 is bounded to the exact
  17 production paths; new paths require a human scope amendment.

- **2026-12-13 — Phase 3 disposition reached the exact path boundary.** The
  same-context review recorded all above-target modules and found that distinct
  parser/typechecker responsibilities need additional owner paths to continue
  toward the 300-line goal. No Phase 3 source edit was made. Work is paused for
  the bounded request at
  `docs/collaboration/reviews/2026-12-13-liss-0596-next-batch-scope-amendment-request.md`.

- **2026-12-13 — LISS-0584 predecessor-projection Phase 1 correction
  accepted.** Same-context review accepted the opt-in mutation-preserving
  projection after strict validation of the live successor, and pinned the
  revised LISS-0590 carrier by exact SHA in LISS-0593. LISS-0584 6/6, focused
  109/109, carrier consumers 6/6, inherited 807/807, spec 161/161, lifecycle,
  compileall, and diff checks pass. Phase 2 was renewed for the exact 17
  production paths; the subsequent root all-blocking run passed 3,628/3,628.
- **2026-12-11 — Phase 1 C05/C10 correction execution approved.** The AI
  reviewed the accepted Phase 0 amendment, correction request, and existing
  Review Summary, then confirmed all nine pre-edit hashes. Scope is limited to
  the exact test/support and lifecycle-record paths in the request. Product
  implementation is excluded. Red review and acceptance remain required under
  the grant.
- **2026-12-11 — Phase 1 C05/C10 correction accepted.** Focused Red was 67
  passed plus the same nine declared Reds; inherited consumers 807/807, root
  blocking 3,628/3,628, spec verification 161/161, lifecycle and document
  checks passed. See the correction Review Summary.
- **2026-12-11 — inherited-reader Phase 1 execution approved.** AI review
  accepted the existing exact test/support/fixture inventory after confirming
  the four dirty carrier files are protected starting inputs and only their
  accepted additive projections may change. No product-source edit is
  included.
- **2026-12-11 — inherited-reader Phase 1 accepted.** Focused result: 73 passed
  and seven expected C03/C05/C07/C10 Reds. The C08 synthetic successor
  compatibility checks and C09 actual-reader rejection controls pass. The
  inherited cohort passed 807/807, all-blocking suite 3,628/3,628, spec
  161/161, and lifecycle checks. See the
  [Phase 1 Review Summary](../collaboration/reviews/2026-12-11-liss-0596-inherited-reader-phase1-review-summary.md).
- **2026-12-11 — Phase 2 implementation approved by the AI under the grant.**
  The original 17 production paths remain the entire implementation allowlist.
  The renewed packet pins the accepted Phase 1 correction hashes and
  verification. Test/support/fixture/manifest changes, WP-0175 defects, and
  delivery remain excluded. See the
  [Phase 2 Review Summary](../collaboration/reviews/2026-12-11-liss-0596-phase2-implementation-review-summary.md).
- **2026-12-11 — Phase 2 approval renewed after shared-symbol Phase 1
  correction.** The accepted corrected test/support hashes and exact 17-path
  production boundary were reviewed. Implementation is authorized only within
  that boundary; post-implementation review, Phase 3, final verification, and
  delivery remain separate. See the
  [shared-symbol Phase 2 Review Summary](../collaboration/reviews/2026-12-11-liss-0596-shared-symbol-phase2-renewal-review-summary.md).
- **2026-12-11 — Phase 2 paused before product edits.** The accepted Phase 1
  structural guard allows the private registration import but rejects the
  required post-class registration call from ADR 0229. No product source was
  changed. The Phase 0 amendment was subsequently accepted by the Adjudicator;
  test-only Phase 1 correction is in progress under a separate AI-delegated
  execution decision.
- **2026-12-11 — Phase 1 Red correction execution approved by the AI under
  the grant.** The exact registration call is added to C05's post-shape oracle
  and copied-root projections using only the test and support paths. No
  product edits are authorized. See the
  [Phase 1 execution record](../collaboration/reviews/2026-12-11-liss-0596-parser-registration-phase1-execution.md).
- **2026-12-11 — Parser registration Phase 1 correction accepted by the AI
  under the grant.** Focused suite: 82 pass / 10 expected Red; inherited
  807/807; all-blocking 3,628/3,628; spec 161/161; lifecycle and syntax pass.
  No product source changed. Phase 2 is under renewed review against the new
  test/support hashes.
- **2026-12-11 — Phase 2 paused before product edits.** `_call_op_name` must
  increase one relative-import level to preserve the resolved
  `compiler.staqex.ast_nodes` target, while the accepted shared-symbol oracle
  pins exact AST equality. No production file changed. A bounded Phase 0
  amendment is requested to normalize only this import and retain exact target,
  names, aliases, order, and negative controls.
- **2026-12-11 — Phase 0 shared-helper import amendment accepted and Phase 1
  Red execution approved by the AI under the grant.** Only the test and support
  paths may change; `_call_op_name` is the sole import-depth exception.
  Product implementation remains unauthorized. See the
  [Phase 1 execution record](../collaboration/reviews/2026-12-11-liss-0596-shared-helper-import-phase1-execution.md).
- **2026-12-11 — Parser registration Phase 2 Green implementation approved by
  the AI under the grant.** The accepted Phase 1 hashes and the exact 17-path
  production boundary were reviewed. Tests/support/fixtures/manifests/guards,
  WP-0175 fixes, and delivery remain excluded. See the
  [Phase 2 Review Summary](../collaboration/reviews/2026-12-11-liss-0596-parser-registration-phase2-review-summary.md).

1. Phase 0 scope/spec and the named A/B batch boundary were accepted by the
   Adjudicator on 2026-12-04 (`続けて` response to the unique acceptance ask).
2. Phase 1 Red execution, review, and acceptance are complete for the accepted
   batch artifacts; their dirty-worktree attribution limitation is disclosed
   in the Review Summary.
3. The 2026-12-10 Phase 2 approval covered only the exact production paths in
   its packet. The attempt stopped at inherited-reader failures and returned
   to baseline; the accepted Phase 0 amendment now defines the required
   predecessor projections and separate Phase 1 correction.
4. Phase 1 correction, Phase 2, Phase 3, and final verification remain distinct
   decisions and review records, now AI-delegated under the active grant.
5. Commit, push, PR, CI delivery and merge permissions are not included.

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

- The approved 16-path class-body batch has passed Phase 2/3 review. Focused
  LISS-0596 is 118/118 and spec is 161/161. Active-Red is retired; all-blocking
  passed 3,746/3,746 with no exclusions. See the
  [Phase 2/3 Review Summary](../collaboration/reviews/2026-12-14-liss-0596-class-body-phase2-result-review-summary.md).
- `parser.py` is now 246 physical lines after blank-run cleanup. The next
  measured candidate is the 514-line `typechecking/operators.py`; its source
  path and a new cohesive helper owner need a human-approved scope amendment
  before Phase 0 can begin.
- No commit, push, PR, CI dispatch, or merge is included in the active grant.

- Phase 2 implementation approval was received 2026-12-04, then paused before
  source edits after the nine-method relative-import conflict. The user chose
  Option 1 and accepted its Phase 0 amendment on 2026-12-04.
- A Phase 2 attempt initially appeared to expose a baseline-oracle defect:
  zero of 195 recorded AST hashes matched when checked with CPython 3.14.
  Cross-version investigation on 2026-12-11 showed all 195 match under the
  CI-pinned CPython 3.12.6; the apparent defect and fixture-rewrite proposal
  were superseded. The baseline remains unchanged.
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
- The inherited-reader Phase 0 design and its Phase 1 carrier extension were
  accepted on 2026-12-10. Evidence is in the current Phase 1 Review Summary;
  the disclosed dirty-file attribution limitation remains part of that
  acceptance.
- Current action: implement within the accepted exact 17 production paths.
  Phase 2 result review/acceptance, Phase 3 and final verification remain
  distinct delegated decisions.
- Phase 2 focused implementation evidence passed, but inherited/root
  verification exposed predecessor-reader conflicts beyond the closed Phase 2
  source paths. The attempted source edits were returned to baseline with the
  user's approval. Do not edit tests, guards, fixtures, or product source
  before new gates.
- Post-review required: yes; Phase 2 review, Phase 3 review, final
  verification, and delivery each remain separate gates.


2026-12-14 LISS-0596 owner-split add-on: Phase 1 Red accepted; Phase 2 Green is in progress under the delegated approval recorded in [the review summary](../collaboration/reviews/2026-12-14-liss-0596-owner-splits-phase2-implementation-review-summary.md). Exact 17-path write set only.

## 2026-12-17 — six-owner working-tree verification

Operator split verified on dirty HEAD 7a8a38c5 (3,750 root tests and 161 spec checks passed). Static AST inventory found six mixed owners totaling 2,139 lines. [Scope amendment](../collaboration/reviews/2026-12-17-liss-0596-six-owner-scope.md) approved by human. Delegated review and final working-tree checks passed for 34 moves across six siblings (123 focused, 3,751 root, 161 spec). Human approved local commits and verification on the resulting SHA. Delivery remains separate.

## 2026-12-17 LISS-0596 history repair on codex/liss-0596-residual-bodies

Human grant for the test-only repair through working-tree final verification.
Expires at completion or scope change. No delivery. AI-delegated approvals:
Phase 0 accepted the R06 history amendment, Phase 1 approved for regression
coverage. Preserve all old fingerprints, production files and prior fixtures.
Phase 1 Red accepted after same-context review: new corrupt-history probe
observed HEAD instead of dca93187. Both exact revision and rejection reason
are asserted. AI Phase 2 authorized for the three inherited readers only.

AI-delegated approvals: Phase 2 Green accepted. Phase 3 same-context
review accepted the exact new R06 digest and preserved historical branch.
Both staged and live readers project the reviewed successor through the
existing predecessor reader. All original substitutions, fingerprints and
negative controls remain. No production edits. Working-tree final verification
accepted on f3cf2832cb9f1cf3cb1e5f32e5f6839bbdebf1c8 plus four test files
in an isolated clone without the projection marker. Darwin arm64 CPython
3.12.6, python3.12 -m pytest tests/ -q --tb=short: 3752 passed (1673.79s),
including 124 focused, 807 adjacent and 42 consumer cases within adjacent.
All five prior failures resolved plus one new negative test. Spec run_all.py
161/161. Lifecycle checks passed. Verified byte identity against workspace.
Human approved the repair commit and verification on its SHA. No delivery.

## 2026-12-17 Batch C — legacy ownership migration

PR #630 merged at 699ee028. [LISS-0604](../issues/LISS-0604-legacy-owner-migration.md)
covers the seven large candidates and the live 141-line when binding owner.
Human approval covers investigation and Phase 0 design. [M01–M08](../specs/legacy-owner-migration.md)
accepted by the human on 2026-12-17. Bounded grant recorded below. Report migration and zero-use evidence
per file to the human before any separate retirement decision.

### LISS-0604 — 2026-12-17 human grant

Human authorized Phase 1 Red and AI-delegated approvals on
codex/liss-0604-legacy-migration through working-tree final verification.
M01–M08 and the inventory rule in docs/specs/legacy-owner-migration.md
bound the eight owners, their successors (about 300 physical lines each),
proven direct consumers, registration and affected tests. Require Red review
before Green, Phase 3 and final verification separately. Check private and
dynamic consumers, prior pickle bytes, negative controls, focused, adjacent,
root pytest, spec and lifecycle. Expires on completion or invalidation.
No deletion, weakening, public change, unrelated repair, commit or delivery.

First Red unit: tests/test_liss_0604_legacy_migration.py (new M01–M08
characterization and ownership probes) and tests/liss_0596_guard_support.py
(NEW_TESTS, exact path for the closed historical listing used by 0591/3/4).
Use pinned 699ee028, not HEAD. Keep all historical evidence and extra/missing
controls. No implementation before review.

AI-delegated approvals — Phase 1 review checkpoint. At 699ee028 with
test-only changes, CPython 3.12.6 macOS arm64, 8 expected ownership Reds,
61 pass incl. 0445, 0580, 0592 boundary, 0594 and finite-binder aliases.
Initial test mistakes: replaced only repr(dataclasses.MISSING) with its
stable name and asserted the specified 0445 evolution rejection. Baseline
class references and representative values pass. No exclusions. No Green
claim. Proceed with M06 controls and AST-family substep under the same grant.

Phase 0/1 structural correction approved before editing: verify AST-owner
relocation against pinned bytes. tests/liss_0604_ast_support.py (new fixed
source comparison), tests/test_liss_0604_legacy_migration.py (shape and
type-hint controls), tests/liss_0596_guard_support.py (exact inventory,
earlier readers and restored roots), tests/test_liss_0596_residual_body_split_red.py
(R01 and synthetic 43 paths), tests/test_liss_0593_pure_families_red.py
(F06 separate predecessor comparison), tests/test_liss_0593_guard_composition_red.py
(exact live F06 digest). Preserve original 49, 43, 41 path forms and
extra/missing/byte rejection. Product boundary under compiler/staqex:
ast_nodes_legacy.py, ast_nodes.py, ast_model/{__init__,atoms,expressions,
operators,types,statements,declarations,scientific}.py for all 103 AST
classes and Visibility/Expr/OpExpr/Stmt. No changes to unaffected importers.

AI-delegated approvals — AST Phase 1 accepted after same-context review.
9 explained Reds (8 implementation owners and missing AST package), 10 pass.
Exact ranges cover 103 classes and four aliases exactly once. All five M06
mutation controls reject. Public ast_nodes.py stays unchanged to retain
historical qualified names and forward references. The old module remains
a required compatibility bridge, not eligible for deletion. Phase 2 approved
for the eight ast_model files and ast_nodes_legacy.py only. No test edits in Green.
Outstanding ownership Reds are not exclusions or completion evidence.

2026-12-17 LISS-0604 Phase 2 AST trial stopped, delegation suspended.
Human compatibility decision required under refactor-autonomy-policy.
inspect.getsource failed for 103/103 public AST classes versus 0/103 at
699ee028. Trial withdrawn. No production diff, no deletion. Phase 1 tests
remain Red. See [AST review](../collaboration/reviews/2026-12-17-liss-0604-ast-metadata.md).

2026-12-17 LISS-0604: human accepted the AST metadata amendment and
renewed the bounded AI grant through final verification. Actual defining
modules for 103 AST classes only. Preserve both import paths and old-to-new
pickle loading. New-to-old pickle loading is not required. No deletion,
commit, delivery or unrelated contract change. Original scope/expiry applies.
AI-delegated approvals: Phase 0 amendment accepted, Phase 1 correction
authorized. Same test paths as above including tests/liss_0596_guard_support.py
for the ast_nodes.py historical projection. Require fresh source/annotation
checks, versioned serialization and an old-import block before Green.

AI-delegated approvals — revised Red accepted after re-review. At 699ee028
10 expected failures (eight owners, no model package, blocked old import)
and 11 passes including wrong-alias rejection. Count only named declarations,
not assignment to annotation namespaces. Exactly 107 definitions including
four aliases. Phase 2 approved for AST model, public facade and legacy
compatibility import. Test identities and negative controls frozen.

AI-delegated approvals — AST copy correction Phase 0/1. First full run
at 699ee028 plus AST edits: 3752 pass, 14 historical copy failures all
"missing AST model" and seven expected remaining owner Reds. 0590 make_shape
builds the shared targets for 0590/0591/0592. Add tests for copying the
eight validated siblings from the canonical tree only for typechecker
shapes, including conflicts and missing files. Authorized files:
tests/test_liss_0604_legacy_migration.py, tests/liss_0604_ast_support.py
(copy contract), tests/liss_0590_guard_support.py (make_shape) and
tests/liss_0593_guard_support.py (only an exact additional reviewed
digest for CARRIERS[0]). Preserve staged 0596 hash and all old controls.

AI-delegated approvals — M06 regression Red accepted: inherited make_shape
returned zero of eight model files. Existing drift must raise without overwrite.
Green authorized for the three test-support files, no production edits.

AI-delegated approvals — AST M06 copy repair and Phase 2 AST substep
accepted after 15/15 focused checks. Phase 3 AST review accepted: 103 classes
and four aliases in eight model files (31–204 lines), 116-line public facade
and three-line historical path. Old imports still required by saved data.
No retirement decision. No full LISS-0604 Green or final acceptance.
Isolated 699ee028 plus 18 paths: 3767 pass, seven pending owner Reds.
No previous failures remain outside those seven. The AST-only metadata grant
does not cover the remaining 41 classes and 188 functions. Stop before
changing those qualified paths under the compatibility rule. See the
2026-12-17 LISS-0604 AST metadata review for the requested group decision.

Human approval resumes LISS-0604 for all seven remaining owners, including definition metadata and old-to-new compatibility. AI Phase 0 accepts the remaining-owners inventory and authorizes Phase 1 M01–08 extension in tests/test_liss_0604_legacy_migration.py. Preserve all eight paths, no deletion or delivery.

AI Phase 1 review accepted 15 expected Red (7 body, 7 definition owner, 1 cold import), 15 pass. Phase 2 authorized for remaining-owners inventory. Keep original call signatures, old globals and binding patch points.

AI M06 Phase 0/1 correction. 168 pass, 12 failures at owner metadata, compatibility AST, pipeline bytes and inventory. Update only tests/{test_liss_0580_legacy_when_binding_red,liss_0583_guard_support,test_liss_0584_repair_boundary_red,liss_0593_guard_support,test_liss_0593_pure_families_red,test_liss_0593_guard_composition_red,liss_0596_guard_support,liss_0604_ast_support,liss_0604_history,test_liss_0604_legacy_migration}.py. Retain fixture bytes and negatives. Add exact post-shape projections pinned to reviewed file digests with missing and drift controls.

AI Phase 1 M06 accepted three missing-helper Reds plus inherited structural failures. Phase 2 projection authorized. Public import contracts, old globals, isolated successor smoke and binder patch counts already pass.

M06 AI test correction reviewed: synthetic migration root needs unchanged fingerprint.py alongside both semantic entrypoints. Copy that dependency, retain all assertions and mutations.

M06 Phase 0/1 delegated correction reviewed against test_o09_exact_four_carriers and inherited make_shape failures. tests/liss_0590_guard_support.py must accept exactly the revised R07 projection as well as the retained SHA. Pin this support revision in 0593. No other substitution. AI approves Green.

M06 AI Phase 0/1 G07 correction accepted. 248 passed before G07 pre failed its preserved protected-tests digest. The staged 0593 helper predates the 0580/0583/0584 carrier projections. Isolated replay identified these three exact files, restoring only those reviewed bytes passed unchanged R06 fingerprint. Authorize tests/test_liss_0593_guard_composition_red.py g_stage full roots only. Keep all negative cases and staged helper bytes.

M06 Phase 0/1 correction for tests/test_liss_0594_unitarity_family_red.py _source_shape. S05 reproduced missing owner modules because the historical flat root copies top-level files only. AI review accepts this Red and authorizes Green using exact historical_bytes for non-unitarity siblings only. Keep live unitarity hashes, path set, and full migration completeness checks unchanged.

AI Phase 2 accepted, Phase 3 review accepted, final worktree verification passed. Evidence in docs/collaboration/reviews/2026-12-17-liss-0604-post-migration.md. Focused 33, root 3785, spec 161/161. No retirement, commit or delivery authorized. Await commit permission and subsequent all-blocking verification on the resulting SHA before closure.

Human authorization received for the LISS-0604 local commit and all blocking checks on its SHA. Retain all eight compatibility paths. No delivery authorized.

## 2026-12-17 Batch D — 上位10件の責務分離

前段の配送は [#631](https://github.com/nn0cl/staqex/pull/631) で完了。旧8ファイルは保持。[#632](https://github.com/nn0cl/staqex/pull/632) の同期後に再計測した。

[LISS-0605](../issues/LISS-0605-top-ten-responsibility-split.md) で
[仕様 D01–D12](../specs/top-ten-responsibility-split.md) と
[全体影響台帳](../collaboration/reviews/2026-12-17-liss-0605-impact.md) を管理する。
一括の対象は10起点と依存根拠を記録した関連修正。約300物理行を目標に、字句・モジュール、ルーティング、IR・QASM、実行時評価、CLIの5単位を検証する。
公開契約変更、legacy廃止、無関係の不具合は除外。2026-12-17 人間が上位10ファイル、依存根拠に基づくプロジェクト全体の関連修正範囲、D01–D12をPhase 0で承認。その後の委任記録は末尾参照。AI委任は本件に限り完了・終了・失効まで。最終検証は仕様記載の全blockingを実SHAで実施する。

## AI-delegated approvals — LISS-0605

人間が Phase 1 Red の実行と Phase 1 レビューから最終検証までの AI 判断を明示承認。codex/liss-0605-top-ten-responsibility-split、基準 e775a268、D01–D12 と参照台帳に根拠を追記した関連変更のみ。約300物理行、公開契約と検査を維持。コミット・配送・削除を除外し、本件の完了・終了・失効で委任終了。host / same_context。実行開始時はテストのみ。

Phase 1 review: public entry points must retain their real module, signature and lookup location. Before acceptance refine the three new public ownership assertions to require a single forwarding return and a separate implementation, and check public function metadata. Retain private ownership, all comparison probes and frozen history. D11 add tests/liss_0605_history.py and inventory entry for exact source history, plus missing/extra/drift controls in the new test file.

Phase 1 Red accepted (same_context). tests/test_liss_0605_responsibilities.py 74f9a32717178ae230cf9b840b552740a8c3a0baf680c181c87218367d67f8b9 and tests/liss_0605_history.py 8668bcab29e123ff5aaeba5ff50092e33e23cbca0caed5ef40d94bba9dd66fbb. Ten expected ownership Reds, two differential import orders and four negative controls passed. Existing tests supply domain-specific checks. No product edits yet. Phase 2 Green authorized for inventoried siblings and entrypoints, preserving public function owners via explicit forwarding. The isolated Red root run excludes only the declared ten structural cases. No full Green claimed.

D11 delegated design / Phase 1 correction approved. Inherited run had 37 failures and 18 setup errors (382 passed) at evaluator anchors and fixed inventories. Preserve three original evaluator anchors. Check complete reviewed successor set, changed bytes and normalized evaluator before projecting to e775a268. Exercise live and corrupted copies before accepting adapter work. No changes to behavior or historical baseline hashes.

D11 correction Red reviewed and accepted (same_context, 16 passed, one missing ADDED_SHA). Missing, extra, changed owner/facade and changed inherited test have independent controls. Phase 2 adapter authorized for the listed paths only. Ten original structural Reds now pass.

D05/D08/D11 delegated correction. Red 8/200 from real C06/S06 caller filenames and S08 whole-AST/removed _lit anchor. Review accepted exact successor call sites and original S08 controls on verified predecessor bytes, with separate live mutation checks. Maintain all fixed 0589/0591 digests via exact inverse. Phase 2 resumes after this test migration.

D11 delegated Red correction accepted after reproduction. O09 sees the verified S08 migration as a byte change. S05 copies only top-level owners from the new tree into a historical flat root. Require exact source inventory before flat copy and only inverse the reviewed S08 digest. Preserve old 0593 carrier digests and add new reviewed 0590 digest. Phase 2 adapter correction authorized.

LISS-0605 Phase 2 verification pending local commit. Host implementation / same_context review. Root 3802 passed, zero exclusions, spec 161/161. Repository sanity 12/13. Template copy smoke refuses uncommitted docs/specs/top-ten-responsibility-split.md. No full Green, Phase 3 or final acceptance yet. Human local commit and SHA verification decision needed. See 2026-12-17-liss-0605-impact.md, D12 and review packet.

2026-12-18 LISS-0605 人間が対象82件のローカルコミットと実SHAでの全blocking再検証を承認。履歴付き複製で配布検査を含め再実行し、合格後に委任範囲内でPhase 3と最終検証を判定する。外部配送は含まない。

### AI-delegated approvals — LISS-0605 / 2026-12-18

2026-12-17のD01–D12委任と12-18のローカルコミット承認に基づく。対象は 50b08382aaaaa17682eb8a9f7fdd0faad1aef992、基準 e775a268。実装 host、レビュー same_context。この検証時点では外部配送は未承認。

1. Phase 2 Green 合格。未コミット仕様書による配布拒否は実SHAで解消。重点17件（新旧・正逆順の起動を含む）、隣接226件、全体3,802件、仕様161件、Repository sanity 13件が成功。各集合に重複あり。Phase 3を承認。
2. Phase 3 合格。対象63ソースとD12を照合。CLIの差し替え、QASMの入力順、評価器の登録順、履歴検査の正負対照を維持。型と可変状態・登録を持つevaluator.py 537行、統合入口modules.py 306行、コマンド登録cli.py 303行を例外として記録。最長174行の逐次出力は状態を共有する。target_routing_routing.py の命名重複は可読性の改善余地。追加変更なし、重点17件再合格。最終検証を承認。
3. 最終検証合格。変更のない同一SHAのコミット後検証を採用。履歴付きクリーン複製 /private/tmp/verify0605.tyooouvm/repo にて macOS 27.2.1 arm64、Python 3.12.6、pytest 9.0.3。01:19:46–01:50:52 JST、python3.12 -m pytest tests/ -q --tb=short --junitxml=../root.xml、失敗・エラー・スキップ・除外0。python3.12 tests/spec_verification/run_all.py、CIのPR専用を除く基本検査（配布、回帰21件、挙動基準3件を含む）、git diff --check HEAD^ HEAD も終了0。ログは複製の親に一時保存。検証の対象はローカルSHA。外部利用者、PRとマージ結果は未検証。記録の追加コミット時は全blocking再実行。

2026-12-18 人間がLISS-0605の検証記録コミット、実SHAでの全blocking再検証、push、PR作成、CI成功後のmainへのマージを承認。

## 2026-12-18 LISS-0606

[PR #633](https://github.com/nn0cl/staqex/pull/633) のマージ後、旧8名のpickle復元およびimport保証を終了する[C案](../specs/legacy-name-retirement.md)とPhase 0を人間が承認。Phase 1実行・レビュー後、[R1–R3再レビュー](../collaboration/reviews/2026-12-18-liss-0606-phase1-rereview.md)を実施。人間が修正済みテストを受入れ。[Phase 2調査](../collaboration/reviews/2026-12-18-liss-0606-phase2-dependency-audit.md)で移行対象を確定。試験補正を承認済み。未使用確認と人間の削除判断を分け、前件のAI委任を継承しない。

2026-12-18 LISS-0606のPhase 1補正・14件の範囲追加・C01修正・再レビューを人間が承認。[補正後の再レビュー](../collaboration/reviews/2026-12-18-liss-0606-phase1-migration-review.md)。重点350件成功、関連検査の既知失敗10件は再実行で全件成功。2026-12-18 人間が補正済みテストと再レビュー結果を受入れ。12件のSHA-256一致と旧8件の基準版との一致を確認。Phase 2再開を承認済み。旧8ファイルは保持。

2026-12-18 LISS-0606 [Phase 2検証](../collaboration/reviews/2026-12-18-liss-0606-phase2-verification.md)。全3,833件と仕様161件成功。配布元検査は未コミットの仕様書を拒否。同一内容のクリーンな一時複製で14項目成功。旧8ファイルの物理参照が残る。ローカルコミットと実SHAでの全blocking再検証を人間が承認。削除・配送は未承認。

2026-12-18 LISS-0606 実SHA 5faaec8c で全3,833件、仕様161件、sanity 14項目が成功。人間がPhase 3レビューと不在予行を承認。[全9構成の検証結果](../collaboration/reviews/2026-12-18-liss-0606-phase3-absence-review.md)。旧8ファイルを保持。実装移行8/8、未使用確認0/8、削除候補0/8。共有の履歴検査が現行の旧ファイルを必要とし、全構成で共通281件、一括不在で317件が不成功。次は履歴検査の一括移行範囲とPhase 0設計の判断。試験編集・削除・配送は含めない。

2026-12-18 LISS-0606 履歴検査の一括移行について、範囲追加とPhase 0設計開始を人間が承認。[H01–H12の判断資料](../collaboration/reviews/2026-12-18-liss-0606-history-phase0.md)。既存17件と新規2件を上限に、現行構成・固定版の履歴・予行を分離する案。2026-12-18 人間が履歴検査一括移行仕様H01–H12とPhase 0を受入れ。次はPhase 1 Red実行の承認。試験編集・削除は未承認。

2026-12-18 LISS-0606 履歴検査移行のPhase 1 Red実行と限定された既存検査の移行を人間が承認。[実行記録](../collaboration/reviews/2026-12-18-liss-0606-history-phase1-red.md)。新規59件中33件Red・26件成功、既存46件成功。次は試験レビュー。実装・削除は未承認。

2026-12-19 LISS-0606 [Phase 1 Redレビュー](../collaboration/reviews/2026-12-19-liss-0606-history-phase1-review.md)。人間の実施承認に基づき105件を再実行し前回と全ID・合否一致。追加対照で内部ID欠落、履歴取得元の取り違え、拒否理由の誤判定を検出。受入れ保留。次はR1–R3の試験限定修正・再実行・再レビューの判断。

2026-12-19 LISS-0606 [R1–R3再レビュー](../collaboration/reviews/2026-12-19-liss-0606-history-phase1-rereview.md)。承認済み試験3ファイルを補正。72成功・38想定Red。修正済み試験の受入れ待ち。実装・削除は未承認。

2026-12-19 LISS-0606 履歴検査一括移行。人間が[Phase 1 Red R1–R3修正済みテストと再レビュー結果](../collaboration/reviews/2026-12-19-liss-0606-history-phase1-rereview.md)を受入れ。基準 5faaec8c、対象3件のSHA-256一致。前回は72成功・38想定Red。今回は記録のみでテスト再実行なし。次はPhase 2 Green実装承認待ち。旧8ファイルの削除は別途人間が判断する。

2026-12-19 LISS-0606 [履歴検査 Phase 2検証・R4依頼](../collaboration/reviews/2026-12-19-liss-0606-history-phase2-r4-request.md)。補助実装と全blocking検証の人間承認を受け実施。固定後3894成功・3失敗。0583、0585、C01の読取変更は未実施。R4補正承認待ち。旧8件は維持。

2026-12-19 LISS-0606 [R4再レビュー](../collaboration/reviews/2026-12-19-liss-0606-history-r4-review.md)。人間が承認した3ファイルを補正、174件中170成功・4失敗。C01解消。複製先の欠落判定と0585の固定比較により受入れ保留。次はR5の範囲・設計判断。旧8ファイル維持。

2026-12-19 LISS-0606 [R5設計](../collaboration/reviews/2026-12-19-liss-0606-history-r5-phase0.md)。範囲と調査・設計開始を人間が承認。0583/0585原本と0604・0596の固定入力を照合。補助3件・試験2件を上限に提案。R5-01–08とPhase 0受入れ待ち。今回の試験実行・実装変更・削除なし。

2026-12-19 LISS-0606 人間が[R5-01–08と5ファイル限定方針](../collaboration/reviews/2026-12-19-liss-0606-history-r5-phase0.md)をPhase 0として受入れ。Phase 1 Red実行承認待ち。R4の4件は未解決。テスト変更・実装再開・旧8件の削除は含まない。

2026-12-19 LISS-0606 [R5 Phase 1 Red実行結果](../collaboration/reviews/2026-12-19-liss-0606-history-r5-phase1-red.md)。人間の承認により試験2ファイルだけを補正。183件中170成功、想定Red13（R4継続4・新規試験8・C01追加条件1）。動的344件は独立実行成功。次はテストレビュー実施承認。補助実装・旧8件は維持。

2026-12-19 LISS-0606 [R5 Phase 1 Redテストレビュー](../collaboration/reviews/2026-12-19-liss-0606-history-r5-phase1-review.md)。人間の実施承認により183件を再実行。170成功・13想定Red、前回の全ID・合否一致。R5-06逆方向の不一致とR5-02対象外混入の検出不足で受入れ保留。次は試験1ファイルの補正・再実行・再レビュー判断。

2026-12-19 LISS-0606 [R5 Red補正・再レビュー](../collaboration/reviews/2026-12-19-liss-0606-history-r5-phase1-rereview.md)。人間の承認により試験1ファイルを補正。187件中174成功・13想定Red。既存183件の結果一致、追加4件成功、誤動作8通りを検出。前回の指摘2件を解消し、補正済み試験の受入れ待ち。実装再開は別承認。

2026-12-19 LISS-0606 人間が[R5 Phase 1 Red補正済みテストと再レビュー結果](../collaboration/reviews/2026-12-19-liss-0606-history-r5-phase1-rereview.md)を受入れ。テスト2件と補助3件のSHA-256一致。前回は174成功・13想定Red。今回は記録のみ。次はPhase 2 Greenの補助3ファイル実装再開・全blocking検証の承認待ち。旧8件の削除は別途人間が判断する。

2026-12-19 LISS-0606 [R5 Phase 2 Green検証](../collaboration/reviews/2026-12-19-liss-0606-history-r5-phase2-verification.md)。人間が補助3件の実装再開・全blocking検証を承認。対象187件、通常全3910件、仕様161件、一時複製のsanity 14項目成功。次はローカルコミット・実SHA再検証の承認待ち。旧8件を維持。

2026-12-20 LISS-0606 R5。人間がローカルコミットと実SHAでの全blocking再検証を承認。検証結果はコミット後の実行記録で確認する。Phase 3の9構成予行、旧8件の削除、外部配送は含まない。

2026-12-20 LISS-0606 [R5 Phase 3レビュー・9構成予行](../collaboration/reviews/2026-12-20-liss-0606-history-r5-phase3-absence-review.md)。人間の承認で実施。親1ccb75fdは3910成功。一括不在で164失敗・168準備エラー。H11未達、旧8件維持。次は申告元識別と残存読取の一括調査・Phase 0設計の範囲判断。

2026-12-20 LISS-0606 [R6 Phase 0設計](../collaboration/reviews/2026-12-20-liss-0606-history-r6-phase0.md)。人間が調査・設計開始を承認。既存9構成の記録を照合。人間がR6-01–09と最大10ファイルの修復方針をPhase 0で受入れ。Phase 1 Red実行は別途承認待ち。

2026-12-20 LISS-0606 [R6 Phase 1 Red実行結果](../collaboration/reviews/2026-12-20-liss-0606-history-r6-phase1-red.md)。人間が受入試験作成と既存入力準備修正を承認。7試験ファイルを変更、258件中231成功、新規20失敗、既存7失敗。次はテストレビュー実施承認。旧8件維持。

2026-12-20 LISS-0606 [R6 Phase 1 Redレビュー・既存7失敗の調査](../collaboration/reviews/2026-12-20-liss-0606-history-r6-phase1-review.md)。人間の実施承認で再検証。258 IDの成否一致、231成功・27失敗。拒否理由、複製後変異、子のID照合、履歴固定比較の補正が必要。受入れ保留。次は0604履歴補助1件追加を含む最大11件のPhase 0補足設計判断。旧8件維持。

2026-12-20 LISS-0606 [R6 Phase 0補足設計](../collaboration/reviews/2026-12-20-liss-0606-history-r6-phase0-amendment.md)。人間が一括修復範囲、0604履歴補助を含む最大11件と設計開始を承認。同日、人間がA01–A08と最大11ファイルの修復方針を受入れ。Phase 1補正実行は別承認。旧8件維持。

2026-12-20 LISS-0606 [R6 Phase 1 Red補正と再実行](../collaboration/reviews/2026-12-20-liss-0606-history-r6-phase1-correction.md)。人間の承認で3試験ファイルを補正。前回258 IDを維持し26件追加、235成功・49失敗。次は再レビュー実施承認。旧8件維持。

2026-12-20 LISS-0606 [R6 A01–A08再レビュー](../collaboration/reviews/2026-12-20-liss-0606-history-r6-phase1-rereview.md)。人間の再レビュー実施承認。284件の成否一致、235成功・49失敗。A07の無変更となる負例を確認、A06の位置照合も補強推奨。受入れ保留。次は範囲内の試験2件の補正・再実行判断。旧8件維持。

2026-12-20 LISS-0606 [R6 A06・A07補正と再レビュー](../collaboration/reviews/2026-12-20-liss-0606-history-r6-a06-a07-rereview.md)。人間の承認で2試験ファイルを補正。前回284件の成否一致、追加3件成功。238成功・49 Red。指摘解消。人間が補正済みテストと再レビュー結果をPhase 1 Redとして受入れ。Phase 2 Green実装は別途承認待ち。旧8件維持。

2026-12-21 LISS-0606 [R6 Phase 2実装と全blocking](../collaboration/reviews/2026-12-21-liss-0606-history-r6-phase2-verification.md)。補助4件の実装を人間が承認。重点285/287、全件3975/3977成功。C01の単独・一括不在でO07とF06が失敗。Green未達。次は残存依存の範囲追加・Phase 0補足設計判断。旧8件維持。

2026-12-21 LISS-0606 [R6 O07・F06補足設計](../collaboration/reviews/2026-12-21-liss-0606-history-r6-inventory-phase0.md)。人間が調査・設計を承認。Phase 2は2失敗で中断中。同日、人間がI01–I10と最大14ファイルの修復方針をPhase 0で受入れ。設計時SHA-256は14/14一致。Phase 1実行は別判断。旧8件は維持。

2026-12-21 LISS-0606 [I01–I10 Phase 1 Red実行記録](../collaboration/reviews/2026-12-21-liss-0606-history-r6-inventory-phase1-red.md)。人間の実行承認に基づき5試験ファイルを変更。319件中291成功・28失敗。旧8件維持。次はテストレビュー実施承認。受入れとPhase 2再開は別判断。

2026-12-21 LISS-0606 [I01–I10 Redレビュー](../collaboration/reviews/2026-12-21-liss-0606-history-r6-inventory-phase1-review.md)。R1–R3の試験1ファイル補正・再実行・再レビュー承認待ち。受入れ保留。旧8件維持。

2026-12-21 LISS-0606 [I01–I10 R1–R3再レビュー](../collaboration/reviews/2026-12-21-liss-0606-history-r6-inventory-phase1-rereview.md)。承認された1試験ファイルを補正。追加13成功、重点332件中304成功・28 Red。既存319件の成否不変。同日、人間が補正済みRedと再レビュー結果を受入れ（試験SHA-256 cd59db8dfd2297a5ae5fc7be3902832a420c4828b5c71649aa914db14c53e2cd）。Phase 2 Green実装再開・全blocking検証の承認待ち。旧8件維持。

2026-12-21 LISS-0606 [I01–I10 Phase 2検証](../collaboration/reviews/2026-12-21-liss-0606-history-r6-inventory-phase2.md)。補助3件で19件解消、重点323/332、全体4013/4022。既存の読取元固定と競合。Phase 1試験1件の補正・再実行・再レビュー承認待ち。旧8件維持。

2026-12-21 LISS-0606 [0591・0604読取元固定の補正と再レビュー](../collaboration/reviews/2026-12-21-liss-0606-history-r6-reader-phase1-rereview.md)。承認済み試験1件を補正。重点325/336成功、既存332件の成否不変。別複製の候補で11失敗を含む21件成功。同日、人間が0591・0604読取元固定の補正済みRedと再レビュー結果を受入れ。補助3件のPhase 2実装再開・全blocking検証は別承認待ち。旧8件維持。

2026-12-21 LISS-0606 [読取元Phase 2検証](../collaboration/reviews/2026-12-21-liss-0606-history-r6-reader-phase2.md)。重点336件成功、全体4025/4026。11件解消、G05の旧版直接比較で新規1失敗。G05とC01の試験2件補正・再実行・再レビュー承認待ち。旧8件維持。

2026-12-21 LISS-0606 [G05・C01補正と再レビュー](../collaboration/reviews/2026-12-21-liss-0606-history-r6-g05-c01-phase1-rereview.md)。承認済み試験2件を補正し重点338/338成功。同日、人間がG05・C01の補正済み試験と再レビュー結果を受入れ。Phase 2 Greenの全blocking再検証は承認待ち。旧8件維持。

2026-12-21 LISS-0606 [G05・C01補正後のPhase 2 Green](../collaboration/reviews/2026-12-21-liss-0606-history-r6-g05-c01-green.md)。未コミット状態で重点338/338、全体4027/4027、仕様161/161、sanity 14/14成功。同日、ローカルコミットと実SHAでの全blocking再検証を人間が承認。全9構成の予行は別工程。旧8件維持。

2026-12-21 LISS-0606 [R6 Phase 3 予行結果](../collaboration/reviews/2026-12-21-liss-0606-history-r6-phase3-absence-review.md)。e1aa873c 通常4027件成功。9構成すべて不合格、一括4012成功・15失敗。C06・O09・H05–H07の一括修復範囲とPhase 0設計開始の判断待ち。旧8件はすべて維持。

2026-12-22 LISS-0606 [R7 Phase 0設計](../collaboration/reviews/2026-12-22-liss-0606-history-r7-phase0.md)。人間が3原因の一括調査・設計開始を承認。e1aa873c の読取経路とO09固定SHAを確認。仕様・設計書・Issue・WP・traceのみ更新。同日、人間がR7-01–09と最大5ファイルの修復方針をPhase 0で受入れ。Phase 1 Red実行は別途承認待ち。

2026-12-22 LISS-0606 [R7 Phase 1 Red実行記録](../collaboration/reviews/2026-12-22-liss-0606-history-r7-phase1-red.md)。人間が再現・3テストファイル補正・受入テスト作成を承認。e1aa873cで5構成再現、補正後各10成功13失敗、隣接40成功1失敗。テストレビュー実施承認待ち。Green・削除・配送なし。

2026-12-22 LISS-0606 [R7 Phase 1レビュー](../collaboration/reviews/2026-12-22-liss-0606-history-r7-phase1-review.md)。same_context。e1aa873c＋3テストで通常24件の結果一致。比較入力の拒否理由と環境変数退避の見逃しを再現。R1・R2のテスト1ファイル補正・再実行・再レビュー承認待ち。実装・削除なし。

2026-12-22 LISS-0606 [R7 Phase 1再レビュー](../collaboration/reviews/2026-12-22-liss-0606-history-r7-phase1-rereview.md)。人間承認の1ファイル補正と再実行を完了。R1・R2の見逃し対照18件を検出。5構成各10成功20 Red、隣接40成功1 Red。補正済みテストの受入れ待ち。実装・削除なし。

2026-12-22 LISS-0606 [R7 Phase 1 Red受入れ](../collaboration/reviews/2026-12-22-liss-0606-history-r7-phase1-rereview.md)。人間がR1・R2補正済みテストと再レビュー結果を承認。3 SHA一致。Phase 2 Greenの補助2ファイル実装は承認待ち。削除・配送なし。

2026-12-22 LISS-0606 [R7 Phase 2 Green](../collaboration/reviews/2026-12-22-liss-0606-history-r7-phase2-green.md)。人間承認の補助2件を実装。重点353、全体4042、仕様161、複製sanity14成功。5構成各30成功。ローカルコミットと実SHA検証の承認待ち。旧8件保持。

2026-12-22 LISS-0606 [R7 Phase 3レビュー](../collaboration/reviews/2026-12-22-liss-0606-history-r7-phase3-absence-review.md)。承認済みコミットb0dbe3c8で通常4042成功、全9構成36378成功。仕様・sanityも成功。予行指定なしではC06が各旧パスの現物を要求。旧8件を保持。R7最終検証は下記のとおり承認済み。

2026-12-22 LISS-0606 R7。人間が最終検証とレビュー記録コミットを承認。親 b0dbe3c8 の全9構成のJUnit再照合結果は一致。記録コミット後にそのSHAで全blockingを再検証する。結果のローカル一時保存先は /private/tmp/r7final.gCExTFHq 。旧8件の削除・配送は対象外。

2026-12-22 LISS-0606 [R7最終レビュー受入れ](../collaboration/reviews/2026-12-22-liss-0606-history-r7-phase3-absence-review.md)。人間が72475facの最終結果を受入れ。全4042件、仕様161件、sanity 14項目、5構成の重点150件が成功。旧8件保持。通常検査の移行設計は範囲承認待ち。削除・配送は未承認。

2026-12-22 LISS-0606 [R8通常検査の移行設計](../collaboration/reviews/2026-12-22-liss-0606-history-r8-phase0.md)。人間承認の範囲は調査・Phase 0設計開始。72475facの検査経路を静的確認。同日、人間がR8-01–11と既存4ファイルを上限とする修正方針をPhase 0で受入れ。Phase 1 Red実行は別途承認待ち。廃止宣言の実配置・その後、人間が旧8件の一括削除と宣言の同時配置を承認。

2026-12-22 LISS-0606 [R8 Phase 1 Red実行記録](../collaboration/reviews/2026-12-22-liss-0606-history-r8-phase1-red.md)。人間の実行承認に基づき既存テスト2ファイルを変更。既存95成功、新規5成功・37失敗（うち8件は前段停止）。隔離廃止後の既存49件で準備エラー2件あり。テストレビュー実施承認待ち。実装・削除なし。

2026-12-22 LISS-0606 [R8 Redテストレビュー](../collaboration/reviews/2026-12-22-liss-0606-history-r8-phase1-review.md)。受入れ保留。R1–R3のテスト1ファイル補正・再実行・再レビュー承認待ち。

2026-12-22 LISS-0606 [R8 R1–R3補正・再レビュー](../collaboration/reviews/2026-12-22-liss-0606-history-r8-phase1-r1-r3-review.md)。承認対象の履歴テスト1件を補正。既存95成功、R8は8成功・判定差31・前段停止11。申告付き履歴対照3成功。人間のRed受入れ待ち。実装・削除なし。

2026-12-22 LISS-0606 [R8 R1–R3補正済みRed受入れ](../collaboration/reviews/2026-12-22-liss-0606-history-r8-phase1-r1-r3-review.md)。人間が承認。テスト2件のSHA-256一致を再確認。Phase 2補助2ファイルの実装・全blocking検証承認待ち。削除は別判断。

2026-12-22 LISS-0606 [R8 Phase 2 Green](../collaboration/reviews/2026-12-22-liss-0606-history-r8-phase2-green.md)。承認済み補助2件を実装。廃止前・隔離廃止後とも4092成功、仕様161成功、隔離sanity 14成功。旧8件維持。ローカルコミット・実SHA再検証承認待ち。

2026-12-22 LISS-0606 R8。人間がローカルコミットと実SHAでの全blocking再検証を承認。廃止後の通常構成は隔離複製でのみ検証。旧8件は保持し、Phase 3と配送は別判断。

2026-12-23 LISS-0606 [R8 Phase 3と全9構成の予行](../collaboration/reviews/2026-12-23-liss-0606-history-r8-phase3-absence-review.md)。e492f762で廃止前・正規宣言後の実SHA検証成功。申告付き9構成は各4092成功、仕様161・sanity 14成功。外部利用不明、旧8件保持。最終検証承認待ち。

2026-12-23 LISS-0606 R8。人間が最終検証とレビュー記録のコミットを承認。親 e492f762 の申告付き9構成の検証記録を再照合、全36828件成功。文書のみのコミット後、実SHAと隔離廃止後の両構成で全blockingを再実行する。旧8件は保持。ローカル一時証跡 /private/tmp/r8final.QWqSccPz 。

2026-12-23 LISS-0606 [R8最終レビュー受入れ](../collaboration/reviews/2026-12-23-liss-0606-history-r8-phase3-absence-review.md)。人間が c3f53519 の最終結果を受入れ。実SHA・隔離廃止後とも全4092件、仕様161件、sanity 14件成功。外部利用不明。旧8件を保持し、削除判断待ち。

2026-12-23 LISS-0606 C08・R8-11。人間が旧8件すべての物理削除、docs/testing/legacy-retirement.toml の同時配置、全blocking再検証を承認。親 c3f53519 で検証済みの隔離子 0dfb7d34 と同じ8削除・1追加を適用。旧名の外部importと旧pickleの復元は保証対象外。切戻しは同じ8件を親から復元して宣言を同時に撤回し、全件再検証する。実SHAの検証証跡は /private/tmp/liss0606-retire.m8F5hcvV 。外部配送は未承認。
