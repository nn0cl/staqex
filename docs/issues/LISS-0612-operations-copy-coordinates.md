# LISS-0612: State operations bound to a new name copy the coordinate

- Status: proposed (plan awaiting Adjudicator approval). Opened 2026-12-28.
- Phase: phase-0-design. Type: bug fix (Feature Path). Priority P1. Size M (initial M).
- Owner: Claude Code. Branch: `claude/liss-0612-operation-coordinate-moves`, stacked on LISS-0611.
- Depends on: LISS-0611 (uses its `rename_coords` and moved-read check). Related: LISS-0610 (`phase_copy`).
- Related decision: ADR 0168 (DEC-0002).

## Problem

On main `9fe8ccc6`, `check` reports nothing and this measures 0 or 1 with equal weight, although `H H |0> = |0>`:

```staqex
fn main() -> Unit {
    State a = |0>
    State b = hadamard(a)
    State b = apply(H, b)
    Measure b
}
```

## Cause

Operations write their result into a new coordinate and leave the source. The leftover copy records which-path information, so later interference is lost.

## Inventory (run on the LISS-0611 head, Python 3.12)

| Operation, bound to a new name | Source kept | `check` treats source as consumed |
| --- | --- | --- |
| `hadamard`, `phase`, `project`, `a \|> hadamard` | yes | yes |
| `apply(I, a)`, `grover_diffuse` | yes | not probed |
| `cnot`, `capply`, `toffoli`, `walk_shift` | yes (all wires) | yes for the `cnot` control |
| `apply` of one unitary | no (already renames) | yes |
| `interfer` | no | not probed |
| `Math.*` / `a.sin()`, `a + 1` | yes | no (borrowed) |

To probe in Phase 1: `apply` of a multi-wire unitary bound to one name, `ocapply`, `Evolve` seeds under another name (`evolution_ops.py` copies them), `When`, `map`.

## Proposed rule

The new name takes over the wire the operation transforms; that wire is renamed, not copied.

- One-wire operations (`hadamard`, `phase`, `grover_diffuse`, `project`, identity `apply`, and the pipe forms): the source.
- `cnot`, `capply`, `ocapply`, `toffoli`: the target. Controls stay as coordinates, because they stay entangled.
- `walk_shift`: the position. The coin stays.
- Multi-wire `apply` bound to one name: the first wire, the one the name receives today. The others stay.
- `Evolve` seeds under another name: the seed.

Borrowing operations (`Math.*`, arithmetic, `expect`, `map`) are unchanged. Reading a renamed source fails at runtime, as in LISS-0611. Controls remain readable as today.

## Acceptance

- Given a State, when an operation above is bound to a new name and followed by gates that should interfere, then the distribution equals the one obtained by rebinding the same name.
- Given `cnot(c, t)` bound to a new name, then `c` and the new name have the joint distribution of the two-name form `(c, t) = cnot(c, t)`.
- Given a renamed source is read afterwards, then execution fails with an error naming it.
- Given a borrowing operation, then its source is unchanged and readable.

## Plan

1. Red: tests for each row; finish the probes; check `examples/` and tests for later reads of a renamed source.
2. Green: rename at each operation through one helper, in a focused module.
3. Verify: focused tests, `examples/` before and after, merge check with LISS-0610, all blocking suites on the final commit.

## AI planning record PR-0612-1

Accepted: not yet. Agent: Claude Code (Claude Sonnet 5.6), reasoning setting N/A. Created 2026-12-28. Size M. Route: single agent, Red/Green/Refactor with approvals. Token estimate: N/A (no comparable baseline). Assumption: no existing program reads a source after these operations. Confidence: medium.

## Adjudicator decision points

1. Approve the plan and Phase 1.
2. The wire rule above, in particular that controls stay (recommended).
3. Reading a renamed source: runtime error (recommended, matches LISS-0611).
