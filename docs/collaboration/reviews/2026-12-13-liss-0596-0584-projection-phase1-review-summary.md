# Review Summary — LISS-0596 LISS-0584 projection correction

## Review packet

- Scope: test-support-only correction of LISS-0596's predecessor facade
  projection and exact historical carrier registration.
- Canonical artifacts re-read: LISS-0596 Phase 0/grant, the 0584 projection
  Phase 0 amendment and Phase 1 execution record, the Phase 2 renewal packet,
  modified support files, LISS-0584 mutation controls, and deterministic
  verification output.
- Exact support paths changed by this correction:
  `tests/liss_0590_guard_support.py`,
  `tests/liss_0593_guard_support.py`, and
  `tests/liss_0596_guard_support.py`. Existing test modules, fixtures,
  baseline bytes, product source, and accepted assertions were not changed by
  this correction.

## Findings and dispositions

- **LISS-0584 mutated ASTs were rejected as invalid successors — fixed.** The
  default predecessor projection remains strict. The explicit mutation path
  first validates the live successor with `source_shape`, then projects the
  validated tree and carries the caller's class-member AST delta. The actual
  LISS-0584 consumer opts into this path only after confirming that its source
  bytes equal the validated live facade.
- **Mutated bodies, signatures, and new class bindings could be lost — fixed.**
  Changed AST fields and added/removed class members are carried into the
  historical view so the existing unrelated-body, signature, and new-state
  controls remain observable. The accepted numeric-body control retains its
  existing normalization.
- **Inherited readers rejected the revised support bytes — fixed.** The
  LISS-0593 carrier table pins only the exact revised LISS-0590 SHA-256
  `a028b86aed43cdb5acb2473313ad65412bb143de2b77e58d980b9a01f7928e15`.
  No wildcard, fallback, snapshot rewrite, or relaxed hash validation was
  introduced.
- **Scope and coverage — preserved.** All support paths are in the accepted
  Phase 1 inventory. The original failing controls and carrier readers pass
  without test-file edits. No product behavior changed.

## Verification

- LISS-0584 boundary file: **6 passed**.
- LISS-0596 focused: **109 passed**.
- Previously failing carrier-consumer nodes: **6 passed**.
- Inherited LISS-0590–0594 cohort: **807 passed**.
- Spec compliance: **161/161**.
- Active-Red lifecycle, document lifecycle, invisible-Unicode scan (2,842
  text files), compileall, and `git diff --check`: passed.
- Root all-blocking after the final correction: **not run yet**. The prior
  pre-correction run was 3,734 passed / 3 failed. The three LISS-0584 nodes
  now pass individually and the inherited cohort is green. Root rerun is
  required in Phase 2 verification.

## Review route and phase decision

- Tested revision: dirty worktree based on HEAD
  `7a8a38c5802e7356f85119e3eca194802e3bfef0`; not a commit-SHA result.
- Environment: Darwin 27.2.0 arm64, CPython 3.12.6, pytest 9.0.3.
- Review isolation: `same_context`, weaker than `separate_context`; the
  reviewer re-read the amendment, support implementation, carrier projection,
  and deterministic results from disk. No separate-context route was
  available.
- Blockers: none for Phase 1 acceptance. Root all-blocking is required before
  Phase 2 result acceptance.
- AI-delegated decision: **Phase 1 correction accepted on 2026-12-13** under
  the human LISS-0596 refactor-only grant. **Phase 2 Green renewal is approved**
  again for the exact 17 production paths. No test, support, fixture, manifest,
  or additional product path may change during Phase 2. Phase 2 result review,
  Phase 3, final verification, and delivery remain distinct.
- Next action: run root all-blocking on the corrected dirty worktree, compare
  against 3,734/3 pre-correction, then produce the Phase 2 review.

## Evidence

- [Phase 0 amendment](2026-12-13-liss-0596-0584-projection-phase0-amendment.md)
- [Phase 1 execution](2026-12-13-liss-0596-0584-projection-phase1-execution.md)
- [LISS-0596 issue](../../issues/LISS-0596-typechecker-parser-residual-body-split.md)
