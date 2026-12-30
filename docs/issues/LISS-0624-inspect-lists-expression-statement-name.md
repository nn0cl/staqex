# LISS-0624: `inspect` lists the internal name `__expr_stmt`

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

After a bare `trace_out`, `inspect` lists a pseudo-coordinate `__expr_stmt`.
Reported by the checker context; not reproduced separately.

## Acceptance notes

Not defined.

## Adjudicator decision points

Whether, when, and in which issue to fix this.

## Fact check

Pending. Found by the separate context that checked LISS-0617 to LISS-0622.
