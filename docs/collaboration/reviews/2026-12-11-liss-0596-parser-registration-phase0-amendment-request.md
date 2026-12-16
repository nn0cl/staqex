# Adjudicator Review — LISS-0596 Parser constructor registration amendment

## Review Target

- Artifact: this bounded Phase 0 amendment request; related accepted design is
  [ADR 0229](../../architecture/adr/0229-parser-nested-constructor-port.md)
  and the [LISS-0596 specification](../../specs/typechecker-parser-residual-body-split.md).
- Current phase: Phase 2 Green was approved under the refactor-only grant but
  is paused before any production edit because the accepted Phase 1 structural
  oracle conflicts with ADR 0229's required facade registration call.
- Requested approval: accept this Phase 0 scope amendment for a Phase 1 Red
  correction design.
- Approval type: scope.
- Approved scope requested: permit a bounded test-only Phase 1 correction for
  the exact constructor-registration statement described below, followed by a
  separate Phase 1 execution approval and test review/acceptance. The accepted
  17 production paths remain unchanged.
- Implementation allowed: no. This request authorizes no test edits, source
  edits, or Phase 1 execution.
- Post-review required: yes. After Phase 0 acceptance, request separate
  Phase 1 Red execution approval; after execution, same-context review and
  acceptance; then renew Phase 2 before product edits.
- Refactor autonomy grant: LISS-0596 on
  `codex/liss-0596-residual-bodies`; expires on completion, closure, or
  invalidation. This amendment does not extend the grant or authorize
  delivery.

## What Changed

No code or test has changed for this finding. Same-context review of the
accepted Phase 1 test contract found:

- ADR 0229 requires `parser.py` to call
  `_register_parser_constructor(Parser)` after the `Parser` class definition.
- `assert_facade_projection()` permits the approved private import alias but
  requires every other facade module statement to remain AST-identical to the
  baseline. The required call therefore fails the accepted structural oracle.
- Registering only when a recursive parse method runs, or importing a second
  Parser from the owner module, would violate ADR 0229's sole-constructor-owner
  design and would make registration timing implicit.

Proposed bounded correction:

1. Preserve ADR 0229 and the current behavior contract.
2. Amend C05's post-split facade projection to allow exactly one expression
   statement `_register_parser_constructor(Parser)`, immediately after the
   `Parser` class. Keep the existing exact private import alias requirement.
3. Require exactly one registration call, after the class, and reject calls
   with another target, another argument, duplicate calls, or any additional
   module-level statement. Preserve all unrelated facade AST and imports.
4. Update the LISS-0596 synthetic successor and predecessor projection helpers
   so copied roots compose/remove this exact call without changing predecessor
   bytes; add positive and negative controls through the existing reader path.
5. Keep all existing C01–C10, T01–T06, P01–P06 assertions, fixtures, exclusions,
   and blocking suites. The correction must not reduce coverage.

## Proposed Phase 1 path inventory

- `tests/test_liss_0596_residual_body_split_red.py`
- `tests/liss_0596_guard_support.py`

The correction will reuse the existing C05 node IDs and synthetic controls;
`baseline.json` and fixtures are not in the requested execution path set.
Lifecycle status synchronization may update the existing Active-Red phase
metadata after a later Phase 1 execution approval, without changing its tests.

No production source path is included. No other path may be edited without a
new scope amendment.

## Why It Matters

Shared ownership itself is behavior-preserving when old facades re-export the
same objects and preserve class metadata/serialization. `Ty`, `ParseError`,
and family-specific helpers should have one owner in their accepted context or
family modules. `Parser` is different: its class remains in `parser.py` because
it owns the live token cursor and diagnostics. The current conflict is only
about making the accepted constructor port registration observable to the
structural guard; it does not invalidate the shared-owner design.

## Adjudicator Checklist

- [x] The phase is correct.
- [x] The included context is sufficient.
- [x] The proposed test/support scope is acceptable.
- [x] The exact registration shape and negative controls are adequate.
- [x] No implementation permission is inferred.
- [x] Separate Phase 1 execution and acceptance gates remain required.

## Decision

- [x] Phase 0 amendment accepted by the Adjudicator on 2026-12-11 (`承認`).
- [ ] Approved with comments
- [ ] Rejected
- [ ] Needs revision

Acceptance covers this Phase 0 design only; it does not authorize Phase 1
execution or product implementation.
