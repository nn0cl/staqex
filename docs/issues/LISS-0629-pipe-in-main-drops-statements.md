# LISS-0629: a `|>` anywhere in `main` drops every statement-form operation

- Status: done 2027-01-01 (PR #656 merged, 787b9242). Priority P0
  (silent wrong result; proposed). Found 2027-01-01 by the separate context that
  checked the last gap of
  [LISS-0627](LISS-0627-foreach-blocks-share-register-wires.md).
- Type: bug. Planning size: M (initial and current).
- Related: [LISS-0621](LISS-0621-example-tracebacks.md) (same cause for five
  of its tracebacks).
- Related branch: `codex/liss-0629-pipe-design`.
- Specification:
  [statements in `main` are never skipped](../specs/staqex-main-statements-take-effect.md).

The title names the first form found. The defect is wider (next section).

## Observed

At f8b66394 on `codex/liss-0627-register-wires`, Python 3.12.6. `check` reports
no hard diagnostic.

```
QubitRegister<1> r = system()
State x = |0>
State z = |0>
apply(X, x)
apply(r |> qft, z)
Measure x tracing_out z
```

`run` prints 0. Without the line with `|>` it prints 1. The parent context
reproduced both.

The finder reports, not reproduced here: a `Pipe` anywhere in `main` selects the
`pure_transformation` plan (`runtime_nodes.py`), and
`execute_pure_transformation_plan` (`orchestration.py`) then takes the deferred
path without the `_main_deferred_eligible` check; that path runs `StateBind`
only. `inspect` on such a program ends in an `AssertionError`
(`observation_deferred.py`). Whether a `|>` with a user function does the same
is not known.

Whether `origin/main` behaves the same was not run; this branch does not change
those two files.

## Acceptance notes

See the proposed specification.

## Adjudicator decision points

Whether, when, and in which order with the other projection issues to fix this.

## Design intake (2027-01-01)

At `origin/main` 3c55c2d5, Python 3.12.6, `run --seed 1`, compared with the
same program executed statement by statement (the loop `inspect --steps` uses).

Cause (read and reproduced by the designer; fact check below):
`runtime/evaluation/orchestration.py` chooses a plan family. The
`pure_transformation` and `callable` handlers call the deferred executor without
checking the statement list; `control_mixture` and `binder` check it
(`_main_deferred_eligible`). The deferred executor runs only `StateBind`s and
skips every other statement without a diagnostic.

So the trigger is not only `|>`: **declaring any function, even an unused one,**
selects `callable` when `main` contains a call, and `apply(X, x)` is one.

| `main` has, besides the named statement | `apply` / `capply` statement |
|---|---|
| nothing else | correct |
| an unused `fn` or `class` declaration (not `enum` or `struct`) | skipped |
| a call of a `fn` | skipped |
| `|>` (with a function, a builtin, or `r |> qft`) | skipped |
| `Mix`, or `Evolve` | correct |

Also skipped with a `fn` declared: a statement call of a user function; a
`ForEach` whose body does not act on its element (statement-by-statement
execution rejects it); a failing `project` whose result is unused (no error,
`run` prints 0); an `Inspect` binding that nothing else reads (A09 and S01
`main_route_interference` lose their `Inspect` output). `Snapshot` is skipped
too.

`inspect` ends in `AssertionError` on four examples (A04, A09, B17, S01
`main_route_interference`), and `run` and `inspect` end in `AttributeError` on
S01 `protocol/compose.sqx`, which has no `main`.

Separate observation: a statement call inside a `fn` body (`fn flip(a: State) ->
State { apply(X, a) return a }`) stops statement-by-statement execution with
``unsupported stmt in fn `flip`: ExprStmt``, at 3c55c2d5.

The program under "Observed" needs `pub fn main() -> Unit { ... }` to parse;
under the fix it ends in ``unitary must be an Operator / gate name``, as it
does statement by statement. Programs with a statement call of a user function
likewise start to fail instead of skipping it.

### Options compared

Both were applied to throwaway copies of 3c55c2d5. The full suite passed on
both (3308 passed). `run --seed 1` and `inspect` were compared over the 100
`.sqx` files under `examples/`.

| | A: only binds and `Measure` may be deferred | B: the rule the other families already use |
|---|---|---|
| Skipped statements and `ForEach` | fixed | fixed |
| Skipped `Inspect` and failing `project` | not fixed (`project` not run on A) | fixed |
| `AssertionError` on four examples | fixed | fixed |
| `compose.sqx` traceback | not fixed | fixed |
| Example outputs that change | 4 (the crashes) | 8 (crashes, plus restored `Inspect` output in 2 `run`s) |

Recommendation: B. One rule then decides deferral for every family, and it is
the rule [LISS-0614](LISS-0614-discard-collapses-entangled-state.md) already
relies on for `project`. No example changes its measured value.

### AI planning record AIP-LISS-0629-001

- Status: proposed
- Created by: Claude Code, local repository; model as displayed: Sonnet 5.6;
  reasoning setting: N/A (not displayed to the agent)
- Created at: 2027-01-01
- Planning size: M
- Intended route and scope: Feature Path, Phase 1 Red, Phase 2, Phase 3; the
  plan dispatch in `orchestration.py`, its tests, and records
- Estimated token range, midpoint and metric: N/A (no per-task measure exposed)
- Estimation basis: small code change; several commands and families affected
- Assumptions: option B; no language or ADR change
- Confidence: medium-high; both options passed the existing suite
- Revises: none. Superseded by: none

## Fact check (2027-01-01)

A separate context (subagent) received this record, the specification and the
code, not the designer's reasoning. It changed nothing and did not run the test
suite. It confirmed the cause, the table, the skipped statement kinds, the five
tracebacks and option B's eight output changes; option A's results and the test
counts were not checked. It added:

1. `inspect` still ends in `AssertionError` on an evolution program under B
   (`State evolved = Evolve (0) times 1 { 0 }`, `Measure evolved`):
   `is_minimal_local_evolution` does not require a `Measure`, which `inspect`
   removes.
2. Deferred and statement-by-statement execution differ even without functions:
   a binding nothing needs is not evaluated, so its error is not reported (an
   unused norm of an unknown function). It found no difference in measured
   values among programs that pass `check`.
3. It recommends B plus the evolution requirement, and a separate decision on
   evaluating every binding (option C: the only one that also reports those
   errors; it changes the lazy evaluation of the deferred path; not tried).

## B with the evolution requirement (2027-01-01)

The designer added "the last statement is `Measure`" to the evolution handler in
the throwaway copy of B. The `inspect` crash in item 1 is gone, the full suite
passed (3308 passed), and the 100 examples give the same output as with B.
This is the recommended fix, and what the proposed specification states. No
production code or test in the repository has changed.

## Phase 1 Red (2027-01-01)

The Adjudicator approved the design and Phase 1 ("承認して Red へ"). This
approval covers the tests only.

`tests/test_liss_0629_main_statements_red.py`, on 3c55c2d5 production code,
Python 3.12.6: 14 failed, 1 passed.

| Test | Result and reason |
|---|---|
| R01 (4 cases), R02 | measured 0, expected 1: the `apply` / `capply` is skipped |
| R03 | `run` prints 0; without the `fn` it fails on the `ForEach` element |
| R04 | `run` prints 0; without the call it fails in `project` |
| R05 (2 cases) | the `Inspect` / `Snapshot` output is missing |
| R06 (3 cases) | `AssertionError` in `observation_deferred.py` |
| R07 (`run`, `inspect`) | `AttributeError`: the unit has no `main` |
| R08 (guard) | passes: the deferred path runs the `State`-only `|>` program |

The R04 program does not pass `check` (`LINEAR_IMPLICIT_DISCARD` for the unread
result), and `run` executes it anyway. A version that names the result in
`tracing_out` passes `check` but already fails as expected today, so it cannot
show the defect. The R07 unit reports `PHYSICS_IR_PROVENANCE_ERROR` with and
without `|>`.

`Snapshot` requires a sink (`Snapshot x to stdout`).

## Phase 2 Green (2027-01-01)

The Adjudicator approved the implementation ("実装に進む"). One production file
changed, `runtime/evaluation/orchestration.py`: every plan family now applies
the deferral rule through one helper, and local evolution also requires the
terminal `Measure`. No test was edited. The new tests (15 passed) and the plan
and deferral tests (377 passed, including the new ones) were run before the
commit.

On 6f763e8f, Python 3.12.6, local macOS: full suite 3323 passed, specification
verification 161/161, repository sanity and pull request checks passed. Over
the 100 examples, eight `run` / `inspect` outputs differ from 3c55c2d5 (the
same as prototype B): six commands on five programs no longer end in a
traceback, and two `run`s write their `Inspect` output again; no measured value
changed. Twenty-nine probe programs combining the triggers and statement
kinds behave as statement-by-statement execution does.

## Phase 3 Refactor (2027-01-01)

The Adjudicator approved Phase 3 ("Phase 3 へ進む"). Two conditions in
`orchestration.py` were rewritten for reading; no behavior changes.
[Review summary](../collaboration/reviews/2027-01-01-liss-0629-phase3-review.md).
Sixteen further `run` / `inspect` probes gave the same result as
statement-by-statement execution.

On 6d8855c4, the same environment: full suite 3323 passed, specification
verification 161/161, repository sanity and pull request checks passed, and the
outputs over the 100 examples are the same as at Phase 2. `origin/main` was
3c55c2d5.

## Completion (2027-01-01)

[PR #656](https://github.com/nn0cl/staqex/pull/656) was merged on the
Adjudicator's instruction ("通ったらマージして") after its three checks passed,
with no reviews or comments, as merge commit 787b9242. Recording completion was
approved ("完了を記録する"). AIP-LISS-0629-001 has no actual values (no per-task
measure exposed).

Left open, with no issue of its own yet: errors in bindings that nothing needs
are not reported.

Process review: no operating-contract deviation or operational problem found.

