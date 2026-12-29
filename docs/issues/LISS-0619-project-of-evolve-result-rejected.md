# LISS-0619: The static checker rejects `project` on an Evolve result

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
    Operator Zs = Sigma (i In 0..1) { 1.0 * Z[i] }
    Energy scale = 1.0.eV to J
    Operator H = scale * Zs
    Time dur = 0.6.fs
    Operator U = exp(-i * H * dur / hbar)
    State psi = (1.0 / 2.0) * Sigma (x In {0,1}^2) { |x> }
    State rot = Evolve() { U * psi }.run()
    State s = project rot onto 0
    Measure s
}
```

Both trees report `PREDICATE_PROJECTOR_ERROR` (`project` requires a quantum
State). Writing `State r = apply(I, rot)` and projecting `r` avoids it.

## Acceptance notes

Not defined.

## Adjudicator decision points

Whether, when, and in which issue to fix this.

## Fact check

2026-12-30, separate context (subagent) on the branch at 240468a2 and on
`origin/main` 7e0c3017. It received the records, specifications and code. It ran
no test suite and prototyped no fix. "Accepted" means the static checker reports
no hard diagnostic. Paths are relative to `compiler/staqex/`.

**Confirmed on both trees.** Correction to the observation:
`apply(I, rot)` only removes the diagnostic; in that two-qubit program the
projection is then silently empty (see LISS-0623). On one qubit the workaround
works.

Cause: `unitarity_lineage.py:153-158` classes the explicit
`Evolve() { U * psi }.run()` result as non-quantum; `unitarity_expression.py`
then rejects `project`. The same cause gives a false negative: `map(rot, ...)`
gets no `NON_UNITARY_TRANSFORM_ERROR`.

Proposed (not approved): recommended, S: inspect the Evolve body result when
`explicit_transform` is set.
