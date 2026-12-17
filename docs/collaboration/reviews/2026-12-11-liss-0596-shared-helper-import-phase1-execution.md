# LISS-0596 shared-helper import — Phase 1 Red execution

## Design and readiness

- Current phase: Phase 1 Red correction.
- Approval type: AI-delegated Phase 1 execution approval under the human
  LISS-0596 refactor-only grant.
- Phase 0 amendment: accepted by the Adjudicator on 2026-12-11; see the
  [accepted amendment](2026-12-11-liss-0596-shared-helper-import-phase0-amendment-request.md).
- Approved scope: test/support-only correction for `_call_op_name`'s single
  relative import when it moves to `typechecking/calls.py`.
- Implementation permission: no. No product code is authorized.
- Exact paths: `tests/test_liss_0596_residual_body_split_red.py` and
  `tests/liss_0596_guard_support.py`. No fixture, manifest, guard, or other
  test path is included.
- Starting SHA-256 values:
  - test: `5fd3a08de29b291a6433ba91ab33fbb4c5837e9f592acd842b39993538368b95`
  - support: `2c0c6e40bc1bbee6524c6944170eec4edaee8e2950aaa8aac21694b74e70e9fe`
- Code baseline: accepted source `d79fd9cf7eaaf705c5d97d76c2ec1a34657d10d4`;
  branch `codex/liss-0596-residual-bodies`, HEAD
  `91f0f7a1268536095ec6f15130004f36201d7709`.
- Applicable lessons: normalize only explicitly pinned import depth; verify
  the actual resolved import target; copied-root projections restore the
  immutable predecessor; do not broaden the accepted normalization set.

## Test-only correction

1. Add a single explicit shared-helper import manifest for `_call_op_name`:
   original `.ast_nodes` import of `Attr, Var`, no aliases, in source order;
   moved owner import may use exactly `..ast_nodes`.
2. Resolve both imports with `importlib.util.resolve_name` and require the same
   `compiler.staqex.ast_nodes` target.
3. Normalize only the level in the moved function AST before exact comparison.
   All other AST nodes and shared symbols remain byte/AST exact.
4. Update shared declaration projection and copied-root helpers to synthesize
   the moved level and restore the original facade declaration. Add exact
   positive and negative controls for depth, target, names, aliases, count,
   and order.
5. Preserve existing IDs, assertions, fixtures, exclusions and all blocking
   suites; no coverage is weakened.

## Verification

- Run focused LISS-0596, inherited LISS-0590–0594 readers, all-blocking,
  spec, lifecycle, syntax, and diff checks.
- Report the ten accepted structural Reds separately from passing
  compatibility controls, exact dirty HEAD/environment, and comparison to
  the accepted Phase 1 baseline.
- Same-context review and AI-delegated acceptance remain required. Phase 2
  implementation requires a renewed decision against the corrected hashes.

## Decision

- [x] AI-delegated Phase 1 Red execution approved 2026-12-11 under the human
  LISS-0596 grant, limited to these two test/support paths.
- Implementation permission: no.
- Post-review required: yes; same-context review/acceptance, then renewed
  Phase 2 approval.
