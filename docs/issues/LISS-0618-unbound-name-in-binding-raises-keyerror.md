# LISS-0618: Binding a name that does not exist raises a raw KeyError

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
    State u = nope
    Measure u
}
```

Both trees raise `KeyError: 'nope'`. The static checker reports no hard
diagnostic. `State u = vacuum` (retired spelling) also raises `KeyError`, with a
`RETIRED_KEYWORD` diagnostic. LISS-0616 item 2 concerns other operations.

## Acceptance notes

Not defined.

## Adjudicator decision points

Whether, when, and in which issue to fix this.

## Fact check

Pending.
