# LISS-0619: The static checker rejects `project` on an Evolve result

- Status: fact check pending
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

Pending.
