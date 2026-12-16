# Scope amendment request — LISS-0596 class-body split paths

## Review target

- Artifact: [Class-body Phase 0 design](2026-12-14-liss-0596-class-body-split-phase0-design.md)
- Current phase: Phase 0 design accepted by AI; scope amendment pending
- Requested approval: Add the exact 16 candidate production paths below to
  the LISS-0596 refactor-only path inventory.
- Approval type: scope
- Implementation allowed: no
- Post-review required: yes; Phase 1 Red, its review/acceptance, Phase 2,
  Phase 3 and final verification remain distinct AI-delegated decisions under
  the task-local grant.
- Refactor autonomy grant: LISS-0596 on
  `codex/liss-0596-residual-bodies`, expires when the Issue is completed,
  closed or invalidated; AI may decide in-scope phase gates. Exact path additions
  still require human approval.

## Exact production paths requested

Parser family adapters and coordinator:

- `compiler/staqex/parsing/parser_declarations.py`
- `compiler/staqex/parsing/parser_scientific.py`
- `compiler/staqex/parsing/parser_statements.py`
- `compiler/staqex/parsing/parser_expressions.py`
- `compiler/staqex/parsing/parser_operator_dsl.py`
- `compiler/staqex/parsing/parser_cursor.py`
- `compiler/staqex/parsing/parser_unit.py`

TypeChecker family adapters and coordinator decomposition:

- `compiler/staqex/typechecking/checker_declarations.py`
- `compiler/staqex/typechecking/checker_bindings.py`
- `compiler/staqex/typechecking/checker_operators.py`
- `compiler/staqex/typechecking/checker_inference.py`
- `compiler/staqex/typechecking/checker_unit_setup.py`
- `compiler/staqex/typechecking/checker_operator_bindings.py`
- `compiler/staqex/typechecking/checker_typed_bindings.py`
- `compiler/staqex/typechecking/checker_state_bindings.py`
- `compiler/staqex/typechecking/checker_unit.py`

## Scope and exclusions

The paths support the reviewed Phase 0 design for moving current Parser and
TypeChecker method families behind internal owners and decomposing their large
unit coordinators. Preserve language/runtime behavior, diagnostics, ordering,
errors, public facade identity, state ownership, private hooks, and dependency
direction. No wildcard is requested; any path not listed above requires a new
scope amendment.

This request authorizes only the path inventory. It does not authorize test
edits, product-source edits, public/behavior contract changes, test weakening,
feature retirement, WP-0175 repairs, commit, push, PR, CI dispatch, or merge.
Phase 1 may use only reviewed characterization and structural test changes
after a separate AI-delegated Phase 1 decision. If Phase 1 finds a public
contract or MRO/class-dictionary dependency that cannot be preserved, work
stops for Adjudicator direction.

## Why the amendment is needed

The preceding 25-path owner inventory is complete. The current public facades
remain 1,012 and 1,135 physical lines because their class-level forwarding
methods and `parse`/`check_unit` coordinators remain in place. The source-size
policy requires a human-approved scope amendment before any new production
path is added, even for behavior-preserving moves.

## Evidence and verification

- Design measurements: 112 Parser forwarding methods (349 source lines),
  `Parser.parse` 246 lines; 83 TypeChecker forwarding methods,
  `TypeChecker.check_unit` 582 lines.
- Phase 0 design same-context review passed. The design review summary records
  MRO/reflection risks and the scope limit.
- Spec verification: 161/161; document lifecycle and Active-Red lifecycle
  passed; `git diff --check` passed.
- No application tests ran; no test or product-source edit is included.
- No commit/push/PR/merge authority is requested.

## Decision

- [x] Approved — Adjudicator response `承認する` on 2026-12-14; the exact
  16 production paths are added to LISS-0596. This is scope only.
- [ ] Approved with comments
- [ ] Rejected
- [ ] Needs ADR
