# LISS-0623: `project` onto `0` on a multi-qubit register returns an empty state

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

```staqex
State psi = (1.0 / 2.0) * Sigma (x In {0,1}^2) { |x> }
State s = project psi onto 0
Measure s
```

Accepted by the static checker; the result is empty with no diagnostic on
`origin/main` 7e0c3017 and on the LISS-0614 branch (rerun by the finder of
LISS-0617). The checker context reports the cause as tuple values never
equalling the label `0` (unverified here).

## Acceptance notes

Not defined.

## Adjudicator decision points

Whether, when, and in which issue to fix this.

## Fact check

Pending. Found by the separate context that checked LISS-0617 to LISS-0622.
