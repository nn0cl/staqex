# LISS-0614: a gate after discarding an entangled coordinate gives a wrong result

- Status: done. Completion approved by the Adjudicator on 2026-12-30. Merged
  into main with [PR #652](https://github.com/nn0cl/staqex/pull/652) (merge
  commit `93686ad6`) after its three CI checks passed. The prerequisite and
  Slice A are implemented
  ([ADR 0234](../architecture/adr/0234-discard-keeps-environment.md),
  [specification](../specs/staqex-discard-keeps-environment-acceptance.md)).
- Priority P0 (silent wrong result). Architecture Path.

## Observed

On main `791d652f`, Python 3.12.6, simulator, no hard diagnostic:

```
State a = |+>
State b = |0>
State (x, y) = cnot(a, b)
State g = trace_out(y)
State u = apply(H, x)
Measure u tracing_out g
```

Expected `{0: 0.5, 1: 0.5}`: `x` is half of an entangled pair. The simulator gives `{0: 1.0}`.

## Cause

`Joint.trace_out` keeps `sqrt(mass)` per remaining assignment and treats the result as a pure state. A mixed reduced state cannot be held that way. The language specification describes the `sqrt(p)` amplitudes, so the fix changes a documented behavior.

## Options

- A. Represent the reduced state faithfully (density matrix or kept environment).
- B. Reject gates and evolution on a state after an inexact discard.

ADR 0234 recommends keeping the environment (A). It also records the routes
affected, including rebinding a name, requires `project` to take over its
source first, and records a related defect on live entangled
coordinates that is proposed as a separate Issue.

Related: LISS-0611 to LISS-0613 keep amplitudes exact only when the discarded
coordinate is independent.

## Implementation plan

Each phase was approved by the Adjudicator in turn; the trace records them:
[plan](../collaboration/traces/2026-12-29-liss-0614-implementation-plan.md).
This Issue covers the prerequisite and Slice A; Slice B is implemented with
LISS-0615.

## Newly found problems (fact checked)

Observed 2026-12-30 on 16e92aea. Items 1 and 2 fixed in this Issue (Adjudicator, 2026-12-30); item 3 is left to
LISS-0615.

1. `Joint.support_rows()` returns the hidden `%env:` names. ADR 0234 says
   environment coordinates are never listed.
2. After `project psi`, reading `psi` says it was "moved into a function call".
   Caused by this Issue's step 1; on `origin/main` the read succeeds.
3. With a second live State, `grover_diffuse` loses half the probability and
   `inner` of two `|+>` States gives 2.0, on `origin/main` as well. Whether
   LISS-0615 covers both is to be checked.

### Fact check

2026-12-30, separate context (subagent) on the branch at 240468a2 and on
`origin/main` 7e0c3017. It received the records, specifications and code. It ran
no test suite and prototyped no fix. "Accepted" means the static checker reports
no hard diagnostic. Paths are relative to `compiler/staqex/`.

1. **Confirmed; introduced by this branch.** `joint.py` `support_rows` copies
   names unfiltered. Only Python callers see it (spec verification suites).
   Proposed: filter them there (S).
2. **Behavior is intended** (ADR 0234 item 4, the specification); only the
   wording is wrong (`frame_moves.py:55-59`). Proposed: "was moved and cannot be
   read again" (S). Separately, the checker accepts `apply`, `expect` and `cnot`
   on a projected source and they fail only at run time.
3. **Confirmed on both trees, from accepted programs.** `grover_diffuse` with a
   second State `|+>` keeps norm 0.5, with `|->` norm 0. Correction: `inner` of
   two `|+>` gives 2.0 with no third State; the right value is 1.0. LISS-0615,
   ADR 0235 and its specification cover both (not approved for implementation).
   Proposed: fix there, no new issue.

## Process review

2026-12-30, same context. Operational problems found. Disposition agreed
by the Adjudicator: record as a lesson
(`approval-and-record-before-observation` in the process lessons log).

1. Red tests with a wrong precondition or expectation passed review and were
   found only at Green or later: a cleanup assertion that held because the
   cleanup never ran, a ket-sum mass that ignored that the sum is unnormalized,
   and a guard committed while failing. Each needed a further approval to change
   the test.
2. Statements were recorded before they were run or counted: a form reported as
   handled, the cause of a probability loss, the result of a program the checker
   rejects, and a test count. All were corrected. The first is the recurrence
   already noted on the open lesson
   `changing-an-operation-needs-every-lowering-path`.
