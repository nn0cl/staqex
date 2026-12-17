# Review Summary — LISS-0596 class-body Phase 2 and Phase 3

## Review packet

- Scope: the approved 16 added Parser/TypeChecker owner paths and existing
  facades; preserve behavior and the public facade classes. Test/support
  corrections are limited to the previously approved inherited-guard and C15
  Red correction work recorded in the dated execution history.
- Canonical documents: [LISS-0596 spec](../../specs/typechecker-parser-residual-body-split.md),
  [Phase 0 design](2026-12-14-liss-0596-class-body-split-phase0-design.md),
  [Phase 1 review](2026-12-14-liss-0596-class-body-phase1-red-review-summary.md),
  [Phase 2 decision](2026-12-14-liss-0596-class-body-phase2-implementation-decision.md),
  [verification policy](../verification-policy.md), and
  [runtime routing](../runtime-routing.toml).
- Changed files: approved Parser/TypeChecker facades and owner modules;
  inherited guard projections and LISS-0596 support; C15 regression coverage;
  the linked Issue/spec/WP and phase records. The worktree also contains
  unrelated earlier changes; this review does not attribute them to this
  batch.
- Findings and dispositions:
  1. **Declared function-body checking was omitted from the extracted unit
     setup. Applied.** `checker_unit_setup.py` now checks declared `FunDecl`
     bodies with return types and class methods with return types or `init`,
     after registration/impl processing and before main checking, preserving
     the former `check_unit` order. C15 compiles the B07 structure example and
     guards against the observed `EVOLUTION_DIMENSION_ERROR` regression.
  2. **Predecessor guard projections assumed methods remained on the facade.
     Applied.** The exact post-split owner/mixin shape is projected for
     historical consumers, while immutable predecessor evidence remains
     pinned. LISS-0584's immutable fixture remains unchanged.
  3. **Historical LISS-0584 checks expected operator helpers on the facade.
     Applied.** The post-shape projection follows the accepted class-body
     owner inventory; the older operator-only shape retains its own projection.
  4. **Phase 3 readability disposition.** The 362-line Parser facade contained
     150 blank lines left by moved methods. Collapsing runs to at most two blank
     lines leaves its AST unchanged and reduces it to 246 physical lines. The
     281-line `parser_unit.py` and 298-line `typecheck.py` remain cohesive
     coordinator/facade modules. No behavior or assertion was weakened.
- Remaining blockers: no blocker for this approved class-body batch. The
  broader LISS-0596 work remains open; this result does not authorize delivery.
- Verification result:
  - Focused before whitespace cleanup: LISS-0596 — 118 passed. After cleanup,
    focused/inherited/adjacent consumer cohort across LISS-0596, LISS-0590–0594,
    and LISS-0584 boundary — 493 passed.
  - Spec: `python3.12 tests/spec_verification/run_all.py` — 161/161 passed.
  - Lifecycle, compileall, and `git diff --check` passed before this status
    synchronization; they are rerun with the final root verification.
  - All-blocking after whitespace cleanup:
    `python3.12 -m pytest tests/ -q --tb=short` — 3,746 passed, 0 failed,
    no exclusions, exit 0 (1,586.14s).
- Tested SHA/environment: dirty worktree based on HEAD
  `7a8a38c5802e7356f85119e3eca194802e3bfef0`; Parser facade SHA-256
  `995770db6ffee106292913ed3a71881e78802ca2badba4c68d33ddc553369230`;
  Darwin 27.2.0 arm64,
  CPython 3.12.6, pytest 9.0.3. Worktree evidence is provisional; no commit-SHA
  verification exists.
- New/resolved failures: C15 exposed a regression introduced by moving unit
  setup; its expected Red became Green after restoring the body checks. The
  earlier inherited failures from facade-owner assumptions were corrected and
  their declared suites passed. No unresolved failure is accepted as Green.
- Spec-to-change mapping: T01/T04 and SV-09 are covered by C15 and the focused
  suite; C03/C05 and inherited predecessor guards cover unique ownership and
  exact historical projections; P01/P02 and C04 cover facade identity and
  parser/typechecker entrypoints. No public behavior assertion was removed or
  weakened. The immutable LISS-0584 fixture was not edited.
- Consumer compatibility and structural budget: facade, parser/typechecker
  compilation entrypoints, inherited guards, copied-root consumers, adjacent
  suites, and spec checks are represented in the focused/inherited/root
  evidence. All 16 added `parser_*.py` / `checker_*.py` modules are at or below
  298 lines; `parser.py` is 246 and `typecheck.py` is 298. Both meet the
  approximate 300-line target.
- Effective review route: `same_context`, weaker than `separate_context`,
  as required by `runtime-routing.toml`. I switched to reviewer role and
  re-read the accepted design, implementation decision, code, C15, test and
  guard records from disk. No model switch or isolated reviewer was available.
- Phase decisions: Phase 2 Green accepted for the exact approved source paths;
  Phase 3 Refactor accepted with no further code edit in this path set. Final
  verification accepted by the AI under the task-local grant after the
  no-exclusion all-blocking run. Commit-SHA verification remains pending.
  Commit, push, PR, CI dispatch, and merge are not authorized.
- Next approval required: human-approved scope amendment before adding source
  paths for a later batch; delivery requires separate human authorization.

## Evidence links

- Canonical Register: [LISS-0596](../../issues/LISS-0596-typechecker-parser-residual-body-split.md)
- Representative Trace: [WP-0176 batch trace](../traces/2026-12-04-wp-0176-batch-model-proposal.md)
- Detailed Evidence: [Phase 2 decision](2026-12-14-liss-0596-class-body-phase2-implementation-decision.md)
