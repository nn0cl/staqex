# LISS-0625: The static checker accepts use of a projected source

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

`apply(H, psi)`, `expect(Z, psi)` and `cnot(psi, t)` after
`State s = project psi onto 0` are accepted statically and, on the LISS-0614
branch, fail only at run time. Reported by the checker context; not reproduced
separately.

## Acceptance notes

Not defined.

## Adjudicator decision points

Whether, when, and in which issue to fix this.

## Fact check

Pending. Found by the separate context that checked LISS-0617 to LISS-0622.
