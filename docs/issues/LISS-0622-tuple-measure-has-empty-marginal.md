# LISS-0622: Measuring a tuple reports no marginal and no value

- Status: fact checked; awaiting the Adjudicator's decision
- Phase: none (no fix approved)
- Type: bug (suspected)
- Priority: to be decided
- Initial planning size: S
- Current planning size: S
- Owner or agent: Claude
- GitHub issue: none
- Parent issue: none
- Depends on: none
- Blocks: none
- Related branch: codex/liss-0614-discard-environment (records only)

## Observations

Observed 2026-12-30 on `origin/main` 7e0c3017 and on the LISS-0614 branch
16e92aea (Python 3.12.6, seed 0). The cause is unverified.

```staqex
package t
pub fn main() -> Unit {
    State a = |+>
    State b = |0>
    Measure (a, b)
}
```

Both trees give an empty marginal and value `None`, while the joint holds two
rows. The static checker reports `LINEAR_IMPLICIT_DISCARD` for `a` and `b`.
Whether tuple measurement is meant to be supported is unverified.

## Acceptance notes

Not defined.

## Adjudicator decision points

Whether, when, and in which issue to fix this.

## Fact check

2026-12-30, separate context (subagent) on the branch at 240468a2 and on
`origin/main` 7e0c3017. It received the records, specifications and code. It ran
no test suite and prototyped no fix. "Accepted" means the static checker reports
no hard diagnostic. Paths are relative to `compiler/staqex/`.

**Confirmed, and reachable from an accepted program** (also rerun by
the finder): `State (x, y) = cnot(c, t)`, `Measure (x, y)` gives an empty
marginal, no value and `vacuum=True` on a non-vacuum joint.

Cause: `runtime/evaluation/observation.py:117-135` swallows `KernelError` per row,
so every row drops (the source of the error is inferred);
`block_analysis.py:175` consumes only a single name. The stub registry already
says tuple measure is not a working mechanism, but not that it is silent.
Two LISS-0614 tests measure a tuple; `test_cleanup_after_a_call_leaves_a_mixed_half`
executes it.

Proposed (not approved): A, recommended, S: reject tuple `Measure` with a
diagnostic and adjust that test. B, M: joint measurement, needs a specification.
Either way, stop swallowing the error.
