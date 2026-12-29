# LISS-0622: Measuring a tuple reports no marginal and no value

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

Pending.
