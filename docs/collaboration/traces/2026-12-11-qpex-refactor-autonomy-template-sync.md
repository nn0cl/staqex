# AI Work Trace: qpex refactor-autonomy template sync

## Request

- Date: 2026-12-11
- User request: reflect the latest accepted `llm-project-template` refactor-only
  policy in qpex, then resume LISS-0596 Phase 1 and continue within that task's
  authorized boundaries.
- Current phase: Architecture Path / collaboration-contract synchronization;
  LISS-0596 Phase 1 Red correction.
- Canonical issue/work plan: [LISS-0596](../../issues/LISS-0596-typechecker-parser-residual-body-split.md)
  and [WP-0176](../../work-plans/WP-0176-responsibility-split-batch-program.md).
- AI planning record: AIP-0596-001.

## Context Ledger

- Included: qpex accepted collaboration contracts, target-owned project
  conventions, template marker, updater, template main `863533828d81174b158b829e2860a3ccba25ae44`,
  qpex CI/architecture navigation, accepted LISS-0596 scope, Phase 1 request,
  and dirty-tree inventory.
- Omitted: WP-0175 defect work and any product-source change until corrected
  Red is reviewed and accepted.
- Assumptions: accepted template ADR 0020 and policy are authoritative; qpex
  project facts remain in `project-conventions.md`.
- Open decisions: the sync PR still requires explicit Adjudicator contract
  review and CI before merge. Those delivery gates do not block LISS-0596's
  in-scope Phase 1 work under the explicit task grant.

## Routing

- Model/assistant/tool: Codex host; deterministic tools for file sync,
  inventories, hashes and tests.
- Reason: the target contract sync needs boundary review; the refactor itself
  stays on the existing LISS branch.
- Privacy constraints: public repository collaboration and architecture docs.

## Decisions and grant

- The Adjudicator authorized the template rule adoption and continuation of
  LISS-0596 through its task-local phases on 2026-12-11.
- The Adjudicator clarified that structural refactoring and functional change
  use different approval axes. In-scope phase and implementation decisions
  are AI-delegated for this Issue; semantic/public-contract changes, unknown
  consumers, unexplained failures and scope expansion return to the human.
- The grant, exact production paths, approximately 300-line responsibility
  goal, exclusions, consumers, verification suites and expiry are recorded in
  the Issue and WP-0176. Commit/push/PR/merge remain outside the grant.
- Template ADR 0020 was previously accepted and merged in
  `llm-project-template` PR #45.

## AI Execution Records

### Template sync

- Source: template main `863533828d81174b158b829e2860a3ccba25ae44`.
- Target base: qpex main `d79fd9cf7eaaf705c5d97d76c2ec1a34657d10d4`.
- Result: synchronized template contracts, skills, ADR 0020, policy and helper
  tests while preserving qpex-specific CI jobs, ADR 0228 navigation, and
  intentionally compacted ADR history. CI received the new required-document,
  mirror, Unicode, template regression and traceability checks.
- The updater dry-run showed blanket overwrite would remove qpex kernel/spec
  jobs and target architecture navigation; exact preservation entries were
  added to `.collaboration-template-ignore`.
- The 21-case template regression initially exposed two adopter-ADR fixture
  collisions and one Git-object-copy setup error. With explicit approval, only
  `scripts/tests/support.py` fixture setup was corrected. The tests/assertions
  and 0099 collision control remained unchanged. Rerun passed 21/21; same-
  context review evidence is in the fixture-correction Review Summary.
- This focused suite does not substitute for qpex's application/root/spec
  blocking verification. The support-correction acceptance record remains
  separate from the LISS-0596 phase grant.

### LISS-0596 Phase 1 correction

- AI-delegated execution approval is recorded in the Issue, WP and exact
  C05/C10 request after all nine pre-edit hashes matched.
- Approved paths and expected Red counts are unchanged. Product-source edits
  are not authorized in this Phase 1 decision.
- Result/evidence: accepted in the
  [Phase 1 Review Summary](../reviews/2026-12-11-liss-0596-inherited-reader-phase1-review-summary.md).
  Focused: 73 pass / 7 expected Red; inherited cohort: 807 pass; all-blocking:
  3,628 pass; spec: 161/161; lifecycle/document checks and `git diff --check`
  pass. The test oracle now fails closed on invalid LISS-0596 successor trees
  while retaining partial historical-root compatibility.

### LISS-0596 Phase 2 shared-symbol renewal

- Same-context review re-read the corrected Phase 1 test/support hashes, the
  accepted Phase 0 shared-symbol owner map, the 17-path implementation request,
  current process lessons, and routing/readiness/verification policies.
- AI-delegated Phase 2 implementation approval is renewed only for the exact
  original 17 mutable production paths. Shared declarations move to the named
  existing family owners and old facades re-export identical objects; `Parser`
  remains the sole live cursor/state owner. `Ty` and `ParseError` retain their
  identity, facade-qualified class metadata, and serialization contracts.
- Review Summary: [LISS-0596 Phase 2 shared-symbol renewal](../reviews/2026-12-11-liss-0596-shared-symbol-phase2-renewal-review-summary.md).
- Product implementation may proceed inside that boundary. Tests, fixtures,
  manifests, guards, unrelated compiler paths, WP-0175 defects, and delivery
  actions remain excluded. Phase 2 result review, Phase 3, and final
  verification remain separate decisions.

### LISS-0596 Parser-registration Phase 1 correction and Phase 2 renewal

- The Adjudicator accepted the bounded Phase 0 amendment on 2026-12-11. The
  AI then approved test-only Phase 1 execution under the existing grant, limited
  to the test and support files.
- C05 now requires exactly one `_register_parser_constructor(Parser)` call
  immediately after the Parser facade class and validates missing, duplicate,
  wrong-target, wrong-argument and misplaced forms. Synthetic successor and
  predecessor projections compose/restore only this exact call.
- Review accepted the correction: focused LISS-0596 82 pass / 10 expected Red;
  inherited 807/807; all-blocking 3,628/3,628; spec 161/161; lifecycle, syntax
  and diff checks pass. No production source changed.
- AI-delegated Phase 2 implementation approval was renewed for the exact
  original 17 production paths against the accepted Phase 1 test/support hashes.
  Review Summary:
  [Phase 2 renewal](../reviews/2026-12-11-liss-0596-parser-registration-phase2-review-summary.md).
- Before source edits, inspection found `_call_op_name` has a function-local
  relative import that must gain one level in its accepted owner module. The
  accepted shared-symbol AST oracle currently rejects that necessary
  relocation. Phase 2 is paused; the bounded Phase 0 amendment request is
  [here](../reviews/2026-12-11-liss-0596-shared-helper-import-phase0-amendment-request.md).

## Verification

- Template sync checks: `git diff --check`, `.agents`/`.claude` skill mirror,
  document lifecycle, invisible-Unicode scan, shell syntax and template
  regression suite passed in the sync worktree. The regression runner reported
  21 passed, 0 failed/errors/skipped on macOS 27.2.1 arm64 / Python 3.15.2 at
  dirty sync HEAD `60638266e821afa9968ab273520199b2959ce345`.
- Those results are focused template-tooling evidence, not qpex all-blocking
  evidence. Qpex application/root/spec suites and current LISS Phase 1 checks
  are being run separately on the existing LISS branch.
- Final qpex sync delivery still requires CI on its final commit and explicit
  Adjudicator review of agent-contract changes.

## Changed Files

- Template-owned rules, ADR 0020, policy, skills and shared helper tests.
- Qpex-specific CI and ADR navigation integration.
- Fixture-correction request/Review Summary and support test setup.
- LISS-0596 grant and phase-status records; no product source has changed in
  the current Phase 1 correction.

## Next Safe Action

- The Adjudicator accepted the `_call_op_name` Phase 0 import amendment and
  method-hash investigation. Cross-version checks showed the original hashes
  are correct under CI-pinned Python 3.12.6; the attempted 3.14-derived fixture
  update was reverted. No LISS-0590 path changed.
- Under CPython 3.12.6, Phase 1 focused is 92 pass / 10 expected structural
  Reds; inherited is 807/807, all-blocking is 3,628/3,628, and spec verification
  is 161/161. Same-context review accepted Phase 1; the AI renewed Phase 2
  implementation approval for exactly the original 17 production paths. No
  product edits have started yet. See the
  [Phase 2 renewal Review Summary](../reviews/2026-12-11-liss-0596-phase2-renewal-after-method-hash-review-summary.md).
- For delivery, finish qpex CI and obtain the required Adjudicator review of
  the contract sync before merge. This does not add a human approval gate to
  each LISS-0596 structural phase.

## 2026-12-17 completion of the qpex sync

The preceding entries describe the December 11 worktrees. PRs #630 and #631
have since landed. The user reviewed the outstanding template changes and
requested cleanup, commit and merge. The delivery base is a798476c on main.
This is template maintenance under ADR 0008. No change to the upstream
template, compiler, legacy retention, external resources or product tests.

Use the existing qpex refactor policy and ADR 0020. Keep the later internal
ownership and private interface provisions in the root contract and companion
instructions. Align the remaining TDD, readiness, review, quality, and delivery
documents with delegated phase decisions. Preserve the 300-line goal and
responsibility-based exceptions. No new delegation for deletion or delivery.
Keep target-owned lessons and the ADR 0229 link.

The earlier checkout held pending CI and distribution-fixture work. Restore
the mirror, Unicode, regression and contract trace checks alongside the qpex
kernel and spec jobs. Keep the distribution tests intact. Use the reviewed
fixture snapshot and configure a local fixture identity after cloning because
a clone does not inherit the snapshot's local Git identity. The retired
test projection marker was moved outside the checkout and is not distributed.

Host implementation and same-context review, no independent agent.
Review evidence includes the [fixture decision](../reviews/2026-12-11-qpex-template-regression-fixture-correction-review-summary.md).
Check skill byte equality, lifecycle, invisible characters, template tests
without global Git identity, CI sanity, kernel and spec on the PR SHA.

Local verification on the delivery branch, macOS arm64 Python 3.12.6.
The uncorrected snapshot reproduced two update failures and one Git object
copy error. The existing correction plus clone-local fixture identity passed
21/21 with GIT_CONFIG_GLOBAL=/dev/null, including the deliberate ADR collision.
Both skill trees match byte for byte. Active Red, document lifecycle, coverage
ledger, and invisible Unicode checks passed. The qpex-specific authorization
boundaries in AGENTS, CLAUDE, Copilot, Grok and Cursor remain in effect.
