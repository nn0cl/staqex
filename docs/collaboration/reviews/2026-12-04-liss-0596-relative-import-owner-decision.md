# LISS-0596 relative import ownership decision

## Review Target

- Artifact: accepted [LISS-0596 specification](../../specs/typechecker-parser-residual-body-split.md), [Phase 1 Red review](2026-12-04-liss-0596-phase1-red-review.md), and [Phase 2 implementation approval](2026-12-04-liss-0596-phase2-implementation-request.md)
- Current phase: Option 1 selected; its Phase 0 oracle amendment accepted 2026-12-04; Phase 1 correction execution approval pending
- Requested approval: choose how to preserve package-relative import behavior for nine exact body moves
- Approval type: architecture
- Approved scope: preserve the accepted 195 method ownership map and exact Phase 1 tests; no test changes or implementation began for this issue
- Implementation allowed: no, until the selected option's required phase gates are complete
- Post-review required: yes; if test expectations change, request separate Phase 1 correction authorization, rerun/review/accept Red, then request Phase 2 implementation approval again
- Execution batch ID: `WP-0176-LISS-0596-core-facades`

## Observed conflict

Nine accepted methods contain relative imports that currently execute with
`compiler.staqex` as their package:

- TypeChecker: `_check_qft_call`, `check_access_bounds`, `_member_visibility`,
  `_check_external_member_access`, `_check_mixed_units`,
  `_promoted_result_unit`.
- Parser: `_use_decl`, `_is_type_first_start`, `_unary`.

Python resolves the original `from .access ...` against
`compiler.staqex.access`. In a moved owner such as
`compiler.staqex.typechecking.declarations`, the same unchanged statement
resolves to `compiler.staqex.typechecking.access`. Equivalent changes apply to
`.static_hilbert`, `.dimensions`, and `.ast_nodes`.

The accepted C03 Red test compares the complete method AST to an exact SHA-256
captured before movement. Raising the relative import level from one to two is
the correct package-relative repair but changes that AST hash, so the accepted
test would reject a correct extraction.

## Options

1. **Recommended — correct the Phase 1 oracle.** Authorize a narrow Phase 1 Red
   correction that normalizes only the relative-import level in the owner AST
   comparison and separately asserts each moved relative import resolves to
   its original root package target. Update only the nine affected expected
   method hashes and matching ownership assertions. Review and accept the
   corrected Red cohort before re-requesting Phase 2 implementation approval.
   This preserves ordinary package metadata and valid relative imports.
2. **Keep the AST byte contract and override family `__package__`.** Leave the
   nine body ASTs byte-identical and set each affected submodule's
   `__package__` to `compiler.staqex` so its local relative imports keep their
   original targets. This avoids test changes but makes package metadata
   disagree with the module's import name and complicates introspection and
   future relative imports. It would require an explicit exception in the
   architecture contract and corresponding tests.

No change has been made to production code or accepted tests while this
decision is pending.

## Decision

- [x] Option 1 — correct the Phase 1 AST oracle and rerun its separate gates (selected 2026-12-04; Phase 0 amendment separately accepted)
- [ ] Option 2 — approve root-package `__package__` override as an explicit exception
- [ ] Other direction / revise scope
