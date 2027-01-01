# Review Summary: LISS-0629 Phase 3

Derived summary, not an approval. Isolation: `same_context`, which is weaker
than `separate_context`. A separate context checked the defect and the design
(see the Issue), not the implementation.

## Review packet

- Scope: statements in `main` are never skipped
  ([LISS-0629](../../issues/LISS-0629-pipe-in-main-drops-statements.md)).
- Canonical documents: the
  [specification](../../specs/staqex-main-statements-take-effect.md), the Issue.
- Changed files: `compiler/staqex/runtime/evaluation/orchestration.py`,
  `tests/test_liss_0629_main_statements_red.py`, records.
- Findings and dispositions:
  1. Every caller of the deferred executor was listed: the first family, the
     five plan handlers, and the statement loop itself. Each applies a deferral
     rule. Closed with evidence.
  2. Two conditions were hard to read after Phase 2. Applied: rewritten as
     `not (a and b)`, same evaluation order.
  3. Errors of bindings that nothing needs are still not reported. Out of scope
     in the specification.
  4. R04 can only be shown on a program that `check` flags. Recorded in the
     Issue and in the test.
  5. R01 to R08 do not include a statement call of a user function. It now fails
     as statement-by-statement execution does (probe programs); no test pins it.
- Remaining blockers: none.
- Verification result and tested SHA: recorded in the Issue.
- Spec-to-change mapping: contract precondition to `_main_may_be_deferred` and
  the evolution `Measure` check; R01 to R08 to the test names.
- Assertion or behavior changes: no test edited after Red. Programs that
  silently skipped a statement now execute or reject it.
- Consumer compatibility and structure budget: no private name removed or
  renamed (full suite); `orchestration.py` 170 lines.
- Effective review route: `same_context` (`runtime-routing.toml`).
- Next approval required: pull request request and merge instruction.

## Evidence links

- Representative Trace:
  [2027-01-01](../traces/2027-01-01-liss-0629-main-statements.md)
