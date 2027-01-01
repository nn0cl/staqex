# Review Summary: LISS-0630 Phase 3

Derived summary, not an approval. Isolation: `same_context`, which is weaker
than `separate_context`. A separate context checked the defect, not the
implementation.

## Review packet

- Scope: names that start with `__` are rejected
  ([ADR 0237](../../architecture/adr/0237-reserved-name-prefix.md)).
- Canonical documents: the
  [specification](../../specs/staqex-reserved-name-prefix.md), the ADR, the
  [Issue](../../issues/LISS-0630-source-name-overwrites-register-element.md).
- Changed files: `lexer_identifiers.py`, `compilation/result.py`, the language
  specification table, the test file, records.
- Findings and dispositions:
  1. The diagnostic was built inside an already long function. Applied:
     `_report_reserved_name` and `_RESERVED_PREFIX`.
  2. One diagnostic per occurrence, not per name. Kept: every lexer diagnostic
     works this way.
  3. `access.py` and `parsing/top_level.py` still exclude `__` from underscore
     privacy. Unreachable from source now; left, since code can build an AST.
  4. A non-ASCII letter is not part of an ASCII identifier, so `__ψ` lexes as
     `__` and `ψ`; it is rejected either way.
- Remaining blockers: none.
- Verification result and tested SHA: recorded in the trace.
- Spec-to-change mapping: N01-N06 to the test names (`n01`-`n06`).
- Assertion or behavior changes: no test edited after Red. Programs that use a
  `__` name no longer compile.
- Consumer compatibility and structure budget: no name removed or renamed;
  `lexer_identifiers.py` 107 lines, `compilation/result.py` 228.
- Effective review route: `same_context` (`runtime-routing.toml`).
- Next approval required: pull request request and merge instruction.

## Evidence links

- Representative Trace:
  [2027-01-01](../traces/2027-01-01-liss-0630-reserved-names-design.md)
