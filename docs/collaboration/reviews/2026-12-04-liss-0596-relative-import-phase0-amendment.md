# LISS-0596 relative-import Phase 0 amendment

## Review Target

- Artifact: [accepted LISS-0596 spec](../../specs/typechecker-parser-residual-body-split.md), [architecture decision](2026-12-04-liss-0596-relative-import-owner-decision.md), and this amendment
- Current phase: Phase 0 amendment accepted 2026-12-04; Phase 1 Red correction execution approval pending
- Requested approval: accept this precise C03 oracle amendment as Phase 0 design
- Approval type: phase — Phase 0 amendment acceptance
- Approved scope: existing 195 method-owner map, accepted behavior, and closed test/production path sets
- Proposed amendment: permit only the exact relative-import level increase from root facade to one-level family subpackage for the nine inventoried methods, while requiring original resolved import targets and exact method AST after reversing only those pinned import-level changes
- Implementation allowed: no
- Post-review required: yes; separate Phase 1 Red correction execution approval, test review/acceptance, and renewed Phase 2 implementation approval
- Execution batch ID: `WP-0176-LISS-0596-core-facades`

## Exact Affected Methods

| Method | Successor | Original relative import |
|---|---|---|
| `_check_qft_call` | `typechecking/operators.py` | `.static_hilbert` |
| `check_access_bounds` | `typechecking/declarations.py` | `.access` |
| `_member_visibility` | `typechecking/declarations.py` | `.access` |
| `_check_external_member_access` | `typechecking/declarations.py` | `.access` |
| `_check_mixed_units` | `typechecking/inference.py` | `.dimensions` |
| `_promoted_result_unit` | `typechecking/inference.py` | `.dimensions` |
| `_use_decl` | `parsing/scientific.py` | `.ast_nodes` |
| `_is_type_first_start` | `parsing/statements.py` | `.dimensions` |
| `_unary` | `parsing/expressions.py` | `.ast_nodes` |

The LISS-0596 baseline will record each import's original level, module,
imported name, alias and source order. In the owner module only these nine
records may gain one `level`; `module`, imported names, aliases and order remain
exact. `importlib.util.resolve_name` must prove that the original and moved
forms resolve to the same absolute module.

For ownership comparison, the test may decrement the level only on the exact
manifest-pinned candidate imports before comparing the candidate method AST
with the immutable original method AST hash. Any new relative import, other
level change, changed imported symbol, changed order, changed body, duplicate
owner, or missing owner remains rejected. The other 186 methods retain the
existing exact AST hash check with no normalization.

## Phase 1 Red Correction Path Set

- Existing `tests/test_liss_0596_residual_body_split_red.py` — add the nine
  exact import-target scenarios to the C03 ownership assertion.
- Existing `tests/liss_0596_guard_support.py` — read and validate the pinned
  import manifest and normalize only the nine declared imports.
- Existing `tests/fixtures/liss_0596/baseline.json` — add the immutable
  `method_relative_imports` evidence generated from the accepted source
  snapshots.
- No new path, production path, other test, predecessor fixture, existing
  carrier, or active-Red exclusion is proposed.

The method-owner names, successor modules, public facade behavior, and expected
pre-implementation C03 Red remain unchanged.

## Why It Matters

The accepted exact AST check is too strict for package-relative imports: byte
identical `from .x` source changes meaning when moved one package deeper. The
selected Option 1 keeps correct Python package metadata and preserves import
targets while constraining the test exception to nine known AST nodes. A broad
AST normalization or `__package__` override would weaken correctness or distort
module metadata.

## Decision

- [x] Approved — Adjudicator response: `Phase 0 amendmentを受け入れる` (2026-12-04)
- [ ] Approved with comments
- [ ] Rejected
- [ ] Needs revision

## Review phase record

- Decision: accepted as a Phase 0 design amendment.
- Phase 1 Red correction execution: not included; separate approval required.
- Implementation permission: no.
- Required next gates: Phase 1 correction execution, review/acceptance, renewed
  Phase 2 implementation approval.
