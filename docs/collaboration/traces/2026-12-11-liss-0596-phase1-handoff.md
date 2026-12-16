# Agent Handoff — LISS-0596 Phase 1 Red corrections

## Current State

- Current phase: Phase 1 Red review pending AI acceptance.
- User request: continue the behavior-preserving LISS-0596 source decomposition
  under the approved refactor-autonomy lane.
- Scope: TypeChecker/Parser refactor only after Phase 1 acceptance and renewed
  Phase 2 review.
- Out of scope: product source changes, delivery, and any unapproved inherited
  LISS-0590 file edits.

## Completed

- Artifacts created or changed: accepted shared-helper import Phase 0 and
  execution records; method-hash investigation and Phase 1 execution records;
  test/support relative-import and hash-map negative controls. The baseline
  fixture was restored unchanged after identifying a CPython-version mismatch.
- Decisions captured: human accepted the `_call_op_name` import Phase 0
  amendment and authorized investigation of the apparent hash issue. The
  proposed baseline rewrite was superseded after cross-version verification.
- Verification: focused LISS-0596 was 92 passed / 10 expected structural Red;
  inherited 807/807; all-blocking 3,628/3,628; spec 161/161; lifecycle and
  targeted diff checks passed under CPython 3.12.6 / pytest 9.0.3. No product
  source or LISS-0590 file changed.

## Changed Files

- Phase 0/execution artifacts and LISS-0596 Issue, spec, WP, Active-Red and
  trace status records.
- `tests/fixtures/liss_0596/baseline.json`
- `tests/liss_0596_guard_support.py`
- `tests/test_liss_0596_residual_body_split_red.py`
- Pre-existing dirty files elsewhere in the worktree were not changed as part
  of this handoff.

## Context Ledger

- Included: LISS-0596 accepted design and human refactor-autonomy grant;
  immutable facade snapshots; LISS-0590 actual inherited reader and its pinned
  operator fixture; exact test result.
- Omitted: WP-0175 repair and product implementation.
- Assumptions: none beyond exact source/fixture hashes in the repository.
- Open decisions: AI-delegated Phase 1 acceptance, then renewed Phase 2 review.
- Review isolation: same_context per runtime-routing and existing Phase 1
  review records.
- Implementation isolation: host.
- Requested model identifiers: none; use host capability class.

## Next Safe Action

- Complete same-context Phase 1 review and record AI acceptance under the
  human LISS-0596 refactor-only grant. Then review and renew Phase 2 against
  the accepted test/support hashes.

## Blockers

- LISS-0590 recorded AST hash and the AST computed from its SHA-pinned fixture
  differ. Two LISS-0596 inherited-reader C08 cases stop at this assertion.
- The two proposed LISS-0590 files are outside the currently accepted Phase 1
  path set.
