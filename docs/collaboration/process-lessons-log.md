# Process Lessons Log

Target-owned. Created from `docs/templates/process-lesson.md`. Do not store
secrets. Policy: `docs/collaboration/process-lessons.md`.

Record meta-level patterns only. No session transcripts.

## Lesson

- Date: 2026-12-14
- Class: remove-vacated-blank-runs-before-adding-facade-modules
- Pattern: mechanically moved method bodies can leave long blank-line runs in
  a public facade, making it appear larger while obscuring its remaining
  coordinator/import responsibilities.
- What later design or implementation must do: measure physical and nonblank
  lines, check exact-byte historical guards, then collapse vacated whitespace
  with an AST/consumer compatibility oracle before deciding whether another
  source module is needed.
- Source issue or work plan: LISS-0596 / WP-0176, Parser facade.
- Status: applied; Parser facade reduced from 362 to 246 physical lines,
  focused/inherited cohort 493/493 and all-blocking 3,746/3,746 passed.

## Lesson

- Date: 2026-12-14
- Class: successor-oracles-separate-body-and-descriptor-ownership
- Pattern: a refactor may retain an original function body in an established
  owner module while moving its facade forwarding descriptor into a mixin.
  One method-name-to-owner map cannot model these distinct layers, and a
  synthetic successor can accidentally duplicate or omit one of them.
- What later design or implementation must do: inventory implementation-body
  ownership separately from facade descriptor ownership; pin each source
  layer under the repository's supported interpreter; synthesize both layers
  in historical consumer fixtures; and include a copied-root projection test.
- Source issue or work plan: LISS-0596 / WP-0176, Parser/TypeChecker
  class-body split.
- Status: applied in the class-body Phase 1 correction; R02/C08 synthetic
  projections pass under CPython 3.12.6.

## Lesson

- Date: 2026-12-14
- Class: private-module-global-is-a-consumer-seam
- Pattern: moving an unchanged method to a sibling module can break an existing
  consumer that monkeypatches a private module global used by that method.
- What later design or implementation must do: search tests and actual callers
  for module-global replacement, callbacks, and exception injection. Preserve
  the seam by keeping the method at its current owner or by an explicit
  compatibility design; a facade alias alone does not preserve the function's
  global namespace.
- Source issue or work plan: LISS-0596 / WP-0176, `_operator_index_type`.
- Status: applied in the operator-domain Phase 0 owner amendment and confirmed
  by LISS-0590 O03/O04 and the full blocking suite.

## Lesson

- Date: 2026-12-14
- Class: moved-owner-imports-should-be-minimal
- Pattern: copying an old owner's full import block into each new module keeps
  moved bodies working quickly but creates many stale imports and obscures the
  new responsibility.
- What later design or implementation must do: derive imports from moved body
  names and evaluated annotations, preserve only required ports/helpers, and
  run owner, cold-import, consumer, and full blocking checks after cleanup.
- Source issue or work plan: LISS-0596 / WP-0176, eight owner modules.
- Status: apply in the Phase 3 import cleanup.

## Lesson

- Date: 2026-12-13
- Class: status-drift
- Pattern: a long refactor can complete its blocking verification while issue,
  spec, work-plan and Active-Red records still describe the prior gate; a
  summary alone does not synchronize the operational status.
- What later design or implementation must do: update all canonical current-
  state fields in the same bounded documentation change as the phase decision,
  preserve older dated notes as history, then run lifecycle and diff checks.
- Source issue or work plan: LISS-0596 / WP-0176.
- Status: applied in the 2026-12-13 Phase 2 to Phase 3 status synchronization.

## Lesson

- Date: 2026-12-13
- Class: internal-refactor-boundary-vs-architecture-gate
- Pattern: a refactor-only grant delegated phase decisions but used an
  ambiguous “new architecture boundary” stop condition. Agents treated routine
  in-scope changes to internal ownership and private interfaces as separate
  human approval decisions, even though the task was explicitly a
  responsibility-boundary refactor.
- What later design or implementation must do: define the task's behavior and
  public-compatibility invariants plus a hard path/inventory boundary. Treat
  internal owner remapping and split/merge choices within that boundary as
  AI-delegated. If structural test oracles need adjustment, use a reviewed
  AI-delegated Phase 0/1 correction that preserves behavioral, compatibility,
  and consumer coverage. Stop for external contract, dependency-direction,
  system/subsystem architecture, technology, or path-scope changes.
- Source issue or work plan: LISS-0596 / WP-0176; qpex-local ADR 0020
- Status: applied in the qpex-local policy clarification; contract review is
  pending.

## Lesson

- Date: 2026-12-11
- Class: ast-dump-hash-is-interpreter-versioned
- Pattern: hashes of `ast.dump` output can differ across CPython minor versions
  even when the same pinned source is parsed; this can look like simultaneous
  corruption of every baseline method hash and inherited AST oracle.
- What later design or implementation must do: run AST-hash baselines under the
  pinned CI Python version or use a deliberately version-independent canonical
  representation. Compare interpreter versions before rewriting accepted
  baselines; never regenerate fixtures merely to silence a version mismatch.
- Source issue or work plan: LISS-0596 / WP-0176, CPython 3.12 vs 3.14/3.15.
- Status: applied; Python 3.12.6 reproduces all 195 LISS-0596 hashes and the
  LISS-0590 operator hash. No baseline values were changed.

## Lesson

- Date: 2026-12-11
- Class: shared-global-ownership-needs-structural-oracle
- Pattern: a method-to-owner map can be complete while module-level shared
  classes, helpers and constants remain pinned to the facade by a separate
  source-shape guard; removing that source pin without exact owner checks can
  also hide deleted or duplicate bindings.
- What later design or implementation must do: inventory shared declarations
  alongside methods, pin each exact owner and facade re-export, preserve class
  identity, serialization and module metadata, and update copied-root readers
  to synthesize and restore both source generations with negative controls.
- Source issue or work plan: LISS-0596 / WP-0176.
- Status: applied in the shared-symbol Phase 1 correction; exact declaration
  ownership, facade aliases, historical projections and malformed successor
  controls are covered.

## Lesson

- Date: 2026-12-11
- Class: successor-reader-fallback-must-fail-closed
- Pattern: a broad compatibility fallback can hide an invalid successor tree
  by running a predecessor reader after successor validation fails; strict
  validation can also misclassify older copied roots as the new successor.
- What later design or implementation must do: distinguish accepted partial
  historical roots from successor candidates using exact successor-specific
  markers, propagate validation failures for candidates, and test both cases
  through actual predecessor readers. Pin structural signatures separately
  from implementation-body hashes.
- Source issue or work plan: LISS-0596 / WP-0176.
- Status: applied in inherited-reader Phase 1; old-generation roots and invalid
  successor controls both pass their respective compatibility/rejection tests.

## Lesson

- Date: 2026-12-11
- Class: acceptance-import-aliases-must-match-oracle
- Pattern: a Phase 1 contract can require an exact private facade alias while
  a separate structural import oracle rejects that alias, making Green
  impossible within the approved production-only scope.
- What later design or implementation must do: derive facade import allowlists
  from every accepted compatibility alias clause, then add positive and
  negative oracle controls before Phase 1 acceptance. Stop before production
  edits when accepted assertions contradict each other; do not evade the
  conflict with public exports or scope creep.
- Source issue or work plan: LISS-0596 / WP-0176.
- Status: applied in the accepted C05/C10 alias correction and reapplied in
  the shared-symbol Phase 1 correction; facade re-exports are checked against
  exact owner paths and private alias controls remain explicit.

## Lesson

- Date: 2026-12-10
- Class: phase1-carrier-generator-is-a-real-consumer
- Pattern: a successor guard migration can update the live support module while
  a copied-root test generator still synthesizes only the preceding accepted
  carrier shape, causing inherited tests to reject the new support bytes.
- What later design or implementation must do: inventory test-side candidate
  builders and copied-root stages as consumers during Phase 0; compose the new
  exact byte projection after earlier accepted layers and retain each stale
  candidate as a separate negative control.
- Source issue or work plan: LISS-0596 / WP-0176.
- Status: applied; the amended carrier candidate is exact-byte checked and the
  inherited consumer cohort passes 429/429, including copied-root pre/post
  controls.

## Lesson

- Date: 2026-12-10
- Class: phase-approval-path-overlaps-dirty-carriers
- Pattern: a bounded test phase can authorize changes to a shared carrier that
  already has unrelated user edits in the worktree, making the approved delta
  ambiguous and risking accidental loss or misattribution.
- What later design or implementation must do: list every exact allowed path,
  identify pre-existing dirty paths that overlap that set, capture their
  before-state hashes after execution approval but before editing, and review
  only the attributable delta while preserving the user's starting content.
- Source issue or work plan: LISS-0596 / WP-0176.
- Status: applied in the Phase 1 Red execution request.

## Lesson

- Date: 2026-12-10
- Class: red-test-must-separate-missing-api-from-runtime-contract
- Pattern: an unregistered-constructor test can fail with an incidental
  attribute error when the constructor-port API itself is absent, obscuring
  whether the intended runtime failure contract was exercised.
- What later design or implementation must do: assert the exact port callable
  exists before invoking the unregistered path in an isolated module, and keep
  API absence as a separately named Red condition from the specified runtime
  error behavior.
- Source issue or work plan: LISS-0596 / WP-0176.
- Status: applied in the accepted constructor-port Phase 1 correction.

## Lesson

- Date:2026-12-04
- Class:split-consumer-inventory-must-validate-exact-successors
- Pattern:historical file inventories can fail after a reviewed source split
  because the guard recognizes only old paths; broad path-set relaxation would
  hide unrelated additions.
- What later design or implementation must do:validate the complete reviewed
  source shape first, add only hash-pinned successors to the path inventory,
  and keep historical reads projected to original evidence bytes.
- Source issue or work plan:LISS-0595 S12/S13 F06/F10.
- Status:applied; S12 validates the exact six successors and S13 accepts only
  the exact carrier SHA while preserving the historical projection.

## Lesson

- Date:2026-12-04
- Class:red-candidate-must-match-live-carrier-composition
- Pattern:an exact-byte guard may compare a live support carrier to a test-side
  generated candidate; changing the implementation without updating that
  candidate makes Green impossible even when direct behavior tests pass.
- What later design or implementation must do:inventory raw carrier hashes and
  generated candidate functions during Phase 0; when the approved behavior
  changes a carrier, cover both direct consumer behavior and exact expected
  composition in Phase 1, including the candidate's Active-Red lifecycle.
- Source issue or work plan:LISS-0595 G05 copied-root composition.
- Status:applied; the accepted G05 correction uses the same live helper and
  exact candidate composition, with all exact-byte checks passing.

## Lesson

- Date:2026-12-04
- Class:red-test-must-exercise-live-implementation-boundary
- Pattern:a copied-root regression test can use a locally generated candidate
  that remains stale after the live support implementation changes, so a Red
  result no longer measures the code being implemented.
- What later design or implementation must do:identify the actual live module
  and consumer entrypoint during Phase 0; make the accepted Red test call that
  same boundary; ensure candidate generators are only used when the
  implementation contract explicitly targets the generated artifact.
- Source issue or work plan:LISS-0595 copied-root helper scope correction.
- Status:applied; approved follow-up changes only the helper binding, and the
  exact test ID now invokes the live shared copy helper.

## Lesson

- Date:2026-12-03
- Class:active-red-phase-sync-on-correction
- Pattern:when a bounded Phase 1 correction is reopened while earlier Red nodes
  remain active, changing only the new entries leaves the manifest inconsistent
  with the issue's current phase.
- What later design or implementation must do:keep every active-Red entry for
  the issue aligned to its current phase marker, preserve each exact node ID
  and review condition, then run the lifecycle checker before reporting the
  Red artifact as reviewable.
- Source issue or work plan:LISS-0595 copied-root helper scope correction.
- Status:applied; the current LISS-0595 Active-Red entry matches `Phase 1 Red
  supplement for F06/F10`, and `check-test-lifecycle.py` passes.

## Lesson

- Date:2026-12-03
- Class:historical-inventory-return-with-successor-validation
- Pattern:a successor source split can add exact production paths while an
  unchanged predecessor consumer still requires its historical inventory as
  the return value of a shared helper.
- What later design or implementation must do:keep the predecessor inventory
  query stable, validate the complete actual inventory against the exact
  historical-plus-successor set, and expose successor paths as a separate
  projection. Exercise both the historical consumer and the successor-shape
  negative controls. Do not rewrite predecessor records or hide additions
  behind a broad exception.
- Source issue or work plan:LISS-0595 S05/S07, R06 inventory correction.
- Status:applied in the reviewed Phase 1 projection; accepted 2026-12-03.

## Lesson

- Date:2026-12-03
- Class:copied-consumer-root-successor-closure
- Pattern:inherited copied-root consumers can include the changed facade but
  omit newly declared sibling modules because their setup copies only
  predecessor manifests; a strict validator then correctly rejects the mixed
  tree before the historical reader runs.
- What later design or implementation must do:inventory every copied-root
  constructor and its actual source closure during Phase 0. Compose the exact
  successor paths into each affected root, validate each pinned digest and the
  complete shape before invoking consumers, and keep pre/post source shapes
  distinct. Do not weaken the reader to accept missing siblings.
- Source issue or work plan:LISS-0595 S07 / WP-0175.
- Status:applied in the accepted S07 Red composition; Phase 2 copy behavior
  and inherited consumer acceptance remain in progress.

## Lesson

- Date:2026-12-01
- Class:negative-control-must-assert-rejection
- Pattern:a mutated-artifact negative control can accidentally assert that a
  reader returns normalized/original bytes, which allows the test to pass only
  when the reader silently accepts the mutation and makes correct rejection
  fail.
- What later design or implementation must do:write each mutation control as
  an observable rejection assertion against the real consumer; first verify
  that the unchanged consumer fails because it does not reject, then confirm
  the corrected behavior passes. Keep positive projection tests separate from
  changed-byte rejection tests.
- Source issue or work plan:LISS-0595 S08 Phase 1 correction.
- Status:applied in the corrected assertion and same-context re-review; the
  Adjudicator accepted the corrected cohort before Phase 2 resumed.

## Lesson

- Date:2026-12-01
- Class:frozen-live-carrier-vs-successor-composition
- Pattern:a predecessor suite may freeze the bytes of a live support carrier
  while a successor compatibility contract requires that carrier to compose
  an exact new projection; preserving its old digest then makes the accepted
  consumer behavior impossible to satisfy.
- What later design or implementation must do:identify and classify live
  carrier files separately from immutable historical snapshots during Phase 0.
  For every live carrier that must change, specify the exact raw composition
  expectation and keep all unrelated carrier digests fixed before Phase 1
  acceptance. Do not discover required carrier changes only after Green begins.
- Source issue or work plan:LISS-0595 / LISS-0593 G01/G05.
- Status:applied to exact G01 and G05 corrected compositions; the 16 O07
  consumer failures remain explicit blockers and are not waived.

## Lesson

- Date:2026-12-01
- Class:split-guard-dual-source-projection
- Pattern:an approved source split can make a predecessor's exact-byte reader
  reject the new facade and new modules even when runtime behavior is unchanged;
  testing only the successor shape can also accidentally obscure what old
  historical evidence must still mean.
- What later design or implementation must do:construct the original source
  tree from immutable Git evidence and the successor tree from its real files;
  assert both shapes before invoking readers; keep historical-byte projection
  and exact successor path/hash validation distinct; run the actual inherited
  copied-root consumers and classify identical failures separately from new
  Red nodes. Do not rewrite predecessor snapshots to make the successor pass.
- Source issue or work plan:LISS-0595 / WP-0175.
- Status:applied in Phase 1 Red through distinct pre/post roots, exact path/hash
  pins, inherited B03/B07/R06/F09/G07 execution, and unchanged predecessor
  fixtures; reapplied in LISS-0596 C05 by separating immutable snapshot hashes
  from live facade projection and running inherited consumers. Human test
  acceptance and later implementation remain separate.

## Lesson

- Date:2026-12-01
- Class:structural-guard-complete-ownership
- Pattern:a source-split acceptance guard can appear to enforce unique ownership while inspecting only module-level definitions or allowing unexplained duplicate-owner exceptions.
- What later design or implementation must do:inspect nested definitions as well as module-level owners; require exactly one module-level implementation owner for every named moved helper within its owning subsystem; record known same-name helpers in unrelated subsystems explicitly, without constraining destination filenames. Do not count import aliases as implementation ownership, but inventory private import/call edges separately where the specification requires consumer coverage.
- Source issue or work plan:LISS-0594 Phase 1 Red review.
- Status:applied in the corrected structural acceptance test and re-review; immutable original-source control confirms its intended pre-migration Red. Review and human test acceptance remain separate from Phase 2 implementation approval.

## Lesson

- Date:2026-10-21
- Class:immutable-evidence-history-prerequisite
- Pattern:tests that compare against immutable Git objects pass in a full
  local checkout but fail in shallow CI before their behavioral assertions.
- What later design or implementation must do:declare history availability
  as an execution prerequisite;compare shallow/full-history at the same SHA,
  raw bytes and node IDs. Preserve original evidence and failures instead of
  weakening tests or replacing Git with snapshots. Distinguish this control
  from actual event-checkout CI and all-blocking success.
- Source issue or work plan:LISS-0591 / WP-0175;accepted CI01–CI07.
- Status:applied in Phase1/review;83-node paired evidence and independent
  raw-Git audit. Phase2 applies only the history input and preserves the
  source-clean copy guard;uncommitted copy-smoke refusal is not bypassed.
  Actual commit-SHA verification and remote CI remain separate gates.
  Applied at authorized commit checkpoint:keep outcomes outside Git and rerun
  every blocker after the commit instead of treating provisional passes as final.
  Reapplied in CI Phase3:verify same-SHA command/JUnit receipts and exact
  workflow preservation with ref/permission/depth/command mutation controls;
  a passing local checkout never substitutes for actual event-checkout CI.
  Reapplied at final-review commit:freeze code/tests,rerun all blockers at the
  new actual SHA,and retain receipts externally instead of adding a result commit.
  Reapplied at delivery:distinguish PR head,event merge checkout and actual
  main SHA;compare real merge parents/tree and verify main CI separately.

## Lesson

- Date:2026-10-19
- Class:readonly-inverse-artifact-existence
- Pattern:a historical evidence inverse can correctly restore raw bytes yet
  synthesize a missing requested file from its snapshot when an intentionally
  partial raw-root allowance is reused as a named-file reader. Cached Git path
  inventories do not prove that a tracked working-tree file still exists.
- What later design or implementation must do:distinguish parser-only/raw
  projection input from explicit artifact reads;require the requested artifact
  to exist before returning normalized evidence. Pair intact/deleted controls
  on original and extracted shapes and exercise each real reader separately.
  Do not treat one inherited reader's rejection as proof of all new readers.
- Source issue or work plan:LISS-0591 / WP-0175;Phase1 review R1.
- Status:applied;human-authorized test-only correction/re-review adds named
  artifact existence check and8 persistent paired controls across2 readers,
  repair pre/post and extraction pre/post. Same independent reviewer input
  operations now retain4 positives/reject4 deletions;historical parser-only
  projection remains valid. R1 closed in agent re-review;human corrected-test
  acceptance remains separate. No source change,fixture/hash regeneration or
  failure waiver follows from this lesson.

## Lesson

- Date: 2026-10-18
- Class: raw-byte-guard-normalization
- Pattern: a byte-preservation guard can hash re-encoded text after implicit
  newline conversion and thereby accept unapproved raw changes even when its
  AST and comment mutation controls pass.
- What later design or implementation must do: keep raw evidence unchanged
  through the inverse; normalize only explicitly accepted additions. Test
  whole-file and mixed newline mutations on original and proposed shapes,
  independently of AST-equivalence and runtime behavior checks. Never fix a
  guard blind spot by regenerating historical hashes or weakening the boundary.
- Source issue or work plan: LISS-0592 / WP-0175
- Status: applied;human-authorized test-only correction preserves raw reads.
  Persistent pre/post6-node negatives reject all newline mutations through both
  inverse and actual readonly reader;independent Git-root probe confirms4
  authorized reader positives/12 rejections. R1 closed in agent re-review;
  human corrected-test acceptance and product repair remain separate gates.
  Reapplied in Phase3:independently compare installed raw/AST inverse with Git,
  exercise real copied roots and retain accepted cohort bytes. Clean code-SHA
  all-blocking/review success does not validate a later review-record commit;
  rerun every blocking suite at that new SHA before final acceptance. Reapplied
  in LISS-0593 Phase3: G05 rejected an attempted carrier reformat because its
  exact raw projection changed; revert the candidate and refactor only code
  whose observable projected bytes remain unchanged. Do not adjust the accepted
  assertion or fixture to accommodate formatting.

## Lesson

- Date: 2026-10-13
- Class: external-verification-import-environment
- Pattern: running a verification script outside the repository can omit the
  repository from Python's import search path even when cwd is the repository,
  causing setup failure before actual consumer checks execute.
- What later design or implementation must do: declare the repository import
  path explicitly in external verification commands; record that command and
  its environment, retain failed-launch evidence and distinguish setup failure
  from product regression. Do not modify tests or product code to compensate.
- Source issue or work plan: LISS-0587 / WP-0174
- Status: lesson-only disposition agreed2026-10-13. Explicit PYTHONPATH retry
  passed at the same clean tested SHA; initial failure and retry evidence retained.
  No product fix or upstream template feedback authorized.

## Lesson

- Date: 2026-10-09
- Class: migration-test-shape-invariance
- Pattern: refactor characterization can pass before extraction yet fail after
  correct implementation because mutation setup assumes the old body remains,
  or a copied dependency tree omits the newly introduced successor.
- What later design or implementation must do: exercise test setup itself
  against pre- and post-migration shapes before Red acceptance. Reconstruct
  historical bodies from immutable evidence for mutation checks, and copy
  current successor dependencies explicitly without rewriting old manifests.
  Shape labels are not shape evidence: construct each named shape explicitly
  and assert body/setup/successor presence before the fixture copies its root.
  Preserve missing/changed-successor negatives; never retain dead production
  code or relax an assertion to satisfy a stale fixture.
- Source issue or work plan: LISS-0585 / WP-0174
- Status: applied — human-authorized bounded test-only correction reconstructs
  historical mutation setup and copies actual successor dependencies. Both
  pre/post-root fixture regressions pass; re-review closes R1/R2. Human corrected
  test acceptance remains a separate gate, not granted by this lesson.
  Phase3 reapplication found that, after Green, the `unextracted` label simply
  inherits an extracted root. Persistent distinct-root setup coverage remains
  identified as R3; human-authorized bounded correction explicitly constructs
  each root and asserts its body/setup/successor before copying. Unchanged
  reviewer probe now observes distinct shapes; focused172 and guard/inherited80
  pass, closing R3 in agent re-review. Human corrected-test acceptance subsequently
  approved; final verification remains separate. Historical mutation protection stays intact.
  Do not treat two passing labels as two exercised shapes.
  Applied in LISS-0586 Red review: test-only projections distinguish Host
  pre/post shapes and copy actual successor dependencies. An independent probe
  invokes inherited fixture/old-body-mutation tests on the future source shape.
  When snapshot source is dedented, multiline string literals can also change:
  verify restored whole AST against original Git evidence, not only executable
  statements or a hash of the newly written dedented fixture. Literal restoration
  is evidence reconstruction, never permission to change runtime semantics.
  Reapplied in LISS-0586 Phase3: compare moved executable AST directly with
  original Git evidence and invoke real pre/post fixture checks after extraction.
  Resolve the changed owner's lazy-import closure and exercise cold package
  import orders; scoped cycle evidence is not proof of the entire dynamic graph.
  Reapplied in LISS-0587 Red review to representation-and-method moves: compare
  class decorators/annotations and complete method AST with immutable Git,
  then forward-run unchanged guard/copy consumers on a genuinely extracted root.
  AST acceptance does not establish cold-import or serialization behavior.
  Reapplied in LISS-0587 Phase3: compare the installed class/algorithm directly
  with original Git, pin retained consumer bytes independently, and resolve
  the pure owner's AST/error import closure. Cold import requests still execute
  parent package initialization; do not claim package-free loading or whole-graph
  independence from two successful requested import orders.
  Reapplied in LISS-0588 Red review: independently forward-run inherited
  original-body mutation and nested copy setup on an AST-only proposed root;
  distinguish those setup results from runtime import success, and pin exact
  reviewed artifact bytes before human acceptance. Passing shape probes do not
  constitute implementation permission.
  Reapplied in LISS-0588 Phase3:compare the installed sole classifier and
  unaffected facade directly to immutable Git, run actual pre/post copied
  guard roots after extraction and preserve reviewed hashes. Keep scoped
  dependency/cold-import evidence distinct from full dynamic-graph proof,
  and clean code-SHA verification distinct from later review-record commits.
  Reapplied in LISS-0589 Red review: independently derive the whole method
  from Git,construct distinct pre/post copied roots and validate their real
  guards before accepting setup evidence. Compiling an AST-only proposal is
  not executing it or proving later cold-import/serialization compatibility.
  Reapplied in LISS-0589 Phase3:compare the installed sole algorithm and full
  restored facade directly with immutable Git,exercise actual guard/copy
  consumers and preserve accepted hashes. Re-run clean code-SHA blocking
  checks before writing review records;later record commits need fresh runs.

## Lesson

- Date: 2026-10-05
- Class: bounded-repair-guard-lifecycle
- Pattern: whole-file or executable-AST snapshots can correctly constrain an
  import-only compatibility repair but reject later legitimate refactors if
  carried forward as an unexplained permanent behavior contract.
- What later design or implementation must do: distinguish persistent export /
  identity / behavior contracts from repair-base preservation guards; record
  the latter's base and scope, and require explicit reviewed disposition at
  the next changed owner boundary. Never silently update hashes, weaken
  assertions or bypass failures to deliver a dependency branch.
- Source issue or work plan: LISS-0582 / WP-0174, R05/R07
- Status: applied in Red and Phase 3 review; unchanged guard scope rechecked,
  no hash/assertion relaxation. Downstream guard disposition remains pending
  in each later feature scope, not authorized by this lesson.
  Reapplied in0584 dependency organization:0583 guard-carrier disposition is
  requested separately, not inferred from584 test acceptance or commit planning.
  Reapplied in LISS-0584 Phase3 review: frozen guards/tests preserved, no
  refactor introduced solely to shorten the visible facade; final-record
  verification remains a separate gate from a passing focused review.
  Final verification applies the final-commit rule: preserve unchanged
  assertions/exclusions and keep actual-SHA evidence outside the tree so an
  evidence-only commit cannot silently invalidate the reported result.
  Delivery closeout reapplies status synchronization before merge: update
  Issue/spec/WP/trace together, retain actual-SHA head versus merge evidence,
  and never turn a prerequisite repair into dependent implementation approval.
  Applied in0583 Phase 1 re-review: compare guard provenance with actual Git
  bases, preserve the approved carrier byte-for-byte, distinguish resolved F05
  from four structural Red failures and keep human test acceptance separate.
  Applied in0583 Phase 2: preserve accepted test/guard bytes, retire only passing
  structural exclusions, compare actual moved algorithm AST and report the
  source-clean copy-smoke failure instead of claiming full Green.
  Root subsequently exposed a prerequisite repair's additional readonly guard
  missed by the current inventory. At resume, inventory every prerequisite's
  source snapshots as well as original feature guards; retain immutable evidence
  and seek bounded reviewed disposition before changing any assertion/hash.
  Applied in0583 supplemental Phase 0: keep the original fixture and distinguish
  source-base from later test-carrier provenance; explicitly map each byte/AST
  successor protection, declare formatting-equivalence limits and require real
  guard positive/negative tests before any approved implementation.
  Applied in0583 guard Phase 1: call the unchanged real guard against temporary
  dependency copies, reconstruct baseline executable AST rather than inventing
  byte provenance, and report that mutation rejection is not yet effective
  protection evidence while authorized positive shapes remain Red. Phase 2
  must pass both positive and negative cases; no rejection-only success claim.
  Applied in0583 guard Phase 2: exact dispatch reuses reviewed protections;
  real authorized positives and all mutations pass together, closing Red's
  provisional rejection evidence. Immutable provenance remains untouched;
  focused Green does not waive source-clean or actual-final-SHA verification.
  Applied in0583 Phase 3: review the removed body and actual installed private
  hook, retain public re-exports even if locally unused, and retain readable
  cohesive code when no refactor is needed. Fresh clean-SHA evidence remains
  distinct from subsequently written review records and their final commit gate.

## Lesson

- Date: 2026-09-29
- Class: extraction-import-hygiene
- Pattern: moving a cohesive evaluator body can leave imports that were only
  needed by the old facade implementation, obscuring the new responsibility
  boundary and increasing review noise.
- What later design or implementation must do: after body removal, re-scan
  every retained facade import and run the focused consumer suite before
  accepting the refactor; treat unused imports as a Phase 3 readability item,
  not as evidence to widen the successor scope.
- Source issue or work plan: LISS-0582 / WP-0174
- Status: historical application missed public import reachability. Repair
  Phase 0 applies compatibility-baseline: an internally unused public re-export
  is not removable; compare actual export/identity and frozen baseline first.

## Lesson

- Date: 2026-09-28
- Class: recursive-ast-walker-refactor
- Pattern: a monolithic recursive AST walker can conflate binder scope,
  operator traversal, and ordinary expression traversal; extracting helpers
  can accidentally change visitation order or the point where shared
  accumulator state is adjusted.
- What later design or implementation must do: group node variants by semantic
  responsibility, preserve child visitation and accumulator mutation order,
  and compare private consumer/hook behavior plus the full suite before
  accepting a behavior-preserving refactor.
- Source issue or work plan: LISS-0581 / WP-0174
- Status: applied in LISS-0581 Phase 3; carry forward to future AST walker
  decomposition work.

## Lesson

- Date: 2026-09-27
- Class: status-drift
- Pattern: active-Red lifecycle validation detects terminal wording by
  substring, so an active Issue status containing `complete` can be rejected
  as terminal even when its leading state is in-progress.
- What later design or implementation must do: avoid terminal-state words in
  active-Red status text until the validator uses structured states or exact
  token matching; rerun lifecycle validation after status synchronization.
- Source issue or work plan: LISS-0580 / WP-0173
- Status: applied

## Lesson

- Date: 2026-09-27
- Class: acceptance-inventory-reconciliation
- Pattern: a passing reviewed suite can still omit cases explicitly listed as
  minimum evidence in its accepted specification when the review does not map
  each listed clause to a named test.
- What later design or implementation must do: maintain a clause-to-test
  matrix for every explicit minimum test inventory; before accepting Red,
  identify the exact test for each item or record the approved reason it is
  unreachable/out of scope. Reconcile again before declaring Green.
- Source issue or work plan: LISS-0579 / WP-0172
- Status: applied in the bounded Phase 1 contract correction and accepted test
  review; reapplied in LISS-0581 Phase 0 acceptance, Phase 1 Red design, and
  accepted Phase 1 test review; carry forward to later acceptance inventories.
  Reapplied in LISS-0593 Red review:an ordered sequence mutation is not evidence
  for independent nested field changes. Enumerate serialized leaf fields and
  map each to a collected case;external one-off probes establish reachability,
  not persistent acceptance coverage. Preserve the accepted spec and request
  bounded test correction rather than silently declaring the inventory covered.
  Authorized correction reapplies this with collected leaf-field cases and
  distinguishable mixed-order inputs. Re-review must prove both intact success
  and rejection of boundary-specific counterexamples,then preserve the exact
  corrected cohort for the separate human acceptance decision.
  Reapply during guard composition to every inherited consumer,not just raw
  readers and frozen loops:exception message assertions and synthetic inventory
  fixtures can still fail after valid byte projection. Preserve their intended
  protection,report changed failure IDs and seek explicit supplement approval
  before editing the accepted inverse or extending the carrier boundary.
  Applied in the 0593 supplement review:map every accepted G clause to a
  collected case,prove intact controls before injected failures,compare all
  prior root IDs and classify only the named five new Reds plus two inherited
  blockers. Same-context review remains weaker than separate-context review.

## Lesson

- Date: 2026-09-24
- Class: compatibility-hook-identity-contract
- Pattern: a structural compatibility test can assert that import names and
  evaluator attribute strings occur in a file while never proving that the
  installer maps the intended successor function to the hook or that runtime
  class attributes have successor identity.
- What later design or implementation must do: inspect the actual installer
  mapping (AST or equivalent), verify the installer is used by evaluator
  setup, and assert runtime hook identity against the successor function once
  the successor module exists. A raw substring check is insufficient.
- Source issue or work plan: LISS-0578 / WP-0171
- Status: applied in the Phase 1 Red correction and Phase 2 compatibility
  identity checks.

## Lesson

- Date: 2026-09-24
- Class: status-drift
- Pattern: a canonical architecture specification can retain an obsolete
  phase-approval statement after an Issue records that implementation has
  completed, leaving the architecture entry point inconsistent with the live
  work state.
- What later design or implementation must do: when recording a phase
  transition, search and update every canonical specification that states the
  approval or implementation status in the same reviewable unit; do not limit
  synchronization to the Issue, work plan, and trace.
- Source issue or work plan: LISS-0576 / WP-0169
- Status: applied in LISS-0577 Phase 0 and Phase 3, and reapplied in LISS-0579
  Phase 3 final review (canonical spec, Issue, WP, test lifecycle wording, and
  trace synchronized at approval and review transitions)

## Lesson

- Date: 2026-09-23
- Class: refactor-branch-preservation
- Pattern: a broad formatting patch can move a branch-local return while
  leaving common focused characterization tests green; downstream
  specification nodes then expose the regression.
- What later design or implementation must do: keep behavior-sensitive edits
  scoped to a whole function or helper, inspect the exact resulting branch
  structure immediately, and run the declared specification suite before
  accepting the refactor.
- Source issue or work plan: LISS-0575 / WP-0168
- Status: applied in LISS-0575 and LISS-0577 Phase 3

## Lesson

- Date: 2026-09-22
- Class: red-fixture-interface
- Pattern: a Red characterization can initially fail because its fixture uses
  a neighboring execution API's result shape rather than the target suite's
  established contract, obscuring the intended product gap.
- What later design or implementation must do: reuse the nearest authoritative
  test API, distinguish fixture failures from product failures, and rerun the
  exact bounded suite before review.
- Source issue or work plan: LISS-0573 / WP-0167; LISS-0581 / WP-0174
- Status: applied in LISS-0573 and reapplied in LISS-0581 by repairing the
  initial import/linear-state fixture issues before classifying product Red.
  Reapplied in LISS-0589 Red review: distinguish the target consumer's explicit
  preconditions from earlier scalar shortcuts and keep unit-local scalar
  values separate from unit metadata. Scoped mechanics fixtures and unchanged
  source regressions provide different evidence; neither implies every source
  plan reaches a private hook.
  Reapplied in LISS-0590 Red review: a globally patched constructor can raise
  inside an earlier conversion callback instead of the named failure boundary.
  Require call-site/count or equivalent reachability evidence before treating
  the passing injected-exception case as covered. Explicitly authorized bounded
  correction now proves the named sites/counts and rejects earlier-callback and
  no-failure controls;R1 closed in agent re-review. Human corrected-test acceptance
  remains separate;this lesson does not authorize implementation.
  Reapplied in LISS-0590 Phase3:independent profiling of all18accepted factory
  exception cases observes the installed successor's real two call sites through
  the new factory. Preserve accepted tests and exception/state timing;neither a
  passing self-review nor clean code-SHA runs authorize final record commits.

## Lesson

- Date: 2026-09-22
- Class: decomposition-callback-boundary
- Pattern: a body migration can pass the main consumer suite while a private
  consumer still depends on an entrypoint implicit in the original facade,
  such as frame restoration or operator resolution.
- What later design or implementation must do: inventory private consumers
  before body removal and promote each required behavior to an explicit
  successor entrypoint or narrow context callback; verify structural ownership
  and consumer smoke after the move.
- Source issue or work plan: LISS-0572 / WP-0167
- Status: applied

## Lesson

- Date: 2026-09-19
- Class: red-contract-scope
- Pattern: a decomposition Red suite can legitimately combine expected
  structural failures with passing characterization cases, but a malformed
  fixture can be mistaken for a product gap if it is not corrected and rerun
  before review.
- What later design or implementation must do: label structural and
  characterization nodes separately, repair only demonstrably invalid setup,
  rerun the exact bounded suite, and preserve the intended failure count as
  evidence for the next implementation gate.
- Source issue or work plan (adopter's own ID, if any): LISS-0567 / WP-0164
- Status: applied; reapplied in the qpex template-regression correction by
  preserving all 21 test cases and the 0099 collision control, correcting only
  the invalid fixture setup, and rerunning the complete cohort.

## Lesson

- Date: 2026-09-18
- Class: private-consumer-inventory
- Pattern: extracting private evaluator methods can make focused structural
  tests pass while silently breaking existing characterization consumers that
  still discover underscore-prefixed attributes.
- What later design or implementation must do: inventory private imports and
  test hooks before extraction; if the private surface is retained temporarily,
  make the compatibility role explicit and keep it out of the new dispatch
  ownership.
- Source issue or work plan (adopter's own ID, if any): LISS-0560 / WP-0162
- Status: applied in Phase 2 and Phase 3

## Lesson

- Date: 2026-09-16
- Class: boundary-completeness
- Pattern: external geospatial and sensor standards can carry enough familiar
  vocabulary to tempt an adapter into inferring domain decisions such as road
  passability or execution readiness.
- What later design or implementation must do: freeze one versioned mapping
  profile with source identity, unknown/invalid handling, and explicit negative
  non-inference tests; keep external vocabulary in Metadata Graph evidence and
  route execution meaning through the accepted Semantic IR/use-case boundary.
- Source issue or work plan (adopter's own ID, if any): LISS-0523 / WP-0140
- Status: applied

## Lesson

- Date: 2026-09-16
- Class: contract-trace
- Pattern: numerical optimizer behavior can appear equivalent while silently
  deleting small but nonzero coefficients or admitting non-finite values into
  an executable projection.
- What later design or implementation must do: express coefficient-preservation
  and fail-closed non-finite handling as focused executable Red contracts, then
  verify the exact nodes before implementation; do not rely on diagnostic
  degree classification as semantic evidence.
- Source issue or work plan (adopter's own ID, if any): LISS-0454 / WP-0117
- Status: applied

## Lesson

- Date: 2026-09-14
- Class: evaluator-state-ownership
- Pattern: extracting runtime behavior from a large evaluator can create a
  second mutable state owner even when public behavior initially passes.
- What later design or implementation must do: keep all mutable runtime maps
  in `Evaluator`, pass a narrow explicit context to extracted services, and
  verify that extracted modules do not reconstruct or retain unsynchronized
  copies.
- Source issue or work plan (adopter's own ID, if any): LISS-0544 / WP-0160
- Status: applied in Phase 0 design

## Lesson

- Date: 2026-09-14
- Class: compatibility-authority-boundary
- Pattern: an old absence assertion can mistake a derived compatibility payload
  for a second semantic authority after a canonical IR migration.
- What later design or implementation must do: supersede such assertions only
  with explicit authority/provenance and negative-artifact checks; retain the
  compatibility surface only while its diagnostic-only role is machine-
  checkable and its removal has a separate consumer decision.
- Source issue or work plan (adopter's own ID, if any): LISS-0553 / WP-0161
- Status: applied

## Lesson

- Date: 2026-09-13
- Class: diagnostic-scope-versus-readiness
- Pattern: non-hard target-evidence diagnostics may coexist with local compile
  success, but local success is not proof that a downstream artifact producer
  conservatively projected every semantic operation.
- What later design or implementation must do: classify diagnostic blocking
  scope explicitly and verify downstream operation conservation plus an empty
  rejection envelope; never use a local compile boolean as target
  authorization.
- Source issue or work plan (adopter's own ID, if any): LISS-0552 / WP-0161
- Status: applied in Phase 0 design, Phase 1 Red, Phase 2 Green, and Phase 3
  Refactor; the tests and full blocking suite separately prove local
  acceptance, diagnostic scope, semantic-operation conservation, and target
  artifact rejection.

## Lesson

- Date: 2026-09-13
- Class: quantitative-traceability
- Pattern: a review record can conflate the number of acceptance nodes with
  the number of changed source declarations even when the underlying diff is
  correct.
- What later design or implementation must do: label the unit of every count
  in phase evidence and derive changed-line or artifact counts from the
  committed diff before final review.
- Source issue or work plan (adopter's own ID, if any): LISS-0551 / WP-0161
- Status: applied

## Lesson

- Date: 2026-09-12
- Class: residual-diagnostic-ownership
- Pattern: repairing invalid test setup can expose a second, independent
  semantic failure; forcing the original fixture issue to make every adopted
  node Green would weaken assertions or expand implementation scope silently.
- What later design or implementation must do: rerun the exact nodes after a
  fixture migration, remove passing nodes from lifecycle exclusion, and move
  each residual failure with its complete diagnostic inventory to the smallest
  accepted successor issue.
- Source issue or work plan (adopter's own ID, if any): LISS-0551 / WP-0161
- Status: applied

## Lesson

- Date: 2026-09-12
- Class: red-contract-reuse
- Pattern: a lifecycle-managed failing node may already provide the complete
  Phase 1 acceptance contract; adding a second test creates competing authority
  without improving evidence.
- What later design or implementation must do: adopt and review the existing
  exact node when its assertion is still authoritative, then limit Green to the
  setup or implementation gap identified by that node.
- Source issue or work plan (adopter's own ID, if any): LISS-0551 / WP-0161
- Status: applied; reapplied in LISS-0584 Phase 1 by adopting the exact existing
  F05 node read-only, pinning its test dependencies and adding only missing
  numeric/alias/positive coverage; Phase 2 keeps the accepted hashes/assertions
  unchanged and resolves all24 focused failures, including original F05.
  No duplicate assertion or lifecycle waiver.

## Lesson

- Date: 2026-09-12
- Class: test-lifecycle-ownership
- Pattern: a test-infrastructure issue cannot both finish and remain the open
  owner of unrelated feature-level active-Red exclusions.
- What later design or implementation must do: assign every active Red to the
  smallest feature-remediation issue before final infrastructure review; the
  lifecycle mechanism validates ownership but does not become a permanent
  umbrella owner.
- Source issue or work plan (adopter's own ID, if any): LISS-0543 / WP-0161
- Status: applied

## Lesson

- Date: 2026-09-11
- Class: compatibility-baseline
- Pattern: a structural-refactor baseline can miss reachable imports when it
  substitutes a hand-selected notion of public symbols for the language's
  actual export rules.
- What later design or implementation must do: derive compatibility manifests
  from the runtime's real export behavior (`__all__` when present, otherwise
  every non-underscore module name in Python), then preserve intentional
  retirement as a separately approved migration.
- Source issue or work plan (adopter's own ID, if any): LISS-0543 / WP-0160
- Status: applied. Reapplied in LISS-0591 R2 test review:strict declared exports
  and actual wildcard/object identity must agree with the original manifest;
  raw module wiring must preserve that contract as well as syntax/EOF. Validate
  exact serialization using independent Git-built positive and negative roots
  before accepting test scaffolding;never infer protection from setup-blocked
  mutations or treat temporary evidence availability as a permanent guarantee.
  Reapplied in LISS-0591 R2 Phase3:verify installed declared/wildcard identities,
  whole Git-derived owner/facade bytes and actual consumer imports independently
  of the migration guard. Keep same-context product review weaker than human
  acceptance;later review-record commits require fresh actual-SHA all-blocking.
  Preserve original raw-evidence whitespace when explicitly required by the
  accepted contract,and disclose the exact generic-check finding rather than
  claiming a blanket clean diff or trimming immutable evidence.

## Lesson

- Date: 2026-09-11
- Class: regression-authority-lifecycle
- Pattern: Phase 1 test filenames retained a `_red.py` suffix after Green and
  completion, while CI excluded that suffix globally. Completed acceptance
  contracts could regress without failing the merge gate.
- What later design or implementation must do: represent active Red state with
  explicit issue-linked lifecycle metadata, make completed contract tests
  blocking, and reject stale exclusions automatically. A filename is not an
  authoritative phase ledger.
- Source issue or work plan: repository-wide source-code review; follow-up WP-A
- Status: applied

## Lesson

- Date: 2026-09-10
- Class: boundary-completeness
- Pattern: fake-port tests can pass after a port extension while a concrete
  adapter implementation still lacks the new method.
- What later design or implementation must do: every port extension must be
  checked against all concrete implementations and include a deterministic
  concrete-surface regression assertion without requiring live credentials.
- Source issue or work plan (adopter's own ID, if any): LISS-0516 / WP-0133
- Status: applied

## Lesson

- Date: 2026-09-10
- Class: authority-boundary
- Pattern: adding a new safe observation API does not close an unsafe legacy
  projection that remains reachable through an existing port method.
- What later design or implementation must do: when a contract tightens,
  audit every legacy entry point and its delegated callers; test unknown and
  failure states through each externally reachable projection.
- Source issue or work plan (adopter's own ID, if any): LISS-0516 / WP-0133
- Status: applied

## Lesson

- Date: 2026-09-10
- Class: phase-acceptance-boundary
- Pattern: a provider adapter Phase 2 change can satisfy new contract tests
  while accidentally regressing the existing adapter surface.
- What later design or implementation must do: Phase 2 Green evidence must
  include the new approved gap suite plus the nearest existing adapter
  regression suite and the provider-neutral contract suite.
- Source issue or work plan (adopter's own ID, if any): LISS-0516 / WP-0133
- Status: applied

## Lesson

- Date: 2026-09-10
- Class: phase-acceptance-boundary
- Pattern: a Red suite can contain multiple valid gap tests while its direct
  runner reports only the first failure, weakening phase acceptance evidence.
- What later design or implementation must do: bounded direct runners must
  execute every named test, report each failure, and exit non-zero only after
  complete failure collection.
- Source issue or work plan (adopter's own ID, if any): LISS-0516 / WP-0133
- Status: applied

## Lesson

- Date: 2026-08-31
- Class: authority-boundary
- Pattern: a compatibility projection can retain legacy DTO nodes while still
  making the canonical semantic authority explicit and machine-checkable.
- What later design or implementation must do: preserve compatibility only
  with an explicit diagnostic-only role and negative authorization metadata;
  never let retained DTOs silently become execution or finiteization authority.
- Source issue or work plan (adopter's own ID, if any): LISS-0487 / WP-0107
- Status: applied

## Lesson

- Date: 2026-09-07
- Class: migration-boundary
- Pattern: moving a representative example can make current paths correct
  while historical specifications and ADRs intentionally retain the former
  identity.
- What later design or implementation must do: classify references as current
  or historical before editing; update executable/current navigation references
  and preserve historical evidence unless the accepted scope explicitly
  requires a historical rewrite.
- Source issue or work plan (adopter's own ID, if any): LISS-0513 / WP-0130
- Status: applied

## Lesson

- Date: 2026-08-26
- Class: status-drift
- Pattern: ISSUE and work-plan status stayed `review` or `in_progress` after
  the work had already merged to `main`. Later agents treating the ledger as
  current work would resume closed process changes.
- What later design or implementation must do: when a process PR merges,
  update the issue and work-plan status in the same context or immediately
  after. Leftover `review` / `in_progress` after merge is ledger drift, not
  open work.
- Source issue or work plan (adopter's own ID, if any): LISS-0024
- Status: applied

## Lesson

- Date: 2026-09-21
- Class: red-contract-scope
- Pattern: a decomposition Red suite can mix structural migration gaps with
  passing runtime characterizations; without naming both sets, a reviewer
  cannot distinguish an intentionally failing contract from a behavior
  regression.
- What later design or implementation must do: enumerate every intended
  structural failure, preserve at least one positive characterization for
  each retained behavior family, and report the two result sets separately
  before Green authorization.
- Source issue or work plan: LISS-0571 / WP-0167
- Status: applied; reapplied in LISS-0583 Phase 1 by distinguishing four
  structural gaps from a newly exposed compile mismatch, keeping the latter
  blocking pending human scope disposition rather than calling all failures
  expected extraction Red.

## Lesson

- Date: 2026-09-22
- Class: decomposition-boundary
- Pattern: installing a successor through a compatibility facade can leave a
  dead duplicate implementation in the original class, making the measured
  split look complete while preserving two possible authorities.
- What later design or implementation must do: after successor installation,
  remove the old body in the refactor phase, assert the facade has no duplicate
  dispatcher definition, and re-run actual private consumers plus the full
  blocking suite.
- Source issue or work plan: LISS-0571 / WP-0167
- Status: applied

## Lesson

- Date: 2026-09-22
- Class: red-contract-scope
- Pattern: a multi-family structural extraction needs separate positive
  characterizations for invocation frames, constructors, and assignments;
  otherwise one passing class/function example can conceal a broken mutation
  or receiver-restoration boundary.
- What later design or implementation must do: name each structural gap,
  inventory its private consumers, and retain at least one passing
  characterization for every family before Green authorization.
- Source issue or work plan: LISS-0572 / WP-0167
- Status: applied

## Lesson

- Date: 2026-09-08
- Class: coverage-authority-boundary
- Pattern: a completed representation or small demonstration can be mistaken
  for complete scientific workflow coverage; importing richer metadata can
  also accidentally create a second executable semantic authority.
- What later design or implementation must do: separate metadata authority,
  source-derived execution meaning, profile-specific capability, and scientific
  validation. Track each domain's positive execution and neighboring rejection
  evidence; keep successor scope distinct from completed example migrations.
- Source issue or work plan: LISS-0514 / WP-0131
- Status: applied in design; implementation application remains per phase gate

## Lesson

- Date: 2026-10-26
- Class: copied-root-inventory-isolation
- Pattern: a copied-root test can appear to verify real Git membership while a
  monkeypatch on the shared `subprocess` module silently substitutes a
  synthetic listing for the root command.
- What later design or implementation must do: capture or otherwise isolate
  the real Git inventory runner before installing synthetic command patches;
  scope synthetic inventory patches to the narrow assertion and restore the
  runner before real consumers execute. When an exact downstream path is added,
  update only the synthetic expected inventory and prove physical artifact
  existence and source shape independently.
- Source issue or work plan: LISS-0594 / WP-0175
- Status: applied in the supplementary Phase 1 copied-root tests; reviewer
  correction re-ran the same consumer setup through the retained real runner.

## Lesson

- Date: 2026-09-23
- Class: decomposition-source-ownership
- Pattern: a facade test can pass before extraction when it inspects only the
  facade class, while the original implementation remains in its source module
  and compatibility wiring still imports that module.
- What later design or implementation must do: assert symbol ownership in the
  designated successor and absence from the original module; check compatibility
  imports structurally, and count independent gaps rather than derivative
  missing-file assertions.
- Source issue or work plan: LISS-0575 / WP-0168
- Status: applied in the corrected Phase 1 Red contract

## Lesson

- Date: 2026-09-15
- Class: decomposition-boundary
- Pattern: a public-facade decomposition can satisfy ownership and dependency
  contracts while retaining a large legacy implementation bridge; describing
  that bridge as a complete migration would create false completion evidence.
- What later design or implementation must do: name every retained bridge
  explicitly, verify its public compatibility and authority direction, and
  record body-by-body migration as successor scope with its own snapshots.
- Source issue or work plan (adopter's own ID, if any): LISS-0549 / WP-0160
- Status: applied

## Lesson

- Date: 2026-09-07
- Class: acceptance-boundary
- Pattern: a fail-closed semantic-family check can overmatch a valid neighboring
  representation, such as treating Hamiltonian coefficient terms as a direct
  non-unitary transform.
- What later design or implementation must do: pair every negative projection
  assertion with positive neighboring forms and scope rejection to the exact
  source ownership/context that is unsupported.
- Source issue or work plan (adopter's own ID, if any): LISS-0511 / WP-0128
- Status: applied

## Lesson

- Date: 2026-09-03
- Class: phase-acceptance-boundary
- Pattern: a canonical consumer migration can appear successful for supported
  projections while an unsupported semantic family still produces a partial
  artifact through a compatibility path.
- What later design or implementation must do: include an explicit unsupported
  acceptance scenario for each consumer migration and verify atomic,
  provider-neutral rejection before declaring the boundary complete.
- Source issue or work plan (adopter's own ID, if any): LISS-0503 / WP-0107
- Status: applied

## Lesson

- Date: 2026-08-28
- Class: review-boundary-observability
- Pattern: a safe internal classification API was integrated into a command,
  but the command discarded the disposition metadata needed for human review.
  Unit tests therefore passed while the operational review boundary remained
  opaque.
- What later design or implementation must do: define and test the observable
  command/report contract separately from the pure classifier, preserving
  classification, reason, and source path for every reviewed record.
- Source issue or work plan (adopter's own ID, if any): LISS-0473 / WP-0090
- Status: applied

## Lesson

- Date: 2026-08-26
- Class: other
- Pattern: two local issues shared one LISS ID. Filename uniqueness is not
  the same as ID uniqueness; skipped numbers must stay unused.
- What later design or implementation must do: assign the next free ID only
  after listing existing `docs/issues/LISS-*` files and their metadata IDs.
  Do not reuse a skipped or colliding number. If a collision is found, keep
  the earlier claim on the ID and renumber the later file.
- Source issue or work plan (adopter's own ID, if any): LISS-0024
- Status: applied

## Lesson

- Date: 2026-09-08
- Class: coverage-authority-boundary
- Pattern: a completed representation or small demonstration can be mistaken
  for complete scientific workflow coverage; importing richer metadata can
  also accidentally create a second executable semantic authority.
- What later design or implementation must do: separate metadata authority,
  source-derived execution meaning, profile-specific capability, and scientific
  validation. Track each domain's positive execution and neighboring rejection
  evidence; keep successor scope distinct from completed example migrations.
- Source issue or work plan: LISS-0514 / WP-0131
- Status: applied in design; implementation application remains per phase gate

## Lesson

- Date: 2026-12-18
- Class: copied-root-inventory-isolation
- Pattern: a test inventory assembled from the same declarations as its validator can pass while the real checkout fails.
- What later design or implementation must do: compare tracked and untracked test paths against an independent baseline plus reviewed additions. Exercise same-count substitutions as well as missing and extra paths.
- Source issue or work plan: LISS-0606
- Status: applied in LISS-0606 R3, verified against the real checkout and six inventory mutations

## Lesson

- Date: 2026-12-22
- Class: coverage-authority-boundary
- Pattern: a restored environment and a broad exception match can both pass without checking the intended condition during the call.
- What later design or implementation must do: observe scoped state inside the real call, pair negative cases with a valid input on the same route, and challenge rejection checks with an unrelated error.
- Source issue or work plan: LISS-0606 R7
- Status: applied in R7 Phase 1 R1/R2, verified with 18 negative controls

## Lesson

- Date: 2026-12-24
- Class: historical-audit-input-generations
- Pattern: adding legitimate files to a live source or test tree can block an inherited audit at its fixed inventory or copy setup before it reaches the behavior it protects. Copying live files indiscriminately into an old parent mixes generations.
- What later design or implementation must do: inventory the live delta against a fixed Git tree before changing an inherited audit. Classify each read as live, historical, or an explicitly staged copy. Validate live bytes before using fixed historical evidence, and exercise both the old and live positive cases and unknown, missing, and mutated inputs. Keep the audited child selection and observed behavior visible.
- Source issue or work plan: LISS-0607 / WP-0177
- Status: applied in the J01–J08 design; execution evidence pending.

## Lesson

- Date: 2026-12-25
- Class: shared-fixture-consumer-coverage
- Pattern: a correction to one test's staged tree was verified only on the files being edited; another file using the same staging function failed, and was found only by the full suite.
- What later design or implementation must do: when a shared staging or fixture function (or the helpers it copies) changes, search every consumer of that function, fix at the shared function, and include all consuming files in the focused run.
- Source issue or work plan: LISS-0607 / WP-0177
- Status: applied (copy moved into the shared function; full suite passed)

## Lesson

- Date: 2026-12-26
- Class: pre-merge-record-and-decision-check
- Pattern: a pull request was merged while the Issue status still described the state before commit and CI, and while a follow-up marked "decide before merge" was undecided. Mentioning the open item and then merging did not settle it.
- What later design or implementation must do: before merging, confirm that the Issue and work-plan status describe the change being merged, and search the review records for items due before merge. Put each undecided one to the human as a question and wait for the answer.
- Source issue or work plan: LISS-0607 / WP-0177
- Status: applied before merging PR #644 (LISS-0610): the Issue status was updated first, and no item was due before the merge.

## Lesson

- Date: 2026-12-29
- Class: changing-an-operation-needs-every-lowering-path
- Pattern: a change to what an operation does with its operand was checked
  against the direct call forms only. Another construct that lowers to the
  same operation regressed while every blocking suite passed. The fix for it
  then went past the approved wording before approval was asked again.
- What later design or implementation must do: at design intake, list every
  source form that reaches the changed operation (block bodies, function
  bodies, bare statements, repetition) and probe each before and after. When
  the fix needs a rule wider than the approved one, ask before implementing it.
- Source issue or work plan: LISS-0612 and LISS-0613.
- Status: open. Recurred in LISS-0614 step 1: a form was reported as handled
  without being run (scaled projection), and a binding read of a moved name was
  found only at review. Recurred in LISS-0627: a rejection was keyed on one
  source spelling and the other spellings were probed only at Phase 3 review.

## Lesson

- Date: 2026-12-30
- Class: approval-and-record-before-observation
- Pattern: tests offered for Red approval had a wrong precondition or expected
  value, including a guard committed while failing and an assertion that held
  because the code under test never ran. Separately, records stated results,
  causes and counts that had not been run or counted. Each was found only later
  and needed correction or a further approval.
- What later design or implementation must do: before asking for Red approval,
  run every new test and state from the output why each Red one fails and why
  each guard passes; show that an asserted absence is caused by the code under
  test. Write into a record only what was run or counted.
- Source issue or work plan: LISS-0614
- Status: open

## Lesson

- Date: 2027-01-01
- Class: record-planning-size-before-design
- Pattern: an issue opened as a found defect went through design and every
  phase without a planning size, so the planning record that a size of `M` or
  larger requires was never written. Nothing checked for it until completion.
- What later design or implementation must do: at design intake for an existing
  issue, confirm it states a planning size. When the size is `M` or larger,
  link the AI planning record before asking for Red approval.
- Source issue or work plan: LISS-0627
- Status: open

## Lesson

- Date: 2027-01-01
- Class: shortcut-path-checks-its-precondition-at-every-entry
- Pattern: a faster execution path that does only part of the work had a stated
  precondition, and only some of its callers checked it. The others dropped
  work without any diagnostic, and every blocking suite passed.
- What later design or implementation must do: when adding or changing a caller
  of a partial execution path, list all callers and show how each meets the
  precondition; compare the shortcut with the full path over programs that
  break the precondition.
- Source issue or work plan: LISS-0629
- Status: applied (every caller checks the rule)
