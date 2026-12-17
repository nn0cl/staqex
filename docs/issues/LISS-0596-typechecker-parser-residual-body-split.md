# LISS-0596: TypeChecker / Parser 残存本体の責務分割

## Metadata

- Local issue ID: LISS-0596
- Status: Operator helper batch verified on working tree
- Phase: Final verification on working tree
- Type/priority: behavior-preserving responsibility split / P1
- Initial/current planning size: XL / XL
- Parent: [WP-0176](../work-plans/WP-0176-responsibility-split-batch-program.md)
- Specification: [TypeChecker / Parser residual body split](../specs/typechecker-parser-residual-body-split.md)
- Current phase request: [TypeChecker operator helper scope amendment](../collaboration/reviews/2026-12-14-liss-0596-typechecker-operator-scope-request.md)
- Owner: Codex host / Adjudicator
- Branch: `codex/liss-0596-residual-bodies` from merged main `d79fd9cf7eaaf705c5d97d76c2ec1a34657d10d4`
- Depends on: WP-0175 accepted inventory; LISS-0546/0547/0590/0591 delivered contracts; merged main base `d79fd9cf7eaaf705c5d97d76c2ec1a34657d10d4`
- Blocks: none yet

### Current phase state — 2026-12-14 class-body batch

The class-body batch's Phase 2 and Phase 3 reviews are accepted under the
task-local refactor grant. Focused LISS-0596 is 118/118; spec verification is
161/161. The C15 correction restored declared function and class-method body
checks before main checking. Phase 3 also reduced `parser.py` from 362 to 246
physical lines by collapsing vacated blank runs without changing its AST. The
cohesive `parser_unit.py` is 281 lines and `typecheck.py` is 298. The Active-Red
exclusion is retired; all-blocking without exclusions passed 3,746/3,746 after
the whitespace cleanup. See the [Phase 2/3 review](../collaboration/reviews/2026-12-14-liss-0596-class-body-phase2-result-review-summary.md).
This LISS remains open for the next responsibility batch.

Final verification used dirty worktree HEAD
`7a8a38c5802e7356f85119e3eca194802e3bfef0`; `parser.py` SHA-256 is
`995770db6ffee106292913ed3a71881e78802ca2badba4c68d33ddc553369230`.
Commit-SHA verification remains pending because the branch is uncommitted.

The next measured source candidate is
`compiler/staqex/typechecking/operators.py` at 514 lines. It contains the
284-line `_legacy_check_operator` walker plus a distinct set of QFT, operator
algebra, coefficient, and second-quantized validation helpers. Historical
LISS-0590/0591/0596 guards pin this module's exact source and ownership, and
tests observe its `_operator_index_type` module-global seam. A new bounded
scope amendment is required before any new production path is added.

The 53-body owner-split batch reached final verification on dirty worktree HEAD
`7a8a38c5802e7356f85119e3eca194802e3bfef0`; its results are in the
[final-verification summary](../collaboration/reviews/2026-12-14-liss-0596-owner-splits-final-verification-summary.md).
The Adjudicator then approved Phase 0 design for the next Parser/TypeChecker
class-body batch. The design inventories 112 Parser forwarding methods, the
246-line `Parser.parse` coordinator, 83 TypeChecker forwarding methods, and the
582-line `TypeChecker.check_unit` coordinator. Candidate owner modules,
consumer probes, compatibility invariants and proposed acceptance clauses are
in the [Phase 0 design](../collaboration/reviews/2026-12-14-liss-0596-class-body-split-phase0-design.md).
The Phase 0 design was accepted by AI after same-context review, and the
Adjudicator approved the exact 16-path production extension. AI-delegated
Phase 1 Red was reviewed and accepted; Phase 2 implementation is now approved
by AI under the task-local grant for the exact 16 added paths and existing
facades. See the
[Phase 0 Review Summary](../collaboration/reviews/2026-12-14-liss-0596-class-body-split-phase0-review-summary.md)
and [Phase 1 Review Summary](../collaboration/reviews/2026-12-14-liss-0596-class-body-phase1-red-review-summary.md),
[Phase 1 execution record](../collaboration/reviews/2026-12-14-liss-0596-class-body-phase1-red-execution.md),
and [Phase 2 implementation decision](../collaboration/reviews/2026-12-14-liss-0596-class-body-phase2-implementation-decision.md).

### Current phase state — 2026-12-13

Phase 2 Green was accepted after final CI-equivalent verification on dirty
worktree HEAD `7a8a38c5802e7356f85119e3eca194802e3bfef0`: focused LISS-0596
109/109, LISS-0584 boundary 6/6, affected carrier nodes 6/6, inherited
LISS-0590–0594 cohort 807/807, spec 161/161, and root all-blocking 3,628/3,628.
Lifecycle, invisible Unicode, compileall, and diff checks passed. Environment:
Darwin 27.2.0 arm64, CPython 3.12.6, pytest 9.0.3. Same-context review
delegated Phase 3 disposition review within the exact 17 production paths; no
new path or test/contract change is authorized. The Phase 3 disposition review
found the exact production inventory exhausted while distinct cohesive modules
remain above the size goal. Continuing the source split requires the human scope
amendment in [the request](../collaboration/reviews/2026-12-13-liss-0596-next-batch-scope-amendment-request.md).
No source edits were made in Phase 3. The user approved the eight exact
additional owner paths on 2026-12-14. The AI accepted their Phase 0 design after
same-context review on 2026-12-14; see
[Phase 0 Review Summary](../collaboration/reviews/2026-12-14-liss-0596-owner-splits-phase0-review-summary.md).
Phase 1 Red, including the reviewed duplicate-owner correction, was accepted
under the task-local grant on 2026-12-14. Focused Red is 109 pass plus four
expected structural Reds; inherited LISS-0590–0594 is 807/807; adjacent
LISS-0584/0585/0587/0588/0589 is 317/317. The correction request/review and
accepted results are linked in the
[Phase 1 Review Summary](../collaboration/reviews/2026-12-14-liss-0596-owner-splits-phase1-execution-review-summary.md).
Phase 2 implementation has not started.
Phase 2 evidence remains provisional until commit-SHA verification.

The earlier inherited command
`python3.12 -m pytest tests/test_liss_059[0-4]*.py -q` reported 746 passed and
61 failed on dirty worktree HEAD `91f0f7a1268536095ec6f15130004f36201d7709`.
The Adjudicator accepted the bounded inherited-consumer Phase 0 amendment by
replying `続けて` on 2026-12-13. The AI then approved a test/support-only
Phase 1 correction under the LISS-0596 grant. Its exact 15 test/support paths
and five lifecycle paths are pinned in the
[Phase 1 execution request](../collaboration/reviews/2026-12-13-liss-0596-inherited-consumer-phase1-execution-request.md).
Same-context review passed; the AI accepted the correction under the active
grant after 109 focused and 807 inherited tests passed, along with spec and
lifecycle checks. This accepts test/support changes only. The AI-delegated
Phase 2 renewal was approved on 2026-12-13 for exactly the original 17
production paths. Root verification then found three LISS-0584 boundary
projection failures. The Phase 1 correction updated only authorized support
paths and was accepted on 2026-12-13 (LISS-0584 6/6, focused 109/109,
inherited 807/807, spec 161/161, lifecycle passed). The AI renewed Phase 2
for the exact 17 production paths. The final root all-blocking run passed
3,628/3,628, after which Phase 2 was accepted and Phase 3 review began.

### Current phase state — 2026-12-12

The Phase 2 implementation candidate is present only in the accepted 17
production paths. CPython 3.12.6 focused verification found 90 passes and 12
C08/C09 failures in post-shape test-harness setup and comment-only negative
controls; 87 non-C08/C09 tests pass. The exact owner/hash/shared-symbol checks,
facade import smoke, syntax check, and diff check pass. Per the refactor
autonomy stop rule, no further Phase 2 edits or broad verification will occur
until the human accepts the [Phase 0 test-harness scope amendment](../collaboration/reviews/2026-12-12-liss-0596-post-shape-harness-phase0-amendment.md).
If accepted, Phase 1 Red correction, review/acceptance, and Phase 2 renewal
remain separate recorded gates. Candidate evidence and review are in the
[Phase 0 Review Summary](../collaboration/reviews/2026-12-12-liss-0596-post-shape-harness-phase0-review-summary.md).

## Summary

Complete the responsibility movement already represented by `typechecking/`
and `parsing/`, where many modules currently delegate to full `_legacy_*`
bodies that remain in `typecheck.py` and `parser.py`. Include the exact
compatibility projections needed by inherited LISS-0590–0593 guards in the
same work unit. Preserve public facades, private hooks that have observed
consumers, state ownership, diagnostics, ordering and behavior.

This uses one Issue/spec for both source owners and their dependent guard
composition. The proposed aggregate is 8,000 facade lines and 6,365 AST spans
of residual private method definitions; the latter already excludes the
accepted operator algorithm. The goal is lower cognitive load through clear
responsibility boundaries and an approximate 300-physical-line target per
source file. Total project line count need not decrease.

## Scope and decisions

- Scope/design authorization: user approved a consolidated parent plan and
  requested a lightweight model recommendation on 2026-12-04.
- Phase 0 acceptance: received 2026-12-04. The reply `続けて` followed the
  unique Phase 0 acceptance request; only the Phase 0 scope is accepted.
- Implementation allowed: yes, the exact 17 production paths in the accepted Phase 2 renewal only. Phase 2 result review, Phase 3, final verification, and delivery remain separate.
- Phase 1 Red execution: approved 2026-12-04 for the amended 16-carrier path set.
- Phase 1 Red accepted 2026-12-04 for test SHA `aa7991fe66257b3f42ad9bc6608ef550b57c44a6922fea80bfaf5bc774bf83ff`.
- Relative-import Phase 0 amendment accepted 2026-12-04. Its Phase 1 Red
  artifact (test SHA
  `132fe28a6bd6cddf0a89aedeacb002311cb20b540108b5780d69e10b5efd72a1`, support
  SHA `90d2fc120e0f936490f0032813214b4d10fde2ecb30d5950e5cecf7c1c7d988a`, and
  baseline SHA
  `b9c2851fe4e20a00493775e940940fabefc855823fd2d19962a6555008f5dcad`) was
  accepted 2026-12-04 and later superseded by the hash-oracle correction
  accepted 2026-12-07.
- Phase 2 implementation was approved 2026-12-04, then paused before source
  edits after the relative-import AST conflict, then reapproved after corrected
  Phase 1 acceptance. Its first implementation attempt exposed that the 195
  baseline method AST hashes do not match the immutable source snapshots. The
  production attempt was reverted. The bounded Phase 1 hash-oracle correction
  was approved, executed, reviewed, and accepted on 2026-12-07. Its corrected
  hashes match all 195 immutable-source method ASTs; production remains unchanged.
- Proposed model: GPT-6 Luna at medium reasoning; raise to high only on a
  specific unresolved boundary. GPT-6.2 Sol/Astra remain conditional
  escalation proposals; routing file is not changed.

## Refactor-autonomy grant (2026-12-11)

- The Adjudicator authorized adoption of the latest `llm-project-template`
  refactor-only policy and delegated phase decisions for this behavior-
  preserving responsibility split so LISS-0596 can proceed to completion
  without repeated human approval gates.
- Grant boundary: this Issue only, on
  `codex/liss-0596-residual-bodies`; expires when this Issue is completed,
  closed, or invalidated.
- Internal design discretion: the AI may revise responsibility ownership,
  split/combine modules, and move private interfaces within the 17 Phase 2
  production paths without separate human approval for each boundary change.
  On 2026-12-14, the user approved Phase 0 design for these eight additional
  exact paths: `parsing/dirac.py`, `parsing/evolution.py`,
  `parsing/operator_domains.py`, `parsing/scientific_workflow.py`,
  `parsing/type_references.py`, `typechecking/array_bindings.py`,
  `typechecking/operator_domains.py`, and `typechecking/units.py`. Phase 0
  acceptance will extend the implementation inventory to exactly 25 paths.
  Structural oracle changes require an AI-reviewed Phase 0/1
  correction that preserves behavioral and consumer coverage. The production
  path set, public compatibility, behavior, and dependency direction remain
  fixed; adding a path or changing those invariants returns to the Adjudicator.
- Production paths: Phase 2 used exactly 17 mutable paths. Eight additional
  exact paths have user-approved Phase 0 design scope; implementation remains
  unauthorized until the design is accepted and Phase 1 is reviewed/accepted.
  The combined production inventory is exactly 25; no other compiler paths are
  included.
- Goal: about 300 physical lines per source file as a review target, counting
  implementation behind facades. Record cohesive exceptions; split smaller
  files when distinct responsibilities can be separated without needless
  indirection. Total line count may remain unchanged.
- Consumers and verification: public and private TypeChecker/Parser consumers,
  inherited LISS-0590–0594 guard readers, copied-root projections, entrypoint
  smoke, adjacent regression, spec/lifecycle checks, and the full blocking
  suite.
- Exclusions: changes to observable behavior, output, errors, ordering,
  compatibility or public APIs; WP-0175 defects; unrelated dirty LISS-0593/0594
  work; weakening/removing tests or verification; architecture/technology
  choices; and commit, push, PR, CI delivery or merge.
- Delegation: the AI may review and record in-scope Phase 1, Phase 2, Phase 3,
  and final-verification decisions as **AI-delegated approvals**, with evidence,
  review findings, dispositions, and next phase recorded here, in WP-0176, and
  in the representative trace. Phases and required reviews remain; decisions
  are grouped by the existing LISS correction/phase artifacts.
- Stop and return to the Adjudicator before any out-of-scope edit if behavior
  or an external contract may change, a test/control must weaken, required
  consumers are unknown, a failure is unexplained, or the accepted path set
  must expand. The grant does not authorize delivery or a new architecture
  decision.
- The existing dirty LISS-0593/0594 carrier bytes are protected inputs. Only
  the exact additive projections listed in the accepted inherited-reader
  Phase 1 request may touch those paths; unrelated existing changes remain
  untouched.

### AI-delegated decisions

- **2026-12-14 — class-body Phase 0 design scope approved by Adjudicator.**
  Approval is limited to inventorying and designing the next Parser/TypeChecker
  residual-class-body batch. It does not authorize test edits, implementation,
  or delivery. Design artifact:
  [class-body Phase 0 design](../collaboration/reviews/2026-12-14-liss-0596-class-body-split-phase0-design.md).

- **2026-12-14 — additional-owner Phase 0 accepted.** Same-context review
  confirmed 54 unique owner candidates and their baseline AST hashes, the exact
  eight added paths (25 total), actual production and guard consumers, and
  bounded compatibility invariants. Lifecycle, spec inventory, and diff checks
  passed; tests were not run in design. See the
  [Phase 0 Review Summary](../collaboration/reviews/2026-12-14-liss-0596-owner-splits-phase0-review-summary.md).

- **2026-12-11 — C05/C10 Phase 1 correction accepted.** The AI reviewed the
  accepted Phase 0 amendment, added exactly three positive and three negative
  alias controls, and confirmed the nine declared Red cases were preserved.
  Focused Red was 67 passed + 9 expected failures; inherited cohort 807/807,
  root 3,628/3,628, spec 161/161, lifecycle/document checks and skill mirror
  passed on dirty HEAD `91f0f7a1268536095ec6f15130004f36201d7709`. Details:
  [Review Summary](../collaboration/reviews/2026-12-11-liss-0596-c05-alias-oracle-phase1-review-summary.md).
- **2026-12-11 — inherited-reader Phase 1 execution approved.** The AI reviewed
  the accepted Phase 0 design and bounded request under this grant. Scope is
  limited to its listed test/support/fixture paths, including the exact
  additive projections over four pre-existing dirty carriers. Product source
  is excluded. Same-context review and AI-delegated acceptance remain
  required.
- **2026-12-11 — C05/C10 Phase 1 execution approved.** The AI reviewed the
  accepted Phase 0 amendment, the exact correction request and its same-context
  Review Summary; confirmed the recorded pre-edit SHA-256 values; and approved
  only the listed alias-oracle/test and phase-record correction. Product
  implementation was excluded from that decision.
- **2026-12-11 — inherited-reader Phase 1 accepted.** Same-context review
  corrected the C08 pass/Red classification, closed the invalid-successor
  fallback, and added actual-reader controls for missing owners, extra paths,
  facade signatures, and owner bodies. Final evidence: focused 73 passed plus
  seven expected Reds; inherited cohort 807/807; root blocking 3,628/3,628;
  spec 161/161; lifecycle and `git diff --check` passed at dirty HEAD
  `91f0f7a1268536095ec6f15130004f36201d7709`. See the
  [Phase 1 Review Summary](../collaboration/reviews/2026-12-11-liss-0596-inherited-reader-phase1-review-summary.md).
- **2026-12-11 — Phase 2 Green implementation approved by the AI under the
  grant.** The original Phase 2 approval's 17 production paths remain the only
  allowed paths. Same-context renewal review pinned the accepted Phase 1
  artifact hashes; tests, fixtures, manifests, guards and WP-0175 work remain
  excluded. See the
  [Phase 2 Review Summary](../collaboration/reviews/2026-12-11-liss-0596-phase2-implementation-review-summary.md).
- **2026-12-11 — shared-symbol Phase 1 correction execution approved by the AI
  under the grant.** The accepted Phase 0 inventory already assigns `Ty`,
  `ParseError`, and named shared helpers/constants to existing context/family
  owners. The prior facade projection incorrectly froze these declarations at
  their original locations. The correction changes only Phase 1 test/support
  paths, requires exact AST ownership and same-object facade re-exports,
  preserves facade-qualified class metadata, and extends copied-root
  predecessor validation. No production implementation is authorized by this
  correction. See the
  [correction request](../collaboration/reviews/2026-12-11-liss-0596-shared-symbol-phase1-correction-request.md).
- **2026-12-11 — shared-symbol Phase 1 correction accepted by the AI under the
  grant.** Same-context review accepted the exact-owner and facade-re-export
  oracle after 77 pass / 10 named expected Reds; inherited consumers 807/807;
  all-blocking suite 3,628/3,628; spec 161/161; lifecycle and diff checks
  passed. No product source changed. See the
  [Phase 1 correction Review Summary](../collaboration/reviews/2026-12-11-liss-0596-shared-symbol-phase1-correction-review-summary.md).
- **2026-12-11 — renewed Phase 2 Green implementation approved by the AI under
  the grant.** The accepted shared-symbol Phase 1 test/support hashes and the
  exact 17 production paths were reviewed. Product edits may proceed only
  within that path set; Phase 2 result review, Phase 3, final verification,
  and delivery remain separate. See the
  [Phase 2 renewal Review Summary](../collaboration/reviews/2026-12-11-liss-0596-shared-symbol-phase2-renewal-review-summary.md).
- **2026-12-11 — Phase 2 paused before product edits.** Same-context review
  found that ADR 0229 requires one post-class Parser constructor registration
  call, while the accepted Phase 1 facade oracle permits only imports and
  otherwise freezes module-level statements. No production source was changed.
  A bounded Phase 0/test-scope amendment is requested; implementation remains
  paused pending human disposition.
- **2026-12-11 — Phase 0 constructor-registration amendment accepted by the
  Adjudicator.** The accepted design permits one exact post-class registration
  call and requires strict positive/negative shape controls. This did not
  authorize Phase 1 execution or product implementation.
- **2026-12-11 — Phase 1 Red correction execution approved by the AI under the
  grant.** Scope is limited to the test and support paths named in the
  [execution record](../collaboration/reviews/2026-12-11-liss-0596-parser-registration-phase1-execution.md).
  Product implementation remains paused.
- **2026-12-11 — Parser registration Phase 1 Red correction accepted by the AI
  under the grant.** Focused LISS-0596 was 82 pass / 10 expected Red; inherited
  807/807; all-blocking 3,628/3,628; spec 161/161; lifecycle and syntax checks
  passed. The existing C05 IDs now pin the exact post-class registration and
  copied-root projection. No product source changed. See the
  [Phase 1 Review Summary](../collaboration/reviews/2026-12-11-liss-0596-parser-registration-phase1-review-summary.md).
- **2026-12-11 — renewed Phase 2 Green implementation approved by the AI under
  the grant.** The accepted Parser-registration Phase 1 hashes, exact 17-path
  production boundary, shared-owner compatibility contract, and constructor
  port requirement were reviewed. See the
  [Phase 2 Review Summary](../collaboration/reviews/2026-12-11-liss-0596-parser-registration-phase2-review-summary.md).
- Next: implement the accepted method and shared-symbol moves within the
  approved 17 production paths, preserving all accepted contracts.
- **2026-12-11 — Phase 2 paused before product edits.** The accepted owner map
  moves `_call_op_name` into `typechecking/calls.py`, where preserving its
  `compiler.staqex.ast_nodes` import target requires one relative-level
  increase. The Phase 1 shared-symbol oracle currently requires exact AST
  equality for this helper. No production source changed. A bounded Phase 0
  test-contract amendment is requested before implementation resumes.
- Next: obtain a human decision on the exact `_call_op_name` import
  normalization, then execute Phase 1 correction and renew Phase 2.
- **2026-12-11 — Phase 0 shared-helper import amendment accepted by the
  Adjudicator.** Only `_call_op_name` may normalize its moved relative import
  level after verifying identical resolved target, import names, aliases, and
  order. This does not authorize production implementation.
- **2026-12-11 — Phase 1 Red execution approved by the AI under the grant.**
  Scope is limited to the test/support paths in the
  [execution record](../collaboration/reviews/2026-12-11-liss-0596-shared-helper-import-phase1-execution.md).
  Product source remains frozen.

## Initial observations

- `typecheck.py`: 4,416 lines, 86 direct `TypeChecker` methods. Existing
  `typechecking` package has 452 lines; the accepted operator body occupies
  `operators.py`, while several other family entrypoints still delegate back
  to the facade's `_legacy_*` bodies.
- `parser.py`: 3,584 lines, 125 direct `Parser` methods. Existing `parsing`
  package has 301 lines; the accepted operator-primary body is in
  `operators.py`, while several other family modules still delegate to
  `_legacy_*` bodies in the facade.
- Production consumers: `pipeline_legacy.py` and `hir_legacy.py` use
  TypeChecker; `access.py`, `modules.py`, and `pipeline_legacy.py` use Parser.
- Four historical guard support modules (`liss_0590` through `liss_0593`)
  compose predecessor source evidence; their dependent copy/ownership tests
  must be included in the closed Phase 1 inventory.
- The amended Phase 1 existing-carrier union is 16 files: 12 paths present in
  predecessor `carriers` maps, the 3 exact later follow-on inventory files,
  and the LISS-0591 closed inventory consumer. Existing LISS-0590–0593 fixture evidence remains
  immutable.
- Proposed Phase 2 source paths are limited to the two facades, existing
  family packages, and two named TypeChecker modules (`calls.py`,
  `statements.py`); any expansion requires a scope amendment.
- The known TypeChecker and Parser missing-callback bugs owned by WP-0175 are
  explicitly excluded from this structural work.

## AI planning record — AIP-0596-001

- Status: proposed; created 2026-12-04.
- Planning size: XL; cross-module body ownership, 4 historical guard layers,
  direct/private consumers and complete blocking verification.
- Model route: GPT-6 Luna medium by user preference; deterministic tools for
  line counts, AST ownership, imports, guard shape and tests; same-context
  review per current `runtime-routing.toml`.
- Displayed authoring model/effort: not exposed reliably in repository evidence.
- Token estimate/metric: N/A; no calibrated estimator or stable attributed
  usage available.
- Confidence: high for current line/method counts and discovered static
  references; medium for batch cohesion until dynamic/copy consumers complete
  the accepted inventory.
- Revises/superseded by: none.

## Phase gates and current next action

1. Complete and accept the cited Phase 0 specification and exact combined
   boundary.
2. Obtain separate Phase 1 Red execution approval for the accepted named test
   and guard cohort.
3. Review and accept Red before separate Phase 2 implementation approval.
4. Complete Phase 3 refactor/review and final verification through their own
   gates.

The Adjudicator accepted the bounded [Phase 0 post-split source-shape
amendment](../collaboration/reviews/2026-12-07-liss-0596-phase0-post-split-shape-amendment.md)
on 2026-12-09 and approved the Phase 1 correction execution. The reviewed
correction was accepted on 2026-12-10; see its
[review and verification record](../collaboration/reviews/2026-12-09-liss-0596-c05-post-split-phase1-request.md).
The Parser constructor-port boundary was accepted in [ADR 0229](../architecture/adr/0229-parser-nested-constructor-port.md)
on 2026-12-10. It names `register_parser_constructor` and
`create_nested_parser`, with the facade as the only class owner and exact AST
preservation for the two nested-Parser methods. The Phase 1 Red correction was
accepted and committed on 2026-12-10. The user approved Phase 2 implementation
on 2026-12-10 for the exact production path set in
[the renewed Phase 2 packet](../collaboration/reviews/2026-12-04-liss-0596-phase2-renewal-request.md).
Focused implementation checks passed, but inherited/root compatibility checks
showed that the closed production path set cannot satisfy predecessor readers.
The attempted production edits were returned to baseline with the user's
approval. The user approved Phase 0 investigation only; test and production
edits are not authorized in this phase.
The constructor-port Phase 1 Red correction was accepted on 2026-12-10 and
committed as `88909b2907ba6d4fe9eba3ea44ca88cb26069595`. Accepted artifact
SHA-256 values: test `029a0abad58e781262057578d8af15f4956308e7a76ea6ed99cb2a993b3f6037`,
support `4839466b06b38371f97ec36e62315794c5b03cef2da806154f8a0fbad97e49cb`.
Focused verification has the declared C03/C05 Red cases only; 457 inherited
consumer tests, 3,628 root blocking tests and all 161 spec checks pass. These
runs used HEAD `88909b2907ba6d4fe9eba3ea44ca88cb26069595` with the accepted
evidence fixtures untracked, so they are not clean-tree commit-SHA evidence.
Lifecycle passed. Staging the pinned `source-parser.txt` exposed three
trailing-whitespace lines under generic `git diff --check`; the fixture's
accepted source SHA requires those bytes to remain exact, so they were
retained.
current next action is the separate Phase 2 implementation approval request
in [the renewed Phase 2 packet](../collaboration/reviews/2026-12-04-liss-0596-phase2-renewal-request.md).
No product implementation is authorized before that approval.

The inherited-reader Phase 1 Red extension was reviewed and accepted by the
Adjudicator on 2026-12-10, including the disclosed limitation that the
pre-existing dirty carrier test file could not be reconstructed byte-for-byte
from its recorded starting SHA. Review evidence is in
[the Phase 1 carrier Review Summary](../collaboration/reviews/2026-12-10-liss-0596-phase1-carrier-test-review-summary.md).
Focused results were 61 passed plus the nine declared C03/C05/C07/C08/C10 Red
failures; inherited consumers were 429/429, root blocking 3,628/3,628, spec
verification 161/161, lifecycle passed, and `git diff --check` passed on dirty
HEAD `91f0f7a1268536095ec6f15130004f36201d7709`. Phase 2 implementation remains
unauthorized until a separate renewed approval is received.


2026-12-14 owner-split add-on: Phase 1 is accepted. The AI approved Phase 2 under the task-local refactor-autonomy grant for the exact 17-path write set in [the review summary](../collaboration/reviews/2026-12-14-liss-0596-owner-splits-phase2-implementation-review-summary.md). No delivery operation is authorized.


2026-12-14 53-body owner-split result: Phase 2 Green is accepted after the same-context review and the 3,628/3,628 all-blocking run. Phase 3 is limited to unused-import cleanup in the eight new owner modules. The review also records the next source-budget priorities: the TypeChecker facade/operator owner; see [Phase 2 result review](../collaboration/reviews/2026-12-14-liss-0596-owner-splits-phase2-result-review-summary.md).


2026-12-14 Phase 3: the new owner imports are minimized; focused, consumer, adjacent, spec, and all-blocking checks pass. Residual >300-line files remain explicitly queued for the next scope batch. [Phase 3 review](../collaboration/reviews/2026-12-14-liss-0596-owner-splits-phase3-review-summary.md).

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
