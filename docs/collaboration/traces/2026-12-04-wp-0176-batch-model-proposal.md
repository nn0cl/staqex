# WP-0176 batch and model proposal trace

## 2026-12-14 — class-body Phase 2/3 review

- Same-context review accepted Phase 2 Green and Phase 3 disposition for the
  approved 16 added owner paths and existing facades. The C15 regression
  restored declared function and class-method body checks before main checking.
- Focused LISS-0596: 118/118; spec: 161/161. Active-Red was retired and its
  lifecycle exclusion count is zero. Final no-exclusion root verification
  passed 3,746/3,746 in 1,599.44s on dirty HEAD
  `7a8a38c5802e7356f85119e3eca194802e3bfef0`; commit-SHA verification remains
  pending.
- Review summary:
  [Phase 2/3 result](../reviews/2026-12-14-liss-0596-class-body-phase2-result-review-summary.md).
- `parser.py` is now 246 physical lines; `typecheck.py` is 298. The next
  candidate is `typechecking/operators.py` at 514 lines, but its new owner path
  needs a human-approved scope amendment before design. No delivery operation
  is authorized.

## 2026-12-14 — next Parser/TypeChecker class-body batch

- Adjudicator approved Phase 0 design scope, then approved the exact 16
  production paths in the scope amendment. The AI separately approved Phase 1
  Red under the task-local grant; no implementation, commit, or delivery
  permission is inferred.
- Current branch: `codex/liss-0596-residual-bodies`; design baseline is dirty
  HEAD `7a8a38c5802e7356f85119e3eca194802e3bfef0`.
- Inspected: `parser.py`, `typecheck.py`, existing parser/typechecking owner
  modules, LISS-0546/0547/0590–0594/0596 consumer tests and guard layers,
  refactor-autonomy policy, source-quality and verification policy, runtime
  routing, and process lessons.
- Findings: Parser has 112 forwarding methods (349 lines) and a 246-line
  `parse` coordinator; TypeChecker has 83 forwarding methods and a 582-line
  `check_unit` coordinator. Public instance state can remain singular, but
  method ownership changes require explicit reflection, descriptor, override,
  module-global and pickle probes.
- Design artifact:
  [LISS-0596 class-body Phase 0 design](../reviews/2026-12-14-liss-0596-class-body-split-phase0-design.md).
- Same-context review accepted Phase 0 design. Test/support/fixture edits for
  Phase 1 Red are in progress; production code remains prohibited.

## 2026-12-14 — class-body Phase 1 accepted; Phase 2 delegated approval

- Phase 1 Red was reviewed and accepted by AI under the LISS-0596 task-local
  refactor grant. Review isolation is `same_context`, weaker than
  `separate_context`; the review packet and limitations are linked in the
  [Phase 1 Review Summary](../reviews/2026-12-14-liss-0596-class-body-phase1-red-review-summary.md).
- The test oracle now models two separate layers: the pre-existing global
  function implementation owner and the new class-mixin descriptor owner.
  Immutable facade snapshots and AST hashes use CPython 3.12.6. R02/C08
  synthetic/copy projection is 3/3; focused Phase 1 is 115 pass plus the one
  expected C09 Red; inherited LISS-0593 guard/consumer tests are 339/339;
  spec verification is 161/161. Active-Red lifecycle, compilation and diff
  checks pass. Results are dirty-worktree evidence, not commit-SHA evidence.
- Process lessons applied: separate the implementation and descriptor owner
  maps, pin interpreter-versioned AST hashes under the repository runtime,
  preserve historical copied-root consumers, and synchronize phase records.
- AI-delegated Phase 2 Green / implementation is approved for the exact 16
  human-approved production paths and existing Parser/TypeChecker facades.
  Accepted Phase 1 tests and fixtures are frozen. The full blocking suite,
  actual consumer tests, adjacent regression and spec/lifecycle checks are
  declared in the [Phase 2 decision](../reviews/2026-12-14-liss-0596-class-body-phase2-implementation-decision.md).
- No test or product implementation has yet been changed after Phase 1
  acceptance. Commit, push, PR, CI dispatch and merge remain unauthorized.

## Request

- Date: 2026-12-04
- User request: proceed with a consolidated responsibility-splitting plan and
  propose a model that supports the largest efficient safe work scope.
- Current phase: Phase 0 planning/design
- Canonical work plan: [WP-0176](../../work-plans/WP-0176-responsibility-split-batch-program.md)
- Starting checkout: `c85526420b341e5aca04984c095118e3677d8774`

## Context ledger

- Included: current source line-count snapshot; WP-0175 candidate order;
  project conventions; quickstart; session/resume rules; source-code-quality;
  current process lessons; runtime-routing and capability matrix; approval and
  context-budget policies.
- Omitted: full per-file source bodies, broad test contents, external provider
  pricing, and unverified model benchmark claims.
- Assumptions: available model descriptions in the host tool inventory are the
  current model availability evidence; no quality/cost benchmark is asserted.
- Open decisions: Phase 0 acceptance of the proposed parent batch and explicit
  model selection; exact consumer inventory and acceptance boundaries.

## Routing

- Model/assistant/tool: current host agent for planning; shell/Python for
  deterministic source counts; recommend GPT-6 Luna medium as default,
  GPT-6.2 Sol as conditional escalation, and GPT-6.2 Astra only for unresolved
  architecture/correctness decisions.
- Reason: combined TypeChecker/Parser proposal covers 8,000 current source lines
  and private compatibility consumers; user prefers a lightweight model, so
  bounded context and deterministic checks are preferred, with evidence-based
  escalation for harder decisions.
- Privacy: public repository source only; no secrets or private user data.

## Cost / reasoning control

- Operating path: Architecture Path for approval/batch/model routing design.
- Files read: quickstart, conventions, runtime routing, capability matrix,
  process lessons, source quality, WP-0175, relevant templates/policies.
- Context intentionally omitted: unrelated source owners and full legacy
  implementations pending Phase 0 inventory.
- Deterministic checks used: Python physical line counting; Git branch/status
  inspection; model/routing metadata inspection.
- Escalation reason: work spans multiple module boundaries, extensive private
  consumers, and a proposed model-routing choice.
- Avoided LLM work: deterministic line counting and file inventory.
- Rework caused by AI output: none observed.

## Verification

- Source count: 228 Python files, 52,848 physical lines under
  `compiler/staqex/` at the starting checkout.
- Candidate A/B: `typecheck.py` 4,416 lines; `parser.py` 3,584 lines; total
  8,000 lines.
- `git status`: clean at plan start.
- No tests run; no source or test files changed.

## Next safe action

Adjudicator reviews WP-0176 Phase 0 scope/batch proposal. The user prefers the
current lightweight GPT-6 Luna model; no routing-file pin is proposed. No test
editing or implementation follows without its own gate.

## Phase 0 continuation (2026-12-04)

- Current integration refs: `origin/main` is `ffe71025`; local `HEAD` is
  `c8552642`. The target facades and their internal packages have identical
  bytes on both refs, but the full branch/source delivery differs. Execution
  must refresh from the delivered target base before Red.
- AST inventory: TypeChecker 86 direct methods / 3,433 residual private-method
  span lines; Parser 125 / 2,932. Existing family packages are 452 and 301
  physical lines respectively; most family entrypoints are still short
  forwarders to facade `_legacy_*` bodies.
- Existing accepted operator successors are excluded from repeat movement:
  `typechecking/operators.py` and `parsing/operators.py` already own the
  approved operator algorithms.
- Static production entrypoints: TypeChecker via `pipeline_legacy.py` and
  `hir_legacy.py`; Parser via `access.py`, `modules.py`, and `pipeline_legacy.py`.
- Guard chain reviewed: LISS-0590, 0591, 0592 and 0593 support modules, their
  exact-predecessor fixtures, and dependent copied-root tests. These must be
  treated as part of the same accepted successor-shape work unit; no fixture
  regeneration or broad exception is proposed.
- Known WP-0175 missing-callback records remain out of scope.
- Artifacts created: LISS-0596 issue/spec and Phase 0 review request; no
  source/test/guard/fixture changes and no tests run.
- Current requested decision: accept or comment on the combined Phase 0 scope
  only. Phase 1 Red execution requires a separate approval.

## Phase 0 acceptance (2026-12-04)

- Adjudicator response: `続けて`, following the unique Phase 0 acceptance
  request.
- Recorded decision: Phase 0 scope accepted; no Phase 1 Red execution,
  implementation, commit, push, PR or merge approval is inferred from this
  acceptance.
- Next: reconcile and deliver the already-committed c8552642 source/guard
  baseline; then request Phase 1 Red execution approval for LISS-0596.

## LISS-0596 Phase 1 Red and Phase 2 authorization (2026-12-04)

- Execution base: merged main `d79fd9cf7eaaf705c5d97d76c2ec1a34657d10d4`,
  branch `codex/liss-0596-residual-bodies`.
- Phase 0 was amended and accepted to add the omitted LISS-0591 B08 inventory
  consumer as carrier 16. Phase 1 Red was separately authorized for that
  amended set and accepted after same-context review.
- Phase 1 evidence: Red test SHA
  `aa7991fe66257b3f42ad9bc6608ef550b57c44a6922fea80bfaf5bc774bf83ff`; support
  SHA `fe1dc42261feb928b19937ef369ab646b700ecd93e794d659bd9bf4ea33d017e`;
  carrier 16 original SHA `145c2386dfa04b6b599c8ad15a060ee512df852cf4d121c5fa4ce63c53a9fb27`;
  exact candidate SHA `6994f0f3e70b6a88b5f90b795cb93366dce9eb93693809f85e6cebd256a4a606`.
- Phase 1 outcomes: 14 pass / one intended C03 owner-layout Red; inherited
  focused cohort 511 pass / one intended Red; root CI suite 3,628 pass with
  the registered Red module excluded; spec verification 161/161; lifecycle
  passes. Results are dirty-tree evidence based on the stated base SHA.
- Adjudicator decisions: Phase 1 Red accepted; Phase 2 implementation
  separately approved for the closed production path set in the accepted spec.
- Implementation routing: host (`runtime-routing.toml`); use the user's
  preferred GPT-6 Luna at medium reasoning with deterministic AST and test
  checks. Review isolation is `same_context`; no large-change override is
  enabled. `review-change.py --base d79fd9c` reports zero committed diff and
  marks the dirty worktree unknown, so no numeric change-size claim is made.
- Applied lessons: preserve predecessor inventory results and exact historical
  bytes; keep new path projections separate; pin successor carrier bytes;
  exercise the real live consumer; preserve unique body ownership and public
  state identity.
- Implementation plan: move the 195 manifest bodies to their named existing
  family modules, add the two named TypeChecker modules, keep facade wrappers
  with original signatures and state, move only necessary shared values/helpers
  into already-accepted family/context modules, and retain Parser nested-parser
  construction via explicit dependency wiring if required to preserve the
  exact accepted AST body. Stop if any required path or behavior boundary falls
  outside the accepted spec.
- Next safe action: implement only after the approved Phase 2 gate; do not
  change accepted tests or delivery records during Green.

## Phase 2 implementation boundary (2026-12-04)

- Phase 2 implementation approval was received for the exact production path
  set. No production edits have been made.
- Deterministic AST inspection found nine accepted methods containing
  package-relative imports. Their original package is `compiler.staqex`; after
  movement to family subpackages, unchanged `from .x` statements resolve to a
  different module. C03 currently pins the exact pre-move AST and rejects the
  necessary import-level adjustment.
- Python's `importlib.util.resolve_name` confirmed `.access` resolves to
  `compiler.staqex.access` in the facade and
  `compiler.staqex.typechecking.access` in the family module.
- Paused for architecture direction. Recommended: narrowly correct the Red
  oracle to normalize only relative-import levels while separately asserting
  original resolved targets, then pass the required Phase 1 correction and
  Phase 2 approval gates. Alternative: explicitly approve a family-module
  `__package__` override, with the module-metadata mismatch recorded as an
  architecture exception.
- Decision request: [relative import owner decision](../reviews/2026-12-04-liss-0596-relative-import-owner-decision.md).
- Implementation permission currently does not extend to resolving this new
  architecture conflict. No tests or source modules were edited for it.

## Relative-import Phase 0 amendment accepted (2026-12-04)

- Adjudicator selected Option 1 and accepted the precise Phase 0 amendment:
  normalize only the nine pinned relative-import levels in C03 and assert the
  same resolved module plus exact imported names, aliases, and source order.
- Decision records: [architecture choice](../reviews/2026-12-04-liss-0596-relative-import-owner-decision.md)
  and [Phase 0 amendment](../reviews/2026-12-04-liss-0596-relative-import-phase0-amendment.md).
- No test or production files have been edited for this correction. Phase 1
  Red correction execution requires separate approval. Phase 2 stays paused
  and must be reapproved after corrected Red review and acceptance.
- Next action: present the bounded Phase 1 Red correction request covering
  only `tests/test_liss_0596_residual_body_split_red.py`,
  `tests/liss_0596_guard_support.py`, and
  `tests/fixtures/liss_0596/baseline.json`.

## Relative-import Phase 1 Red correction reviewed (2026-12-04)

- Execution approval was received for the exact three test-only paths named
  above. The baseline now records exact original import level/module/names/
  aliases/order and owner package for the nine affected methods. The C03 helper
  normalizes only the pinned level and verifies the original absolute target.
- Same-context review recommends Adjudicator acceptance; no production code
  changed. Review summary:
  [LISS-0596 relative-import Phase 1 Red review](../reviews/2026-12-04-liss-0596-relative-import-phase1-red-review.md).
- Verification on dirty worktree at base SHA
  `d79fd9cf7eaaf705c5d97d76c2ec1a34657d10d4`, Python 3.12.6 / macOS 27.2
  arm64: focused Red 25 passed / one expected C03 failure; root suite excluding
  the Active-Red file 3,628 passed; spec 161/161; lifecycle and diff checks
  passed. These are not commit-SHA results.
- Adjudicator accepted the corrected Phase 1 Red on 2026-12-04. The Issue,
  WP-0176, and this trace now record that decision. Test evidence and source
  files remain unchanged after acceptance.
- Current gate: renewed Phase 2 implementation approval against the corrected
  Red SHA set. Production edits remain unauthorized until it is granted.

## Phase 2 verification found a baseline hash-oracle defect (2026-12-04)

- The approved Phase 2 attempt moved the manifest bodies, then focused C03
  rejected all 195 candidates. A deterministic comparison showed the
  immutable source snapshot SHA values still match, but zero of the 195
  `method_ast_sha256` entries match `sha256(ast.dump(method,
  include_attributes=False))` computed from those snapshots.
- The implementation attempt was reverted from the execution base; no
  production source edits remain. The focused suite returned to 25 passes and
  one expected C03 missing-owner Red.
- The accepted Phase 1 review had not exercised the hash comparison because
  every owner module was absent. This is an acceptance-oracle defect, not a
  production behavior failure. No accepted test was edited.
- Current gate: separate Phase 1 Red execution approval for a bounded
  correction of the three test/baseline paths, followed by review and human
  acceptance. Phase 2 approval must be requested again only after that gate.
- Request: [hash-oracle correction](../reviews/2026-12-04-liss-0596-phase1-hash-oracle-correction-request.md).

## Phase 1 hash-oracle correction accepted; Phase 2 renewal required (2026-12-07)

- The Adjudicator approved the bounded Phase 1 correction, then accepted the
  reviewed result on 2026-12-07. Only the test, support, and LISS-0596 baseline
  paths changed; production code and predecessor fixtures remain unchanged.
- The baseline now records 195 hashes derived from the two immutable source
  snapshots. A test independently recomputes those hashes and checks the full
  owner inventory. The nine pinned relative-import exceptions remain exact.
- Corrected artifacts: test SHA-256
  `3c88bb48927a8756c0aee265817e807db6a109015bf8c8f275e7581e766bb2b0`, support
  SHA-256 `6e985c01419ac2da5e3c16434aceca565495463bac595b26a5379117cfe9056c`,
  baseline SHA-256
  `6da2c7d09d42c19f947eb27f5b1aa1cd526d74ca7a97a325931434f38667208d`.
- Verification on dirty worktree at base SHA
  `d79fd9cf7eaaf705c5d97d76c2ec1a34657d10d4`, Python 3.12.6 / macOS 27.2
  arm64: focused Red 26 passed / one expected C03 missing-owner failure; root
  suite excluding the Active-Red file 3,628 passed; spec 161/161; lifecycle
  and diff checks passed. Same-context review passed; production remains
  unchanged. These are not commit-SHA results.
- Current gate: renewed Phase 2 implementation approval against the corrected
  three-file Red evidence. Phase 3 and final verification remain separate.

## Phase 2 exposed a pre/post facade-shape acceptance gap (2026-12-07)

- After the renewed Phase 2 approval, the focused suite reached C03 Green for
  the moved owners but failed C05 because it required the live facade bytes to
  equal the immutable pre-split snapshots. This is incompatible with the
  accepted post-split owner shape and cannot be fixed during Phase 2 without
  changing accepted tests.
- The production attempt was reverted to `d79fd9cf7eaaf705c5d97d76c2ec1a34657d10d4`;
  no source implementation changes remain. Corrected Phase 1 test/support/
  baseline hashes remain unchanged.
- At the time of this entry, the next gate was acceptance of the [Phase 0
  post-split source-shape amendment](../reviews/2026-12-07-liss-0596-phase0-post-split-shape-amendment.md),
  followed by separate Phase 1 correction execution approval. The amendment
  was accepted on 2026-12-09; see the following entry.

## Phase 0 post-split C05 amendment accepted (2026-12-09)

- The Adjudicator accepted the bounded pre/post source-shape contract in the
  Phase 0 amendment (`続けて` response to its unique acceptance request).
  The amendment separates immutable snapshot hash evidence from live facade
  shape, retains the exact 195 C03 owner checks and nine relative-import
  constraints, and lists the allowed compatibility-symbol destinations.
- This is Phase 0 design acceptance only. No test, guard, or production source
  edits were authorized by it. The previously approved Phase 2 remains paused.
- Current gate: separate Phase 1 Red correction execution approval for the
  C05 projection assertion, then same-context review and Adjudicator
  acceptance before renewed Phase 2 implementation approval.
- Applicable process lesson: `split-guard-dual-source-projection`; keep
  immutable historical evidence and live successor shape as distinct inputs.

## Phase 1 C05 correction accepted (2026-12-10)

- The Adjudicator accepted the reviewed Phase 1 Red correction. Its test and
  support SHA-256 values and separate focused, inherited, root, spec,
  lifecycle, and diff-check results are recorded in the linked Phase 1 review
  request. The only focused failure is the expected C03 Red for the two
  not-yet-created TypeChecker owner modules.
- Review used `same_context`, which provides weaker isolation than a separate
  context. The `split-guard-dual-source-projection` lesson was applied by
  keeping immutable snapshot evidence separate from the live source shape.
- No implementation was authorized. Before renewed Phase 2 approval, specify
  the exact Parser constructor-port symbol and registration interface; the
  accepted Phase 0 text names the destination but not that API.

## Parser constructor-port boundary accepted (2026-12-10)

- The Adjudicator accepted the recommended named API contract. [ADR 0229](../../architecture/adr/0229-parser-nested-constructor-port.md)
  records `register_parser_constructor` and `create_nested_parser`, same-
  callable idempotence, rejection of replacement, explicit unregistered-call
  failure, facade ownership, and unchanged AST for the two nested-Parser
  methods.
- This architecture acceptance does not authorize source or test edits. The
  next gate is separate Phase 1 Red execution approval for the exact two-file
  constructor-port correction in the linked request. Phase 2 remains paused.

## Constructor-port Phase 1 correction accepted and committed (2026-12-10)

- The Adjudicator accepted the bounded constructor-port Phase 1 Red correction
  after same-context review. Accepted tests: SHA-256
  `029a0abad58e781262057578d8af15f4956308e7a76ea6ed99cb2a993b3f6037`;
  support: SHA-256
  `4839466b06b38371f97ec36e62315794c5b03cef2da806154f8a0fbad97e49cb`.
- Phase 1 artifacts were committed as `88909b2907ba6d4fe9eba3ea44ca88cb26069595`.
  Post-commit focused result: 55 pass and the declared five C03/C05 Red cases;
  inherited consumers 457 pass; root blocking 3,628 pass; spec verification
  161/161; lifecycle passes. Python 3.12.6 on macOS arm64. Runs used HEAD
  `88909b2907ba6d4fe9eba3ea44ca88cb26069595` with accepted fixtures untracked,
  so they are not clean-tree commit-SHA evidence.
- The accepted Red constraints include ADR 0229's constructor registration,
  stable public Parser identity, unregistered failure, both actual nested-parser
  consumer paths, and exact C05 import projection. No production source changed.
- Current request: separate Phase 2 implementation approval for the exact
  production path set and constraints in the renewed approval packet.
- Staging the pinned `source-parser.txt` reports exactly three trailing-
  whitespace lines under generic `git diff --check`. Its bytes must remain
  exact under the accepted source SHA; no other whitespace finding appeared.

## Phase 2 implementation resumed (2026-12-10)

- Adjudicator decision: user explicitly approved `Phase 2実装は承認` on
  2026-12-10. Authorization is limited to the exact production path set and
  accepted ownership/compatibility constraints in the renewed Phase 2 packet.
- The user separately approved a one-line Active-Red metadata update. The
  manifest phase now reads `Phase 2 Green in progress`; test IDs, content,
  fixtures, and assertions are unchanged.
- Current phase: Phase 2 Green implementation in progress. Phase 2 review and
  acceptance, Phase 3 review, final verification, and delivery remain distinct
  approval gates.
- Routing: host implementation, same-context review, no enabled large-change
  override. Applied lessons: preserve exact immutable source bytes; compare
  each moved body to its pinned source AST; keep facade compatibility/state
  ownership; exercise actual consumers; separate missing APIs from runtime
  contract tests.
- Worktree at resume: only four unrelated modified LISS-0593/0594 test/support
  paths were already dirty; they are excluded from this task and remain
  untouched.
- Next action: implement only within the accepted closed production path set.

## Phase 2 compatibility boundary and Phase 0 investigation (2026-12-10)

- Execution environment: Python 3.12.6, macOS arm64; branch
  `codex/liss-0596-residual-bodies`, tested checkout HEAD
  `91f0f7a1268536095ec6f15130004f36201d7709`; dirty worktree included four
  pre-existing LISS-0593/0594 support/test edits and the Phase 2 attempt.
- Focused LISS-0596: 60 passed. Inherited LISS-0590–0594 cohort: 375 passed,
  82 failed. Root blocking suite excluding Active-Red: 3,502 passed, 120 failed,
  6 errors. Spec verification 161/161; Active-Red lifecycle passed before
  phase-state synchronization.
- Failure classes: predecessor source projection rejects added successor
  ownership/import bytes; public import/export manifests changed; a family
  dependency assertion flags `typechecking` as a facade dependency; historical
  readers stop at their prior exact operator/constructor source shapes.
- Adjudicator decisions: user approved Phase 0 investigation only on
  2026-12-10, then separately approved returning the uncommitted LISS-0596
  production attempt to baseline. Four pre-existing unrelated test/support
  edits were preserved.
- Current authorization: inventory and design only. No source, test, fixture,
  guard, or manifest edits until their separate gates are accepted. Evidence
  and the investigation boundary are in the linked
  [scope amendment request](../reviews/2026-12-10-liss-0596-inherited-guard-scope-amendment-request.md).
- Next: finish exact consumer/path/test inventory for the compatibility
  projection and prepare a Phase 0 amendment acceptance packet; then request
  separate Phase 1 Red execution approval.

## 2026-12-17 — six-owner working-tree verification

Operator split verified on dirty HEAD 7a8a38c5 (3,750 root tests and 161 spec checks passed). Static AST inventory found six mixed owners totaling 2,139 lines. [Scope amendment](../reviews/2026-12-17-liss-0596-six-owner-scope.md) approved by human. Delegated review and final working-tree checks passed for 34 moves across six siblings (123 focused, 3,751 root, 161 spec). Human approved local commits and verification on the resulting SHA. Delivery remains separate.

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
