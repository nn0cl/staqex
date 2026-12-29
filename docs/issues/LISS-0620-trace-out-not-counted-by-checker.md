# LISS-0620: The static checker rejects an explicit `trace_out` of an entangled coordinate as an implicit discard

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

2026-12-30, separate context (subagent) on the branch at 240468a2 and on
`origin/main` 7e0c3017. It received the records, specifications and code. It ran
no test suite and prototyped no fix. "Accepted" means the static checker reports
no hard diagnostic. Paths are relative to `compiler/staqex/`.

**Confirmed for the statement form; the record mixed two causes.**
Entanglement is not needed: `State a = |+>`, `State b = |0>`, `trace_out(a)`,
`Measure b` reports implicit discard of `a`. `State z = trace_out(a)` with
`Measure b tracing_out z` is accepted.

Cause: `hir_analysis/block_analysis.py:149` consumes `trace_out` arguments only
for a binding, not for a bare statement. The `LINEAR_DUPLICATE_USE` on `c` is
unrelated: the checker treats single-name `cnot(c, t)` as moving both arguments
(ADR 0168; ADR text not read).

Proposed (not approved): A, recommended, S: consume for the statement too.
