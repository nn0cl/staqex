# LISS-0616: Joint methods disagree or stay silent on unexpected input

- Status: observation 2 fixed in PR #651; 1 and 3 await the Adjudicator's decision
- Phase: none (no fix approved)
- Type: bug (suspected)
- Priority: to be decided (the checked-program empty result is proposed as high)
- Initial planning size: S
- Current planning size: S
- Owner or agent: Claude
- GitHub issue: none
- Parent issue: none
- Depends on: none
- Blocks: none
- Related branch: docs/runtime-contracts (PR #650, documentation only)

## Observations

Seen by calling `compiler/staqex/runtime/joint.py` directly at `463a38fe`.
Causes and reachability from a user program are unverified.

Setup: `j` has two rows, `x=0` and `x=1`, each with amplitude `1/sqrt(2)`.

1. Writing an existing name. `j.bind_const('x', 7)` and
   `j.bind_pushforward('x', lambda a: 0)` leave two rows with equal
   assignments, norm 1.0. `j.bind_multi({'x': lambda a: 0})` and
   `j.bind_split('x', {0: 1.0})` leave one row, norm 2.0.
2. A missing source name. `map_coord('nope', 'y', f)`,
   `rename_coord('nope', 'y')`, `project_coord('nope', pred)` and
   `phase_copy('nope', 'y', 1.0)` return a joint with no rows, no error.
3. Weights. `Joint.unit().bind_split('y', {0: 1.0, 1: 1.0})` has norm 2.0.
   `{0: 1.0, 1: -1.0}` silently drops the negative entry.

The entangled `trace_out` case is LISS-0614 and is not part of this issue.

## Acceptance notes

Not defined. Each observation needs a decision on the intended contract.

## Adjudicator decision points

Whether, when, and in which issue to fix each observation.

## Fact check

2026-12-30, separate context (subagent) on `origin/main` 15850930. It received
this record, the specifications and the code. All three observations reproduce.
"Checked" means the static checker accepts the program.

| # | Cause in `joint.py` | Reachable from a program |
|---|---|---|
| 1 | `bind_const` and `bind_pushforward` never merge rows; `bind_multi`, `bind_split` and `bind_ket` (`state_ops.py`) add across old values | Checked. `State x = \|->`, `State x = \|+>`, `Measure x` gives no rows and no diagnostic (also rerun by the finder). `\|+>` then `\|->` gives norm 2. |
| 2 | `if src in w.assign` filters in `map_coord`, `rename_coord`, `phase_copy`, `project_coord` | Checked. `Math.sin(zzz)` with an undefined `zzz` gives an empty result and no diagnostic (also rerun by the finder). `rename_coord` was not reached. |
| 3 | `if p <= EPS: continue` in `bind_split` | Negative weights only through a custom Python `ContinuousFieldPort`, not from `.sqx` alone. Norm above 1 from `Sigma` is intended (LISS-0422). |

Specification: ADR 0216 rule 3 rejects same-scope redeclaration, which the
checker does not generally do. ADR 0234 (accepted, not implemented) covers
rebinding a live name, so observation 1 overlaps LISS-0614. No text was found
that permits a silent empty result. History: the behavior appears to date from
the first commit (inferred from `git log -S`).

## Proposed fixes (not approved)

1. Implement ADR 0234 environment retention for rebinding, inside LISS-0614;
   decide separately whether to reject same-scope redeclaration (ADR 0216).
2. Raise `KernelError` when a non-vacuum joint lacks the source, then add a
   static unbound-name diagnostic.
3. Reject negative or non-finite port results in `evaluation/continuous.py`;
   low priority.

## Progress

- 2026-12-30, observation 2: the Adjudicator asked for the fix. The four methods
  raise `unbound coordinate` ([spec](../specs/staqex-unbound-source-acceptance.md),
  PR #651). No static diagnostic was added.
- 2026-12-30, observation 1: on the LISS-0614 branch (d6580e81, not merged),
  `|->` then `|+>`, and the reverse, now measure 0 and 1 equally, because the
  evaluator discards the old value before rebinding. The `Joint` methods
  themselves are unchanged. ADR 0216 rule 3 (redeclaration) is not decided.
