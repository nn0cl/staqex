# LISS-0596 Phase 1 Red correction: C05 post-split facade projection

## Review Target

- Artifact: accepted [LISS-0596 specification](../../specs/typechecker-parser-residual-body-split.md),
  [accepted Phase 0 source-shape amendment](2026-12-07-liss-0596-phase0-post-split-shape-amendment.md),
  and [accepted Phase 1 hash-oracle review](2026-12-04-liss-0596-phase1-red-review.md).
- Current phase: Phase 1 Red correction; Phase 2 remains paused.
- Requested approval: authorize execution of the bounded C05 Phase 1 Red correction below.
- Approval type: Phase 1 execution approval.
- Approved scope: update the accepted C05 test/support contract to validate immutable pre-split evidence independently from live pre/post-split facade shape.
- Implementation allowed: no. No production code, Phase 2 implementation, or behavior change is authorized.
- Post-review required: yes; focused and blocking verification, same-context review, and separate Adjudicator Phase 1 acceptance are required before requesting renewed Phase 2 implementation approval.
- Execution batch ID: `WP-0176-LISS-0596-core-facades`.
- Baseline: `d79fd9cf7eaaf705c5d97d76c2ec1a34657d10d4`.

## What changed in the design

The prior Phase 2 attempt correctly reached the accepted C03 owner projection,
but C05 still required the live `typecheck.py` and `parser.py` bytes to equal
their immutable pre-split snapshots. That makes the accepted C05 assertion
incompatible with the reviewed post-split state. The implementation attempt
was reverted; no production source changes remain.

The Adjudicator accepted the Phase 0 amendment on 2026-12-09. It keeps
immutable historical evidence and live successor shape as distinct inputs,
accepts only the exact pre-split or reviewed post-split state, and retains all
195 C03 owner hashes and the nine pinned relative-import constraints.

## Exact paths

1. `tests/test_liss_0596_residual_body_split_red.py`
2. `tests/liss_0596_guard_support.py`

No baseline fixture, immutable source snapshot, production file, predecessor
test/support/fixture, or Active-Red manifest is in scope. If these two paths
cannot express the accepted contract without expanding that list, stop and
request a scope amendment before editing.

## Authorized Phase 1 correction if approved

- Keep immutable evidence checks against the existing pinned snapshot hashes;
  never derive historical bytes from the mutable worktree.
- For the live facade tree, accept exactly either:
  - **Pre shape:** both live facades remain byte-identical to the accepted
    snapshots; or
  - **Post shape:** C03 establishes all 195 exact method owners and their
    immutable-source AST hashes, each moved body has exactly one declared
    family-module owner, and each moved method remains reachable from its
    original facade class namespace.
- In post shape, compare every facade class-body AST node outside those 195
  named moved methods exactly with its immutable original node. Reject added,
  removed, or modified unrelated class-body nodes.
- Require every original facade import to remain unchanged. Permit only
  explicit non-wildcard additions from the accepted `typechecking/`,
  `parsing/`, and `context.py` modules required by the Phase 0 amendment.
  Reject removed or altered original imports, wildcard imports, imports from
  unapproved modules, and missing/renamed compatibility aliases.
- Preserve the exact nine relative-import normalizations: only the pinned
  relative level may increase, while resolved targets, imported names, aliases,
  and order remain identical.
- Preserve public `Ty` and `ParseError` identity and module metadata, and
  enforce the Phase 0 symbol destination inventory:
  `Ty` -> `typechecking/context.py`;
  `_call_op_name`, `TRIG_AND_TRANS`, `_CONTINUOUS_COMPATIBLE_OPS`,
  `_PAULI_ATOM_NAMES` -> `typechecking/calls.py`;
  `_payload_for_dim`, `_promote` -> `typechecking/inference.py`;
  `ParseError`, `_restore_parse_error` -> `parsing/context.py`;
  `_SUPPORTED_SOURCE_VERSIONS` -> `parsing/scientific.py`;
  `_OPERATOR_DSL_RESERVED_ATOMS`, `_ALGEBRA_EXPR_CALLEES` ->
  `parsing/statements.py`; nested `Parser` construction -> the accepted
  `parsing/context.py` constructor port registered by the facade.
- Keep the pre-implementation structural Red to the single expected C03
  missing-owner assertion. Do not add dummy owner functions, relax uniqueness,
  or classify unrelated failures as expected Red.
- Add positive checks for exact pre-shape and reviewed post-shape acceptance,
  and negative controls for an altered unowned AST node, removed/changed
  original import, wildcard or unapproved import, missing alias, duplicate or
  wrong owner, and changed relative-import target/name/order.

## Included and omitted context

Included: accepted Phase 0 source-shape amendment, corrected immutable AST
hash oracle, exact owner inventory, nine relative-import exceptions, and
observed C05 failure. Omitted: unrelated LISS-0593/0594 worktree changes,
source implementation details outside the accepted facade/owner boundary, and
any new architectural choice.

Applicable process lesson: `split-guard-dual-source-projection`. The tests
must keep immutable historical evidence and the live successor projection
distinct, then exercise both the inherited historical consumer and the
successor shape.

## Required verification and gates

If approved, run the focused LISS-0596 Red suite and report the intended single
C03 missing-owner Red separately from unexpected failures. Then run inherited
consumer smoke, all-blocking root suites, spec verification, Active-Red
lifecycle verification, and `git diff --check`. Record the exact tested worktree
SHA/environment and compare failures against the pre-change baseline. Review
the exact two-file diff in the same context. After that review, request separate
Adjudicator Phase 1 acceptance. Phase 2 implementation approval must be
requested anew only after acceptance; no Phase 2 work is included here.

## Adjudicator Checklist

- [ ] Phase 1 Red correction is the current phase.
- [ ] The exact two-path scope and included/omitted context are sufficient.
- [ ] The accepted pre/post source-shape contract and compatibility boundaries are clear.
- [ ] Verification distinguishes the intended C03 Red from unexpected failures.
- [ ] Implementation permission is explicitly denied.
- [ ] Review and Phase 1 acceptance remain required before Phase 2 renewal.

## Decision

- [x] Approved — Phase 1 Red correction execution was approved by the
  Adjudicator on 2026-12-09.
- [ ] Approved with comments
- [ ] Rejected
- [ ] Needs revision

## Same-context review and Phase 1 acceptance (2026-12-10)

- Reviewed artifacts: the accepted Phase 0/Phase 1 request, the current
  `tests/test_liss_0596_residual_body_split_red.py`, and
  `tests/liss_0596_guard_support.py`; no production source or other test path
  changed in the correction.
- Review isolation: `same_context`, as required by
  `docs/collaboration/runtime-routing.toml`. This is weaker than a separate
  context review; the reviewer re-read the files and deterministic results
  from disk.
- Scope mapping: C05 now keeps immutable snapshot hash validation separate
  from live facade shape; accepts exact pre-shape or reviewed post-shape;
  requires all inventoried methods to remain reachable once; preserves
  unowned class/module AST and original imports; and rejects wildcard or
  unapproved imports. C03 retains its 195 owner/hash checks and nine
  relative-import constraints. C01/C04 retain facade identity and consumer
  behavior checks.
- Named failure scenarios: altered unowned class/module AST, removed or
  changed original import, wildcard/unapproved import, missing or duplicate
  facade method binding, altered relative-import target/name/order, and
  missing/duplicate method ownership.
- Focused result on dirty worktree based at
  `d79fd9cf7eaaf705c5d97d76c2ec1a34657d10d4`: 51 passed; one expected C03 Red
  because `typechecking/calls.py` and `typechecking/statements.py` do not yet
  exist. The previous accepted baseline was 26 passed / one expected C03 Red;
  no new unexpected failure appeared.
- Inherited consumer result: 457 passed. All-blocking root result: 3,628
  passed with `tests/test_liss_0596_residual_body_split_red.py` excluded by the
  Active-Red lifecycle. Spec verification: 161/161 passed. Lifecycle: one
  active entry valid. `git diff --check`: passed.
- Environment: Python 3.12.6; macOS 27.2 arm64. Tested worktree base SHA
  `d79fd9cf7eaaf705c5d97d76c2ec1a34657d10d4`; dirty worktree, not a commit-SHA
  verification.
- Accepted test SHA-256:
  `dd1736fd448b848ac16de387fe4933dc8fc0a37aa0b99493a2e85d8ad60679f9`.
- Accepted support SHA-256:
  `61dd2a40b67c36c2c1ffa48cb7effa138b23f49b3008030efccc42a5089a4174`.
- The Adjudicator accepted the Phase 1 Red correction result on 2026-12-10.
  Implementation permission remains **no**; Phase 2 requires separate
  renewed approval.
- Acceptance response: the Adjudicator replied `Phase 1 Red correction結果受け入れ`
  on 2026-12-10. This is Phase 1 result acceptance only.
- Open boundary before Phase 2: the Phase 0 phrase “Parser constructor port
  registered by the facade” does not name the port symbol or registration
  interface. Resolve that contract before requesting implementation approval;
  do not guess it during Green.
