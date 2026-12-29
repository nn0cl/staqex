# LISS-0611: calling a `fn` on a State silently loses phase

- Status: done. Completion approved by the Adjudicator on 2026-12-29. In [PR #647](https://github.com/nn0cl/staqex/pull/647), not yet merged.
- Phase: phase-3-refactor. Type: bug fix (Feature Path). Priority P1. Size M (initial M).
- Owner: Claude Code. Branch: `claude/liss-0611-call-frame-phase-loss`.
- Depends on: none. Related: LISS-0610 (found during its verification; independent).
- Related decision: ADR 0168 (decision theme DEC-0002): a State-returning call moves its input root.

## Problem

On main `9fe8ccc6`, Python 3.12, a measure-free `fn` can return a wrong distribution while `check` reports no hard diagnostic.

```staqex
fn mark(x: State) -> State {
    return apply(Z, x)
}
fn main() -> Unit {
    State a = |+>
    State c = mark(a)
    State c = apply(H, c)
    Measure c
}
```

Result 0; expected 1. The same happens with `State y = apply(Z, x)  return y`, even when the caller reuses the name `a`, and with an identity `fn` applied to `|->`. The direct form is right only when the caller's result name equals the argument name.

## Cause

1. `bind_user_function` (`compiler/staqex/runtime/evaluation/frames.py`) copies a `Var` argument into the parameter coordinate (`bind_pushforward`). A `return y` copies again into the caller's name. The sources stay as duplicate coordinates.
2. The cleanup then removes the duplicates with `Joint.trace_out` (`runtime/joint.py`), which replaces every amplitude with `sqrt(mass)`. All phases in the state are lost.

So the language moves the argument (ADR 0168) but the evaluator copies and then traces it.

## Related defects from the same code

- **Name collision.** A parameter or callee-local name overwrites a caller coordinate of the same name. With a local `State b = |0>` in the callee, a caller's `b = |1>` measures 0.
- **Trace-out of an independent coordinate.** `Joint.trace_out` drops all phases even when the traced coordinate is in a product state with the rest (for example an unused local ancilla), where the exact reduced state is pure.
- **Reuse after move.** `check` rejects some reads of `a` after `State c = mark(a)` (`Measure a`, rebinding `a`), but not others (a second `mark(a)`, `apply(H, a)`). Where it does not, the evaluator silently gave a copy.

## Proposed scope

1. Frame moves: for a call whose result is a State, a `Var` argument is renamed to the parameter (all arguments at once, so swaps work), and the returned coordinate is renamed to the caller's name. No copy, so nothing to trace for them.
2. Frame isolation: caller coordinates that are not arguments are set aside for the duration of the call and restored afterwards.
3. `Joint.trace_out`: when the traced coordinate factorizes from the rest, keep the exact amplitudes. Otherwise behaviour is unchanged.

Behaviour changes: reading a moved argument after the call becomes a runtime error instead of a silent copy. Explicit `trace_out`, `Measure ... tracing out` and `reset` give the exact phases in the factorizable case.

Calls with a classical result keep borrowing their arguments.

## Out of scope (follow-ups)

- A `check` diagnostic for reading a moved argument.
- Representing mixed states: tracing an entangled coordinate still yields diagonal real amplitudes.

## Acceptance

- Given `|+>` and a `fn` that applies Z, when the result is measured after H, then it is 1 for: direct return, local bind then return, same caller name, new caller name, and a parameter name equal to or different from the argument name.
- Given `|->` passed through an identity `fn`, then H and measure give 1.
- Given two arguments passed in swapped parameter order, then each returned value follows its argument.
- Given a caller coordinate whose name equals a parameter or callee-local name, then the call leaves it unchanged.
- Given a `fn` with an unused local `|0>`, then the phases of the returned state are kept.
- Given an independent coordinate is traced out, then the amplitudes of the rest are unchanged up to a global phase; given an entangled one, the marginals are unchanged from today.
- Given a moved argument is read after the call, then execution fails with an error naming the coordinate.

## Plan

1. Red: tests for the acceptance clauses; inventory consumers of `_bind_user_fun` (`calls.py`, `binding.py`, `evolution_ops.py`, `pipes.py`, class methods) and of `trace_out`.
2. Green: the three scope items. `frames.py` and `joint.py` are already over 300 lines, so new logic goes into focused helper modules.
3. Verify: focused tests, consumer smoke, `.sqx` examples before and after, all blocking suites on the final commit.

## AI planning record PR-0611-1

Accepted: 2026-12-28 (plan). Agent: Claude Code (Claude Sonnet 5.6), reasoning setting N/A (not displayed). Created 2026-12-28. Size M. Route: single agent, one branch, Red/Green/Refactor. Token estimate: N/A (no comparable baseline recorded). Assumption: no existing test relies on reusing a moved argument; to be checked in Phase 1. Confidence: medium.

## Adjudicator decisions (2026-12-28)

The recommended options were approved: the trace-out item belongs to this Issue, and reading a moved argument is a runtime error.

## Phase 1 record

Spec: `docs/specs/staqex-fn-call-move-and-phase-acceptance.md`. Tests: `tests/test_liss_0611_call_move_keeps_phase_red.py`. Python 3.12, macOS, on base `9fe8ccc6`: 13 failed, 4 passed. The four that pass are the three direct-return cases that are already correct and the entangled trace-out case, which must stay unchanged.

Seen while writing the tests: `run` executes a program whose callee local raises `LINEAR_IMPLICIT_DISCARD` in `check`, while `run_source` refuses it. The tests use programs without hard diagnostics.

## Found after Phase 1 (2026-12-28, not in approved scope)

Some operations bound to a new name also copy the coordinate, without any `fn`. On main `9fe8ccc6`, `check` reports nothing and this measures 0 or 1 with equal weight, although `H H |0> = |0>`:

```staqex
fn main() -> Unit {
    State a = |0>
    State b = hadamard(a)
    State b = apply(H, b)
    Measure b
}
```

The planned frame changes do not cover such copies inside a callee. On `codex/liss-0610-phase-design`, `phase_copy` also copies `src` to `dest` and there the phase is in the shared amplitude. That branch does not change `Joint.trace_out`; the change planned here must be rechecked after whichever branch merges second. Proposed: a separate Issue for operation-level copies.

## Result (2026-12-28)

- `runtime/evaluation/frame_moves.py`: arguments and returned locals are renamed; caller coordinates are set aside during the call.
- `runtime/trace_reduction.py`: exact reduction when the traced coordinate factorizes; used by `Joint.trace_out`.
- Reading a moved coordinate fails at runtime from calls, `apply`, and marginal observations (`Measure`, `inspect`, `Snapshot`).
- A binding whose result is never used is still skipped by the runtime, so its argument is not moved (`check` reports `LINEAR_IMPLICIT_DISCARD` there).
- Over 300 lines before this change and grown by it: `calls.py`, `unitary_ops.py`, `joint.py`, `frames.py` (which shrank). New logic is in the two new modules.
- Not covered: `evolve` seeds and `tracing_out` naming a moved coordinate are not checked; class methods are unchanged; operation-level copies (above).

## Completion

Approved by the Adjudicator on 2026-12-29, with the known gaps recorded in this Issue and LISS-0613.

Process review: see LISS-0613, which records the findings for all three Issues.
