# Adjudicator Review — LISS-0596 shared-helper import amendment

## Review Target

- Artifact: this Phase 0 amendment request; related accepted design is the
  [LISS-0596 specification](../../specs/typechecker-parser-residual-body-split.md)
  and accepted [shared-symbol Phase 1 Review Summary](2026-12-11-liss-0596-parser-registration-phase1-review-summary.md).
- Current phase: Phase 2 Green was renewed, then paused before production
  edits after detecting a compatibility-oracle conflict in `_call_op_name`.
- Requested approval: accept the bounded Phase 0 design for a test-only
  Phase 1 Red correction described below.
- Approval type: scope.
- Approved scope requested: permit Phase 1 to normalize only the relative
  import depth in `_call_op_name` when moved from `typecheck.py` to
  `typechecking/calls.py`, while pinning resolved target, names, aliases, and
  import order. No other shared symbol or method AST normalization is allowed.
- Implementation allowed: no. This request authorizes no test edits,
  production edits, or Phase 1 execution.
- Post-review required: yes. After Phase 0 acceptance, AI-delegated Phase 1
  execution approval is separate; then test review/acceptance and a renewed
  Phase 2 implementation decision are required.
- Refactor autonomy grant: LISS-0596 on
  `codex/liss-0596-residual-bodies`; expires on completion, closure, or
  invalidation. This request does not enlarge the production path set or
  authorize delivery.

## What Changed

No code changed for this finding. The immutable `typecheck.py` snapshot shows
that `_call_op_name` contains:

```python
from .ast_nodes import Attr, Var
```

Its accepted owner is `typechecking/calls.py`. The same resolved import must
therefore be written with one additional relative level. The accepted shared
symbol oracle requires exact AST equality for every shared declaration and
would reject this necessary relocation adjustment.

Proposed bounded correction:

1. Keep `_call_op_name` in `typechecking/calls.py`; keep the accepted shared
   owner map and facade alias unchanged.
2. Normalize only this function's one pinned relative-import depth for AST
   comparison. Verify `importlib.util.resolve_name` gives the same
   `compiler.staqex.ast_nodes` target before and after the move.
3. Pin the import name list `Attr, Var`, aliases (none), count, and source
   order. Reject changes to any of these, changed target, any extra import, or
   normalization in any other shared helper.
4. Update the synthetic successor and predecessor reader projections to carry
   the exact normalized owner form and restore the original source snapshot.
   Add positive and negative controls through the actual predecessor reader.
5. Preserve every existing C01–C10, T01–T06, P01–P06 assertion, fixture,
   exclusion, and blocking suite. No tests are weakened or removed.

## Proposed Phase 1 path inventory

- `tests/test_liss_0596_residual_body_split_red.py`
- `tests/liss_0596_guard_support.py`

No production source, fixture, baseline manifest, Active-Red test ID, or other
path is included in this amendment.

## Why It Matters

The owner move is behavior-preserving only if Python resolves the helper's
local import to the same AST classes. Keeping the old relative spelling in a
subpackage resolves to a different package path; changing any other AST shape
would exceed the accepted compatibility exception. The proposed normalization
is limited to that one pinned import and has exact positive and negative
controls.

## Adjudicator Checklist

- [x] The phase and exact import exception are clear.
- [x] The two-path test/support correction scope is acceptable.
- [x] Resolved target, names, aliases, and order provide sufficient controls.
- [x] Phase 1 execution and acceptance remain separate gates.
- [x] No implementation permission is inferred.

## Decision

- [x] Phase 0 amendment accepted by the Adjudicator on 2026-12-11
  (`修正が必要 Phase 0 amendment承認`).
- [ ] Approved with comments
- [ ] Rejected
- [ ] Needs revision

Acceptance is limited to this Phase 0 design. It does not authorize Phase 1
execution or production implementation.
