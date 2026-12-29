# LISS-0620: The static checker rejects an explicit `trace_out` of an entangled coordinate as an implicit discard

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
    State c = |+>
    State t = |0>
    State b = cnot(c, t)
    trace_out(b)
    Measure c
}
```

Both trees report `LINEAR_IMPLICIT_DISCARD` for `b` although it is traced out
explicitly, and also `LINEAR_DUPLICATE_USE` for `c`. Whether this rejection is
intended is unverified.

## Acceptance notes

Not defined.

## Adjudicator decision points

Whether, when, and in which issue to fix this.

## Fact check

Pending.
