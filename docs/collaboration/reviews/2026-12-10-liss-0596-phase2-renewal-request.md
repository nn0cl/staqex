# LISS-0596 Phase 2 Green implementation renewal request

## Review target and decision

- Canonical specification: [LISS-0596 spec](../../specs/typechecker-parser-residual-body-split.md).
- Issue and plan: [LISS-0596](../../issues/LISS-0596-typechecker-parser-residual-body-split.md), [WP-0176](../../work-plans/WP-0176-responsibility-split-batch-program.md).
- Accepted Red evidence: [Phase 1 carrier-test Review Summary](2026-12-10-liss-0596-phase1-carrier-test-review-summary.md), [accepted inherited-reader Phase 0 design](2026-12-10-liss-0596-inherited-guard-phase0-design.md).
- Same-context packet review: [Review Summary](2026-12-10-liss-0596-phase2-renewal-review-summary.md).
- Current phase: Phase 2 Green in progress; implementation approval received 2026-12-10.
- Requested approval type: Phase 2 implementation approval.
- Implementation allowed: yes, only for the 17 mutable production paths and accepted behaviors below; approval received 2026-12-10. No other scope is authorized.
- Post-review required: Phase 2 review/acceptance, Phase 3 Refactor/review, final verification, and delivery remain separate gates.
- Branch / worktree: `codex/liss-0596-residual-bodies`; current HEAD `91f0f7a1268536095ec6f15130004f36201d7709`, dirty.
- Production baseline: `d79fd9cf7eaaf705c5d97d76c2ec1a34657d10d4` (merged PR #629); current production source has no diff from baseline.

## Accepted Phase 1 evidence

The Adjudicator accepted the LISS-0596 Phase 1 carrier extension on 2026-12-10. The acceptance includes the disclosed limitation that the pre-existing dirty `tests/test_liss_0593_guard_composition_red.py` could not be reconstructed byte-for-byte from its recorded initial SHA. The accepted Review Summary records that limitation and all evidence.

- Focused LISS-0596: 61 passed; exactly nine declared structural Reds: C03 (1), C05 (4), C07 (1), C08 (2), C10 (1). C09 negative controls passed.
- Inherited LISS-0590–0594 consumer cohort: 429 passed, 0 failed.
- Root blocking suite, excluding the intentionally failing LISS-0596 Red module: 3,628 passed, 0 failed/errors.
- Spec verification: 161/161; Active-Red lifecycle passed; `git diff --check` passed.
- Environment: Python 3.12.6, macOS 27.2.0 arm64. These are dirty-worktree results, not clean commit-SHA evidence.
- Accepted carrier/source projection hashes and the initial-SHA attribution limitation are recorded in the linked Review Summary. Freeze the accepted Phase 1 bytes during Phase 2; do not edit tests, fixtures, manifests, guards, or accepted review evidence as part of implementation.

The accepted Phase 0 amendment specifies an exact 17-path live production projection, exact predecessor byte projections, composition order across LISS-0590–0593, exact private aliases, and the nine relative-import depth changes. The accepted Phase 1 tests exercise these contracts. The current working tree's inherited-reader cohort passes after the Phase 1 carrier extension.

## Exact allowed production paths

Only the following production paths may be edited:

- Facades: `compiler/staqex/typecheck.py`, `compiler/staqex/parser.py`.
- TypeChecker: `compiler/staqex/typechecking/__init__.py`, `context.py`, `declarations.py`, `dimensions.py`, `evolution.py`, `inference.py`, `operator_context.py`, `operators.py`, and new `calls.py`, `statements.py`.
- Parser: `compiler/staqex/parsing/__init__.py`, `context.py`, `cursor.py`, `expressions.py`, `operator_context.py`, `operators.py`, `recovery.py`, `scientific.py`, `statements.py`, `top_level.py`.

Only these 17 production paths may change:

- Facades: `compiler/staqex/typecheck.py`, `compiler/staqex/parser.py`.
- TypeChecker owners: `compiler/staqex/typechecking/context.py`, `declarations.py`, `dimensions.py`, `evolution.py`, `inference.py`, `operators.py`, and new `calls.py`, `statements.py`.
- Parser owners: `compiler/staqex/parsing/context.py`, `expressions.py`, `operators.py`, `recovery.py`, `scientific.py`, `statements.py`, `top_level.py`.

The remaining five paths in the allowlist (`typechecking/__init__.py`, `typechecking/operator_context.py`, `parsing/__init__.py`, `parsing/cursor.py`, and `parsing/operator_context.py`) are included for import/readiness review but must remain byte-identical. The only new production paths are `typechecking/calls.py` and `typechecking/statements.py`.

No tests, fixtures, manifests, guards, other compiler files, or documentation are included in implementation scope. Any newly discovered dependency outside this allowlist stops Phase 2 and requires a separately reviewed scope amendment. WP-0175 BUG-WP-0175-001/002 remain excluded.

## Implementation constraints

- Follow the accepted 195-method owner inventory and all C01–C10, T01–T06, and P01–P06 criteria in the canonical spec and accepted Phase 1 artifacts.
- Preserve public symbol names and identities, single mutable state owners, live callbacks/overrides, diagnostics, AST mutation and ordering, error timing, token consumption, recovery, and existing consumer behavior.
- For the nine pinned relative imports, increase import depth by exactly one while preserving resolved absolute target, module, imported names, aliases, and order.
- The accepted Phase 0 compatibility projection requires exactly the named three private facade aliases (`check_access_bounds`, `parse_module_info`, `type_of`) plus the accepted constructor-port alias. No extra public module-level method exports.
- Do not leave duplicate full method bodies in facades or add speculative `utils.py`/`common.py` layers. New implementation modules should normally be below 1,200 physical lines; document cohesion reasons for methods above 150 lines. No configured numeric `[source_structure]` budget exists.
- Stop rather than weaken accepted tests or move failures outside this scope.

## Verification after implementation

Record each run separately with actual tested SHA/tree state, Python/platform, command/cwd, counts, failures, exclusions, and evidence path. Compare failures to the accepted baseline and report uncollected cases as unassessed.

1. Focused LISS-0596: all accepted characterization and structural nodes, with only the previously declared C03/C05/C07/C08/C10 Reds expected to turn Green.
2. Actual TypeChecker/Parser consumers and import/identity smoke, including private imports and copied-root consumers.
3. Inherited LISS-0590–0594 consumers and adjacent regressions.
4. Active-Red lifecycle, spec verification, and syntax/structure checks.
5. Complete root blocking suite; no exclusions beyond the accepted test lifecycle rules.

Phase 2 is not complete from focused success alone. Phase 3 review/acceptance is separate. Every final commit requires all blocking suites rerun against that exact commit SHA; branch-head, merge-result, and remote CI evidence are separate delivery claims.

## Decision

### What changed

- Phase 1 carrier-test extension was accepted after review, with the dirty-file attribution limitation disclosed.
- The approved Phase 0 inherited-reader projection and its 17 exact mutable production paths are now included in the renewed request.
- The Issue, spec, work plan, and handoff now point to this approval gate.

### Why it matters

The prior implementation attempt was reverted after inherited readers failed. The accepted Phase 1 extension now makes the compatibility boundary observable. This request renews Phase 2 permission against the updated evidence and keeps production implementation limited to the named paths.

### Adjudicator checklist

- [ ] The requested phase is Phase 2 implementation.
- [ ] The 17 mutable production paths and five byte-identical paths are explicit.
- [ ] Accepted context, prior failure, and dirty-worktree limitation are visible.
- [ ] Tests, fixtures, manifests, guards, WP-0175 fixes, and other production paths are excluded.
- [ ] Verification and post-review gates are explicit.
- [ ] Approval here grants only the stated Phase 2 implementation permission.

- [x] Approved — implement only the exact Phase 2 scope above.
- [ ] Needs revision.
- [ ] Rejected.

Reply fallback if approval controls are unavailable: `Phase 2実装を承認`.

Adjudicator decision: `Phase 2実装を承認` on 2026-12-10. The separate
Active-Red transition update was authorized on 2026-12-11. Phase 2 review,
Phase 3, final verification, and delivery remain unapproved separate gates.
