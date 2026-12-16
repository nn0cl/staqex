# LISS-0596 Parser registration — Phase 2 Green renewal

## Design and readiness

- Current phase: Phase 2 Green implementation approval.
- Approval type: AI-delegated implementation approval under the human
  LISS-0596 refactor-only grant.
- Scope: resume the original behavior-preserving 195-method and shared-symbol
  move on `codex/liss-0596-residual-bodies`. The amended Phase 1 Red is
  accepted; see its [Review Summary](2026-12-11-liss-0596-parser-registration-phase1-review-summary.md).
- Implementation permission requested: yes, only for the exact 17 mutable
  production paths listed below. Phase 2 result review, Phase 3, and final
  verification remain separate. No commit, push, PR, CI delivery, or merge.
- Accepted Phase 1 artifacts are frozen during implementation:
  - test `tests/test_liss_0596_residual_body_split_red.py`, SHA-256
    `5fd3a08de29b291a6433ba91ab33fbb4c5837e9f592acd842b39993538368b95`
  - support `tests/liss_0596_guard_support.py`, SHA-256
    `2c0c6e40bc1bbee6524c6944170eec4edaee8e2950aaa8aac21694b74e70e9fe`
- Code baseline: accepted source
  `d79fd9cf7eaaf705c5d97d76c2ec1a34657d10d4`; current branch HEAD
  `91f0f7a1268536095ec6f15130004f36201d7709`. At renewal review time, all
  production files match the accepted base.
- Process lessons applied: exact owner inventory includes shared declarations;
  facade aliases preserve class identity, metadata and serialization;
  copied-root readers synthesize both shapes; invalid successors fail closed;
  real private consumers and recursive callbacks are retained.
- Readiness: Phase 0 design and Phase 1 correction are accepted; the 195
  method inventory, shared-symbol owner map, nine relative-import exceptions,
  exact production boundary, expected Reds and blocking verification are
  pinned. No architecture or technology decision is being introduced.

## Exact production write set

- Facades: `compiler/staqex/typecheck.py`, `compiler/staqex/parser.py`.
- TypeChecker owners: `compiler/staqex/typechecking/context.py`,
  `declarations.py`, `dimensions.py`, `evolution.py`, `inference.py`,
  `operators.py`, and new `calls.py`, `statements.py`.
- Parser owners: `compiler/staqex/parsing/context.py`, `expressions.py`,
  `operators.py`, `recovery.py`, `scientific.py`, `statements.py`,
  `top_level.py`.
- Exactly five adjacent files remain read-only:
  `typechecking/__init__.py`, `typechecking/operator_context.py`,
  `parsing/__init__.py`, `parsing/cursor.py`, and
  `parsing/operator_context.py`.
- No production path may be added to or removed from this set.

## Move and compatibility contract

- Move each accepted method body to its exact owner and remove the full body
  from the facade. Preserve the nine pinned relative-import targets, names,
  aliases and order. Keep facade methods as thin signature-preserving forwards
  where required for live instance overrides and compatibility.
- Move the Phase 0 shared declarations exactly once:
  - `Ty` -> `typechecking/context.py`;
  - `_call_op_name`, `TRIG_AND_TRANS`, `_CONTINUOUS_COMPATIBLE_OPS`,
    `_PAULI_ATOM_NAMES` -> `typechecking/calls.py`;
  - `_payload_for_dim`, `_promote` -> `typechecking/inference.py`;
  - `ParseError`, `_restore_parse_error` -> `parsing/context.py`;
  - `_SUPPORTED_SOURCE_VERSIONS` -> `parsing/scientific.py`;
  - `_OPERATOR_DSL_RESERVED_ATOMS`, `_ALGEBRA_EXPR_CALLEES` ->
    `parsing/statements.py`;
  - `register_parser_constructor` -> `parsing/context.py`.
- Keep `typecheck.Ty` and `parser.ParseError` bound to those same objects;
  preserve facade-qualified `__module__`, equality, construction, fields,
  args, reduction and pickle behavior.
- Keep `Parser` defined in `parser.py` as the sole live cursor/index/diagnostic
  owner. Immediately after its class definition, import the approved private
  registration alias and call `_register_parser_constructor(Parser)` exactly
  once. Scientific recursion uses the accepted context port; no second Parser
  class or cursor owner is allowed.
- Preserve diagnostics, AST annotations and mutation order, token consumption,
  exception type/timing, callback and override dispatch, output, and public
  and private import identity.
- Do not fix WP-0175, alter language behavior, delete legacy code, modify
  accepted tests/support/fixtures/manifests/guards, or edit other compiler
  paths.
- Target about 300 physical lines per source file. Record a responsibility
  reason for cohesive files above target; no mechanical split beyond the
  accepted path set. New modules should normally remain below 1,200 lines.

## Verification

Run and report separately:

1. Focused LISS-0596, with the ten accepted Phase 1 Reds resolved and no other
   new failures.
2. Actual public/private imports, TypeChecker/Parser consumers, callback and
   override smoke, pipeline/HIR/access/module/cold-import entrypoints.
3. Inherited LISS-0590–0594 readers and copied-root controls.
4. Adjacent regression and all-blocking suite; only the active LISS-0596 Red
   module may be excluded, run separately.
5. Spec verification, lifecycle, syntax, exact owner/inventory checks, and
   `git diff --check`.

Record exact tested HEAD/tree, environment, counts, failures, skips and
exclusions. Compare failures with the accepted Phase 1 evidence. Any behavior,
API, diagnostics, ordering, unknown consumer, path expansion, test weakening,
or unexplained failure stops this phase and returns to the Adjudicator.

## Decision

- [x] AI-delegated Phase 2 implementation approval: approved 2026-12-11 under
  the human LISS-0596 refactor-only grant, limited to the exact 17 mutable
  production paths above.
- [ ] Needs revision
- [ ] Rejected
- Implementation permission: yes within this renewed request. All tests,
  support, fixtures, manifests, guards, other compiler paths, WP-0175 work,
  and delivery remain excluded.
- Post-review: Phase 2 result review/acceptance, Phase 3, final verification,
  and delivery remain separate.

Review evidence: [Phase 2 renewal Review Summary](2026-12-11-liss-0596-parser-registration-phase2-review-summary.md).
