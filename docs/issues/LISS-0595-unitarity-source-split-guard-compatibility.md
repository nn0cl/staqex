# LISS-0595: Unitarity source-split guard compatibility

## Metadata

- Local issue ID: LISS-0595
- GitHub issue: none; local planning
- Status: S12/S13 final worktree verification passed; commit-SHA verification and delivery remain pending separate authorization
- Phase: Final verification for S12/S13
- Type: exact-source successor compatibility for inherited read-only guards
- Priority: blocks LISS-0594 Phase 2 Green
- Initial planning size: L
- Current planning size: L
- Reclassification reason: multiple historical guard consumers and copied-root shapes
- Owner/agent: Codex host / Adjudicator
- Related branch: `codex/liss-0594-unitarity-family-design`
- Specification: [S01–S11](../specs/unitarity-source-split-guard-compatibility.md)

## Summary

The accepted LISS-0594 source decomposition changes the bytes of
`compiler/staqex/unitarity_check.py` and adds successor implementation modules.
The inherited LISS-0591, LISS-0592 and LISS-0593 consumers currently treat the
pre-split facade bytes and production path set as immutable. They therefore
reject the approved source movement when exercised on copied roots.

This issue defines an exact, additive compatibility boundary for the
LISS-0594 post-split source shape. Historical snapshots, baseline hashes,
semantic cohorts, and their negative controls remain immutable. Phase 1 Red is accepted at the S08, G01, and G05 corrected artifact SHAs. The separately approved Phase 2 Green implementation is in progress; inherited O07 consumers remain blocking, and historical fixture bytes stay fixed.

The later bounded F09/G07 and R06 Phase 1 corrections are separately gated.
The R06 corrected artifact was reviewed and accepted at SHA
`0fcf3061664ea4a4ea698113fba3a145d8e367d4f268c391ac562015eee0c360` and is
recorded as accepted on 2026-12-03. Its copied-root consumers pass. Phase 2
resumed under the existing approval, then found that accepted LISS-0594 S05
expects `production_paths()` to return the combined inventory while R06
requires its historical return value. A one-line implementation trial was
reverted. Phase 2 is paused pending the separate [S05/R06 alignment request](../collaboration/reviews/2026-12-03-liss-0594-s05-r06-contract-alignment-request.md).

The Adjudicator approved that bounded S05 Phase 1 correction on 2026-12-03.
The corrected test expects the historical `production_paths()` result and
checks the exact six successors through `unitarity_source_paths()`. Same-
context review is recorded at SHA
`1e40392f719281382924a6a6369d62d01e7f1e576aecb9da6439ac094a69fac8`.
LISS-0594 focused module: 34 passed / 1 expected Red; adjacent tests: 15
passed; inherited LISS-0591/0592/0593 suites: 341 passed / 1 known G05
mismatch. Static checks passed. The Adjudicator accepted the exact S05 artifact
on 2026-12-03; GU01 was reconciled to this digest per S09. Phase 2 resumed.
The same-context [S05/R06 Phase 1 review](../collaboration/reviews/2026-12-03-liss-0594-s05-r06-red-review.md)
is recorded.

The subsequent Phase 2 root-blocking run ended with 3,463 passed, 9 deselected,
10 failures and 142 errors in 449.92s. A representative traceback shows that
the shared `copy_parser_dependencies()` now adds six Unitarity modules to
parser-only temporary roots and then rejects them for lacking the facade.
The bounded [copy-helper scope correction request](../collaboration/reviews/2026-12-03-liss-0595-copy-helper-scope-correction-request.md)
is pending approval; Phase 2 is paused again.

## Acceptance Notes

- Scope approval / Phase 0 design start: explicitly approved 2026-12-01.
- Phase 0 acceptance: Adjudicator explicitly accepted the exact S01–S11
  proposal on 2026-12-01. This accepts the design only.
- Phase 1 Red execution: explicitly approved 2026-12-01 for S01–S11
  acceptance tests and Active-Red/review records. It does not authorize
  implementation or historical fixture edits.
- Phase 1 Red acceptance: Adjudicator accepted the initial reviewed cohort on
  2026-12-01. Accepted test SHA-256:
  `df2cc4c352df76724bfb8503a9ca70295b24380b33a2e1cd0479cf20e913862d`.
  A later S08 test defect required an explicitly approved limited correction;
  the corrected cohort was accepted on 2026-12-01 at SHA-256
  `a7e802298eb09573d1e956823ec94257cc90f38567866d443199d921c1a0926c`.
  Following S09, GU01 was reconciled to that corrected digest.
- Phase 2 Green/implementation: separately approved on 2026-12-01 for S01–S11.
  That approval remains recorded and resumed after acceptance of the current
  copied-root Phase 1 correction. The 16 inherited O07 consumer failures
  remain blocking until implementation and verification.
- Corrected Phase 1 test acceptance: Adjudicator explicitly accepted SHA-256
  `a7e802298eb09573d1e956823ec94257cc90f38567866d443199d921c1a0926c` on
  2026-12-01. GU01's exact follow-on digest now matches that accepted artifact.
- A Phase 2 consumer run exposed a conflict between the required live
  LISS-0590 reader delegation and LISS-0593 G01's fixed digest for that live
  support carrier. The Adjudicator authorized a Phase 1 Red correction limited
  to that G01 assertion on 2026-12-01. The corrected G01 candidate is reviewed
  at SHA-256 `d96930f87ca4c7482597159391e2f81bc3a6f37ed909c48f38dac781b510e52d`;
  the Adjudicator accepted this exact artifact on 2026-12-01. LISS-0593 G05's
  separate exact-carrier mismatch was authorized for a bounded Phase 1
  correction on 2026-12-03. Its reviewed candidate SHA is
  `afaaf7f49526daae360aeae6ff4473a29684564014c0cb894db4d9ebbbe13826`;
  the Adjudicator accepted this exact candidate on 2026-12-03. Phase 2
  implementation resumed under its separately recorded approval.
- A source-shape probe during Phase 2 found that B03/B07 and R06 dependency
  roots contained the modified facade but not its six successors, and the
  F09/G07 staged 0590 carrier lacked the accepted facade projection. A
  bounded S07/G01/G05 Phase 1 correction was approved on 2026-12-03 and
  reviewed at test SHA `9d51a97169c5b68fabdd0fb4ab31576470a3cf0727a66d941ee5d72bfa0a553c`;
  the Adjudicator accepted this exact artifact on 2026-12-03. Phase 2
  implementation resumed under the existing approval.
- The accepted G05 correction reduced the identical inherited consumer command
  from 324 passed / 18 failed to 326 passed / 16 failed. G01 and G05 now pass;
  the remaining failures are the O07 historical-facade consumer cases. A
  copied-root probe showed that the LISS-0591/0592 dependency roots contain the
  modified facade but omit the six declared successor modules, while the
  LISS-0593 full-root contains the exact seven-file post shape. The staged
  LISS-0590 carrier in that full-root also lacks the approved facade delegate.
  A bounded S07/G01/G05 Phase 1 correction request is recorded at
  `docs/collaboration/reviews/2026-12-03-liss-0595-copied-root-composition-correction-request.md`;
  Phase 2 is paused pending that distinct test approval.
- Phase 2 implementation added the exact six-successor copying to
  `copy_parser_dependencies`; the selected B03/B07/R06/F09/G05/G07 run is now
  13 passed / 4 failed. B03/B07, R06, and G05 pass. F09/G07 pre/post still
  fail because `full_guard_root` replaces the live LISS-0591 support carrier
  with the LISS-0593 projection, which does not contain the accepted LISS-0595
  source projection. A read-only probe confirms the staged helper lacks
  `unitarity_source_shape` while the live helper has it. A bounded F09/G07
  Phase 1 correction request is recorded at
  `docs/collaboration/reviews/2026-12-03-liss-0595-f09-g07-composition-correction-request.md`;
  no further Phase 2 changes are proceeding pending that gate.
- The Adjudicator then approved a bounded R06 Phase 1 correction on
  2026-12-03. The staged projection now returns the unchanged historical
  production inventory while validating the exact union with the six successor
  paths and exposing those successors separately. Its stale-post negative
  control uses independently pinned bytes. Same-context review found no
  remaining issue in the Phase 1 artifact. Focused checks: 10 passed / 1
  expected G05 Red. Inherited LISS-0591/0592/0593 guard suites: 341 passed / 1
  failed at the same G05 exact-byte assertion in 95.12s. Ruff, Active-Red,
  document lifecycle, and `git diff --check` pass. Review summary:
  `docs/collaboration/reviews/2026-12-03-liss-0595-r06-inventory-red-review.md`.
  Artifact SHA `0fcf3061664ea4a4ea698113fba3a145d8e367d4f268c391ac562015eee0c360`
  was accepted by the Adjudicator on 2026-12-03; Phase 2 then resumed and
  encountered the separate S05 conflict recorded below.
- The Adjudicator accepted the R06 Phase 1 artifact SHA
  `0fcf3061664ea4a4ea698113fba3a145d8e367d4f268c391ac562015eee0c360` on
  2026-12-03. After Phase 2 resumed, focused LISS-0594 behavior tests exposed
  the accepted S05 expectation conflict: 49 passed / 1 failed with the R06
  historical return contract. That one-line trial was reverted; focused test
  rerun of S05 passes, while the original R06 consumer still fails against the
  live expanded return. No historical tests or fixtures were changed. The
  separate bounded S05 correction request is awaiting Adjudicator approval;
  no Phase 2 implementation continues until that gate is resolved.
- Proposed exact post-split paths, subject to later Phase 2 review: the
  existing `compiler/staqex/unitarity_check.py` facade and the current six
  `compiler/staqex/unitarity_*.py` implementation modules: `unitarity_ast.py`,
  `unitarity_closed.py`, `unitarity_expression.py`, `unitarity_lineage.py`,
  `unitarity_operators.py`, and `unitarity_transparency.py`.
- Observed inherited consumer failures in the first Phase 2 broad run:
  LISS-0591 B03/B07 copied-root matrix (8 variants), LISS-0592 R06 (4 shape
  variants), and LISS-0593 F09/G07 (4 pre/post variants). Assertions reject
  the changed facade bytes or the added source paths through the frozen
  production inventory. No historical guard, fixture, or assertion has been
  edited.
- The exact final successor hashes must be pinned only after the LISS-0594
  source implementation is reviewed and stable. The current uncommitted
  candidate hashes are not accepted evidence.
- The corrected LISS-0594 Phase 1 test file is the already-declared follow-on
  path; this issue proposes no second test path. GU01's accepted artifact
  digest must be reconciled after human acceptance of the corrected test.
- Phase 0 acceptance, Phase 1 Red execution, corrected-test acceptance,
  Phase 2 implementation, and Phase 3 review are distinct gates.

## Dependencies

- Parent: [WP-0175](../work-plans/WP-0175-source-responsibility-inventory.md)
- Depends on: [LISS-0594](LISS-0594-unitarity-check-family-separation.md) corrected Phase 1 acceptance and reviewed source shape
- Blocks: LISS-0594 Phase 2 Green acceptance and final inherited-guard verification
- Related: [LISS-0594 U01–U10/GU01–GU09](../specs/unitarity-check-family-separation.md)

## Adjudicator Decision Points

1. Accept the corrected Phase 1 Red artifact at SHA-256
   `a7e802298eb09573d1e956823ec94257cc90f38567866d443199d921c1a0926c`.
   The existing Phase 2 approval remains scoped to S01–S11, but implementation
   is blocked until this re-acceptance.

## Context

- Included: exact read-only hash and path inventories, immutable historical
  source snapshots, LISS-0591 B03/B07, LISS-0592 R06, LISS-0593 F09/G07,
  copied-root source shapes, actual source import consumers, and the exact
  declared LISS-0594 follow-on test path.
- Omitted: changing any unitarity criterion or diagnostics; rewriting prior
  fixtures/baselines; broadening predecessor cohorts; unrelated test paths;
  changing source implementation; commit or remote delivery.
- Assumptions: LISS-0594's accepted Phase 2 implementation remains a
  behavior-preserving split behind `check_unitarity`. If review changes its
  exact module inventory, S02 and the Red test plan must be revised before
  test acceptance.

## AI Planning Records

### AIP-0595-001

- Status: proposed
- Created by:
  - Agent/environment: Codex host, local repository
  - Model as displayed: not exposed in task context
  - Reasoning setting as displayed: not exposed in task context
  - N/A reason: host context does not expose these values
- Created at: 2026-12-01
- Planning size: L
- Intended execution route: host; same-context review under live routing
- Intended scope: exact source-compatibility evidence, Phase 1 Red tests, and review record
- Estimated token range: 5,000–9,000
- Estimated token midpoint: 7,000
- Token metric: unavailable
- Estimation basis: three inherited guard families, exact source inventories,
  and pre/post copied-root test plan
- Assumptions: no guard or test implementation is authorized by Phase 0 design start
- Confidence: medium
- Revises: none
- Revision reason: none
- Superseded by: none

## References

- [LISS-0594 source split](LISS-0594-unitarity-check-family-separation.md)
- [Phase 1 review packet](../collaboration/reviews/2026-12-01-liss-0594-phase1-red-review.md)
- [Phase 2 guard-boundary handoff](../collaboration/handoffs/2026-12-01-liss-0594-phase2-guard-boundary.md)
- [Phase 2 implementation trace](../collaboration/traces/2026-10-23-liss-0594-unitarity-family-design.md)

## Work Notes

- The historical fixture digests and raw evidence remain authoritative for
  each frozen predecessor snapshot. The new successor artifact requires its
  own explicitly reviewed evidence; it must not replace the predecessor hash.
- Static inventory proves only discoverable consumers. Dynamic and external
  consumers remain an explicit limitation.

## Verification

- Phase 0: static inspection of guard source, fixtures, consumer tests, and
  current proposed source inventory. No test or product files changed under
  this issue's guard boundary.

## Phase 2 verification plan

- Focused acceptance and source consumers:
  `python3.12 -m pytest -q tests/test_liss_0594_unitarity_family_red.py
  tests/test_liss_0411_static_operator_resolution_red.py
  tests/test_liss_0436_evolve_times_block_transparency_red.py
  tests/test_liss_0376_unitarity_superpose_dispatch_red.py`.
- Actual inherited copied-root suites:
  `python3.12 -m pytest -q tests/test_liss_0591_guard_migration_red.py
  tests/test_liss_0592_guard_migration_red.py
  tests/test_liss_0593_guard_composition_red.py`.
- Repository blocking root suite, matching CI: obtain ignore arguments from
  `python3.12 scripts/check-test-lifecycle.py --pytest-ignore-args`, then run
  `python3.12 -m pytest tests/ -q` with those arguments. Also run
  `python3.12 tests/spec_verification/run_all.py`, Active-Red lifecycle,
  document lifecycle, syntax/format checks for touched Python files, and
  `git diff --check`.
- Report focused, consumer, adjacent, root, and spec results separately.
  Root suite must pass before Phase 2 Green; all commit-SHA reruns remain a
  later gate. Capture the known O07 failure IDs separately from new/resolved
  failures and record tested SHA/tree state and runtime.

## Phase 2 implementation start — 2026-12-01

- Approval: Adjudicator approved Phase 2 Green/implementation on 2026-12-01;
  this approval remains scoped to S01–S11 after the accepted S08 and G01 test
  corrections. Execution is blocked until the independent G05 boundary is
  dispositioned.
- Starting tree: dirty worktree at HEAD
  `3a2b0bf71528108085ebdce8ce053d647fd5a330`; active LISS-0594 split changes
  are already present. LISS-0595 implementation edits must remain confined to
  live guard/support consumers and exact O07 successor-path composition.
- Initial implementation boundary from accepted tests and consumer review:
  LISS-0591 support validates the exact pre/post Unitarity source shape and
  exposes historical facade bytes plus successor bytes; LISS-0590 readonly
  composition delegates the frozen facade read; the live LISS-0590 O07
  ownership consumer admits only the exact six added successor paths through
  an explicit `carrier_after` projection. Historical evidence and fixture
  bytes stay unchanged.
- Tests remain unchanged at accepted SHA
  `a7e802298eb09573d1e956823ec94257cc90f38567866d443199d921c1a0926c`.

## Phase 1 Red execution record — 2026-12-01

- Approval: Adjudicator authorized S01–S11 Phase 1 Red execution on
  2026-12-01. Implementation permission: no. Post-review requirement: human
  acceptance of this exact test artifact before Phase 2.
- Changed test artifact: the already-declared
  `tests/test_liss_0594_unitarity_family_red.py`; SHA-256
  `df2cc4c352df76724bfb8503a9ca70295b24380b33a2e1cd0479cf20e913862d`.
  The corrected candidate SHA-256 is
  `a7e802298eb09573d1e956823ec94257cc90f38567866d443199d921c1a0926c`.
  Active-Red entries cover its nine intended failing node IDs. The test also
  pins the provisional exact successor source map and enumerates private
  helper import edges.
- No support, carrier, production source, or fixture was changed for LISS-0595.
- Focused suite: 26 passed, 9 expected Red in 2.21s. The nine failures are
  historical facade projection (1), exact successor production inventory
  (1), and changed-byte rejection for each of the seven pinned successor
  paths (7). The pre/post shape check and missing-file controls pass.
- Actual inherited consumer suites:
  `python3.12 -m pytest -q tests/test_liss_0591_guard_migration_red.py
  tests/test_liss_0592_guard_migration_red.py
  tests/test_liss_0593_guard_composition_red.py --tb=short`:
  326 passed / 16 failed in 87.21s. All 16 failures are the same known
  LISS-0590 O07 frozen-facade SHA assertion reached through B03/B07, R06,
  F09, and G07 copied-root consumers. No new failure category appeared.
- Environment: dirty worktree at HEAD
  `3a2b0bf71528108085ebdce8ce053d647fd5a330`, macOS 27.2.0 arm64,
  CPython 3.12.6, pytest 9.0.3. The 16 inherited failures match the already
  documented guard boundary; this is focused Phase 1 evidence, not all-blocking
  verification.
- S06 is additionally covered by the existing LISS-0594 facade/pipeline and
  diagnostic tests in this same declared module. S09's single follow-on path
  controls remain present and passing. No predecessor test IDs, manifests,
  snapshots, or semantic cohorts were changed.
- GU01's digest was reconciled after the initial acceptance. This S08
  correction changes the test artifact again, so the corrected digest remains
  pending human acceptance; no historical fixture or cohort digest changed.
- Reviewer disposition: same-context review passed for the bounded Red cohort;
  see [review packet](../collaboration/reviews/2026-12-01-liss-0595-phase1-red-review.md).
- Prior acceptance: Adjudicator accepted the initial Phase 1 Red cohort on
  2026-12-01, SHA-256
  `df2cc4c352df76724bfb8503a9ca70295b24380b33a2e1cd0479cf20e913862d`.
- S08 correction: the accepted test had asserted normalized return bytes after
  mutation rather than rejection. The Adjudicator authorized the limited test
  correction on 2026-12-01. The corrected assertion requires
  `readonly_bytes` to raise `AssertionError`; same-context review passed at
  SHA-256 `a7e802298eb09573d1e956823ec94257cc90f38567866d443199d921c1a0926c`.
- Focused corrected run: 26 passed / 9 expected Red. Actual inherited consumer
  suites: 326 passed / 16 failed in 88.49s; all 16 remain the known O07 frozen
  facade SHA assertion. Ruff and diff checks passed.
- Phase 2 Green implementation is now in progress under the existing S01–S11
  approval. No Green claim, commit, or remote delivery is made yet.

## Copied-root helper scope correction — Phase 1 Red review (2026-12-03)

- Approval: Adjudicator approved the bounded Phase 1 Red correction on
  2026-12-03. Scope is limited to the existing
  `tests/test_liss_0593_guard_composition_red.py` path. Implementation
  permission: no. Human acceptance of the reviewed test artifact is required
  before Phase 2 resumes.
- New test:
  `test_g05_copy_parser_dependencies_projects_only_matching_unitarity_shape`
  exercises parser-only, pre-split facade, and exact post-split facade roots.
  It requires the helper to return without orphan successor files for the
  first two shapes and to copy all six exact successors for the post-split
  shape. Existing test IDs and historical fixtures remain unchanged.
- Active-Red entries cover only the parser-only and pre-split expected failures.
- Focused test: 2 expected Red / 1 pass. Composition module: 237 passed / 2
  expected Red. Inherited LISS-0591/0592/0593 suites: 343 passed / 2 expected
  Red. Both failures are the new cases and reproduce the unconditional copy
  followed by post-shape assertion; no other failure appeared in these runs.
- Static checks: Ruff passed; `git diff --check` passed. The initial Active-Red
  lifecycle run found a phase mismatch; metadata is aligned to
  `Phase 1 Red correction` and lifecycle is being rerun.
- Test artifact SHA-256:
  `2669f7a75ea919aec8d9e76de2b6669025879892f41bfeebc63f905c5d67d5d0`.
  Tree is dirty at HEAD `3a2b0bf71528108085ebdce8ce053d647fd5a330`; this is
  pre-acceptance Red evidence, not Green or all-blocking verification.
- Same-context review: passed; see the linked review summary. Next gate:
  Adjudicator acceptance of this exact test SHA. After acceptance, run the
  post-review focused, consumer, and root blocking checks before resuming
  implementation.

## Live-helper test alignment — follow-up Phase 1 correction reviewed (2026-12-04)

- The copied-root correction at SHA
  `2669f7a75ea919aec8d9e76de2b6669025879892f41bfeebc63f905c5d67d5d0` was
  accepted. During Phase 2, the test was found to execute a generated candidate
  helper instead of the live `tests.liss_0591_guard_support` module. This makes
  the accepted test unable to observe changes to the actual shared copier.
- A bounded follow-up Phase 1 correction was approved in
  [the Adjudicator request](../collaboration/reviews/2026-12-03-liss-0595-live-copy-helper-red-correction-request.md).
  It changes only the helper binding in the existing test, preserving its node
  ID, three shape cases, and assertions. The test-only correction is now
  reviewed; no Phase 2 implementation change from the earlier trial remains.
- The post-acceptance root run recorded 3,464 passed, 11 deselected, 10 failed,
  and 142 errors in 447.18s. Failure categories match the prior root run; the
  two new cases were deselected as Active-Red. Phase 2 remains paused pending
  acceptance of the live-helper test correction.

The Adjudicator approved the bounded correction on 2026-12-04. The single
helper binding now imports the live `tests.liss_0591_guard_support` module;
test node ID and three shape scenarios are unchanged. Same-context review
passed at SHA
`ea6a4540bcb9e0520ef449b318997194ad77f40715a2ac128066336cdb3f0a3a`; see
[review summary](../collaboration/reviews/2026-12-04-liss-0595-live-copy-helper-red-review.md).
Exact selector: 2 expected Red / 1 pass; composition suite: 237 passed / 2
expected Red; inherited suites: 343 passed / 2 expected Red. Ruff, lifecycle,
document lifecycle, and diff checks passed. The next gate is Adjudicator
acceptance of this exact test SHA. Implementation permission remains no until
acceptance and the required post-review checks.
Reverting only the helper-binding line in memory reproduces the prior accepted
SHA `2669f7a75ea919aec8d9e76de2b6669025879892f41bfeebc63f905c5d67d5d0`.

The Adjudicator accepted the exact follow-up Phase 1 test SHA
`ea6a4540bcb9e0520ef449b318997194ad77f40715a2ac128066336cdb3f0a3a` on
2026-12-04. This is test acceptance only. Phase 2 remains paused until the
required post-review focused, consumer, root blocking, spec, and lifecycle
checks are rerun and compared with the recorded failures.

## Candidate byte projection — Phase 1 correction proposed (2026-12-04)

- The accepted live-helper test exposed a G05 coupling: the exact-byte test
  generates the expected LISS-0591 support carrier using
  `g_liss0595_support()`. A Phase 2 trial made the three direct behavior cases
  pass, but G05 then failed because its generator still emitted unconditional
  successor copying. The implementation trial was reverted.
- A bounded Phase 1 correction is proposed in
  [the projection request](../collaboration/reviews/2026-12-04-liss-0595-live-helper-projection-red-correction-request.md).
  It updates the candidate generator in the existing test module and registers
  its existing exact-byte node as Active-Red. No test or implementation edit
  for this correction has been made.
- The accepted live-helper artifact's post-review root baseline is 3,464
  passed, 11 deselected, 10 failed, 142 errors. Exact baseline IDs are stored
  outside the repository at
  `/private/tmp/liss-0595-phase1-live-helper-post-review-baseline.json`;
  JUnit XML is `/private/tmp/liss-0595-live-helper-pre-green.xml`.

## Process Review

- Outcome: not yet
- Lesson written: not applicable
- Template-feedback path: none
