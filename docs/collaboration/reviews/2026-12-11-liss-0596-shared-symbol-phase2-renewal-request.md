# LISS-0596 shared-symbol Phase 2 Green renewal

## Design and readiness

- Current phase: Phase 2 Green implementation approval.
- Approval type: AI-delegated implementation approval under the human
  2026-12-11 LISS-0596 refactor-only grant.
- Grant boundary: Issue LISS-0596 on
  `codex/liss-0596-residual-bodies`; no commit, push, PR, CI delivery or merge.
- Phase 1 prerequisite: shared-symbol correction accepted; see its Review
  Summary and the artifact hashes below.
- Implementation permission requested: yes, only for the original 17 mutable
  production paths listed below. Tests, support, fixtures, manifests, guards,
  Issue/spec/plan, and all other compiler paths are frozen.
- Readiness: the accepted Phase 0 ownership map covers all 195 method bodies
  and the module-level shared declarations; public/private consumer inventory,
  predecessor readers, copied-root controls, and blocking verification are
  declared. No technology or new architecture boundary is selected.
- Process lessons applied: exact method and shared-symbol ownership; exact
  facade re-exports; preserve class identity, `__module__`, pickle behavior,
  parser cursor state, live callbacks and overrides; compose copied-root
  historical projections; distinguish expected structural Reds from passing
  compatibility controls.

## Accepted Phase 1 inputs

| Artifact | SHA-256 |
|---|---|
| `tests/test_liss_0596_residual_body_split_red.py` | `3264d223281726804140b9ab0880defb1eb8d0e99944d6898c62f3b195ac9df0` |
| `tests/liss_0596_guard_support.py` | `27e73348b546b3fad51b0720d5f17922fabc0467dace2da80acfe6e2595c9ccc` |
| Phase 1 Review Summary | `5df45475e2f7b37e1ddbb607e33e060e3320376fe33bb3a861fd4ef041f5b5c1` |

Phase 1 evidence at branch HEAD `91f0f7a1268536095ec6f15130004f36201d7709`:
focused 77 pass / 10 named expected Reds; inherited LISS-0590–0594 807/807;
all-blocking 3,628/3,628; spec verification 161/161; lifecycle and diff checks
pass. The active Red module is the sole declared all-blocking exclusion.
Environment: macOS 27.2.1 arm64, CPython 3.12.6, pytest 9.0.3. No production
source changed.

## Exact implementation boundary

Mutable production paths:

- Facades: `compiler/staqex/typecheck.py`, `compiler/staqex/parser.py`.
- TypeChecker owners: `compiler/staqex/typechecking/context.py`,
  `declarations.py`, `dimensions.py`, `evolution.py`, `inference.py`,
  `operators.py`, and new `calls.py`, `statements.py`.
- Parser owners: `compiler/staqex/parsing/context.py`, `expressions.py`,
  `operators.py`, `recovery.py`, `scientific.py`, `statements.py`,
  `top_level.py`.

Five paths named in the original inventory remain byte-identical and read-only:
`typechecking/__init__.py`, `typechecking/operator_context.py`,
`parsing/__init__.py`, `parsing/cursor.py`, and
`parsing/operator_context.py`. No production path may be added or removed.

## Move and compatibility contract

- Move each of the 195 accepted methods to its exact owner and remove its full
  implementation from the facade. Preserve the nine pinned relative-import
  targets, names, aliases and order.
- Move the exact module-level symbols in Phase 0's `SHARED_SYMBOL_OWNERS` map
  to those owners. Keep facade bindings as aliases to the same objects.
- Keep `Ty`'s class identity, dataclass construction/formatting, pickle
  behavior and `__module__ == "compiler.staqex.typecheck"`.
- Keep `ParseError`'s class identity, constructor fields, `args`, reduction and
  pickle behavior, with `__module__ == "compiler.staqex.parser"`.
- Keep the public `Parser` class in `parser.py` as the sole owner of live token
  cursor/index/diagnostic state. The accepted constructor port in
  `parsing/context.py` registers this class once; scientific recursive parser
  calls use the accepted port alias.
- Preserve diagnostics, AST annotations and mutation order, token consumption,
  exceptions/error timing, recursive callbacks, private overrides, output,
  public and private import identity, and state ownership.
- Do not repair WP-0175 defects, change language behavior, delete legacy code,
  change accepted tests, or update any path outside this packet.
- Target about 300 physical lines per source file. Cohesive files above the
  target require a responsibility rationale; no mechanical split or new
  module is allowed outside the named paths.

## Verification

Run and report separately: focused LISS-0596; actual public/private import and
pipeline/HIR/access/module/cold-import consumers; inherited LISS-0590–0594
readers and copied roots; adjacent regression; spec verification; lifecycle,
syntax and diff checks; and the all-blocking suite. The ten accepted Phase 1
Red nodes are the implementation expectations until each is resolved. Use
exact HEAD/dirty-state and environment evidence. Compare all failures with the
accepted Phase 1 baseline. Do not silently exclude, reclassify, or waive
failures.

## Decision

- [x] AI-delegated Phase 2 implementation approval: approved 2026-12-11 under
  the human LISS-0596 refactor-only grant, limited to the exact 17 mutable
  production paths above.
- [ ] Needs revision
- [ ] Rejected
- Implementation permission: yes within this request. Tests, support, fixtures,
  manifests, guards, issue/spec/plan and other compiler paths remain frozen.
- Post-review: Phase 2 result review/acceptance, Phase 3 Refactor/review and
  final verification remain separate AI-delegated decisions.
- Scope expires with LISS-0596 and does not authorize delivery.

Review evidence: [Phase 2 renewal Review Summary](2026-12-11-liss-0596-shared-symbol-phase2-renewal-review-summary.md).
