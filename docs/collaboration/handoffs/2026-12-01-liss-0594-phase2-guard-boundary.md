# Handoff — LISS-0594 Phase 2 guard boundary

## Current State

- Current phase: Phase 2 Green, implementation in progress; not Green yet.
- User request: implement the approved behavior-preserving Unitarity family
  decomposition.
- Scope: split implementation behind the existing `check_unitarity` entry
  point while preserving diagnostics, order, and all current behavior.
- Out of scope: changing semantics, weakening reviewed tests, editing
  predecessor guard contracts without a separate accepted supplement,
  committing or remote delivery.

## Completed

- Phase 1 Red correction and same-context re-review passed; the Adjudicator
  accepted exact cohort SHA
  `6a2d6e00d960161205185c36ae4de24a34d9ed23abfbf536b257aa270e767007` on
  2026-12-01. The structural Red now passes and its Active-Red exclusion was
  retired; lifecycle reports zero active Red entries.
- Phase 2 implementation approval was explicitly received 2026-12-01.
- Split source functions into the facade plus AST, closed-expression,
  lineage, transparency, expression-diagnostic, and Operator-check modules.
- AST comparison against the immutable original at HEAD
  `3a2b0bf71528108085ebdce8ce053d647fd5a330`: 22 functions found, zero AST
  changes, zero missing functions.
- Focused behavioral/direct consumer run after import fixes: 29 passed, one
  structural node deselected. Python compilation passed for all seven modules.
- Initial broader run exposed two independent blockers: a false-positive
  duplicate-owner finding for the unrelated `physical_axioms._op_name`, and
  predecessor copied-root guards that require the previous exact
  `unitarity_check.py` bytes. No guards or assertions were edited.

## Changed Files

- `compiler/staqex/unitarity_check.py`
- `compiler/staqex/unitarity_ast.py`
- `compiler/staqex/unitarity_closed.py`
- `compiler/staqex/unitarity_lineage.py`
- `compiler/staqex/unitarity_transparency.py`
- `compiler/staqex/unitarity_operators.py`
- `compiler/staqex/unitarity_expression.py`
- Phase 1 acceptance/test records, `docs/collaboration/process-lessons-log.md`,
  and the Phase 2 trace also have uncommitted changes.

## Context Ledger

- Included: accepted LISS-0594 U01–U10, GU supplement evidence, actual static
  consumers and copied-root guards, verification policy, process lessons.
- Omitted: unrelated unitarity policy changes, broad historical guard
  rewrites, external/dynamic consumers beyond recorded static limits.
- Assumptions: no behavior or public/private consumer contract changes are
  authorized under Phase 2.
- Open decisions: none for the accepted test correction or LISS-0595 Phase 0
  scope. The exact post-split source inventory remains subject to LISS-0594
  Phase 3 review.
- Review isolation: `same_context` (weaker than separate-context review).
- Implementation isolation: `host`.
- Requested model identifiers: none; capability class.

## Next Safe Action

- LISS-0594 corrected Phase 1 tests and LISS-0595 S01–S11 Phase 0 are accepted
  as of 2026-12-01. Request separate LISS-0595 Phase 1 Red execution approval
  next. Do not alter predecessor guards before that gate.

## Blockers

- Phase 2 cannot be reported Green while inherited guard consumers reject the
  changed source bytes and the guard-compatibility supplement has not been
  tested, implemented, and verified.
- No Phase 3 review, final verification, commit, push, PR, or merge is
  authorized or claimed.
