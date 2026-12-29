# LISS-0612: State operations bound to a new name copy the coordinate

- Status: done. Completion approved by the Adjudicator on 2026-12-29. In [PR #647](https://github.com/nn0cl/staqex/pull/647), not yet merged.
- Phase: phase-3-refactor. Type: bug fix (Feature Path). Priority P1. Size M (initial M).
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

Accepted: 2026-12-28 (plan). Agent: Claude Code (Claude Sonnet 5.6), reasoning setting N/A. Created 2026-12-28. Size M. Route: single agent, Red/Green/Refactor with approvals. Token estimate: N/A (no comparable baseline). Assumption: no existing program reads a source after these operations. Confidence: medium.

## Phase 1 record

Spec: `docs/specs/staqex-operation-result-takes-wire-acceptance.md`. Tests: `tests/test_liss_0612_operation_takes_wire_red.py`. Python 3.12, macOS: 15 failed, 2 passed. The two that pass are the borrowing cases, which must stay unchanged.

Findings from the probes:

- `check` does not treat an `Evolve` seed under another name as consumed, unlike the plan assumed. `Evolve` seeds are therefore not in the tests or the planned change; decide separately.
- `check` consumes `cnot` controls and the other wire of a two-wire `apply`, so those can no longer be measured. They stay as coordinates, as approved.
- A two-wire `apply` bound to one name has the defect (confirmed with `X[0] * X[1]`).

## Phase 2: stopped on a wrong assumption (2026-12-28)

The plan assumed that no existing program reads a source after these operations. Two operations break it:

- `phase`: `phase(x, theta)` followed by `interfer(x, y)` uses the copy as a second path (`examples/basics/B05_phase_interference`, `tests/test_interference_prune_mvp_red.py`). LISS-0610 gives this use its own name, `path_phase`, and makes `phase` physical.
- `project`: `examples/basics/B19_constrained_selection` reads `psi_0` twice and then calls `trace_out(psi_0)`.

With `phase` and `project` unchanged: `pytest tests/` 3,165 passed, 3 failed (the three LISS-0612 tests for those two operations); spec verification 161/161; `examples/` differ only in B16 rounding and in A02 `inspect`, which no longer lists `marked` after `grover_diffuse` takes its wire.

Approved by the Adjudicator: `phase` and `project` are removed from this Issue, with their three tests. `phase` is to be handled after LISS-0610 merges, `project` separately.

## Result

- `runtime/evaluation/wire_moves.py`: `take_wire` renames the transformed wire and marks the old name as moved.
- A bare statement call (discard name `__...`) leaves the wire where it is.
- When the bound name is another operand (`State c = cnot(c, t)`), behaviour is unchanged.
- `Evolve` seeds, `phase` and `project` still copy.
- `calls.py` and `unitary_ops.py` were already over 300 lines; the new logic is in its own module.

## Found after completion (2026-12-28)

This change also affects `Evolve ... times n` bound to a new name: `times 2` now fails with a moved-read error and `times 1` always measures 0 (both were random on main). Fixed under LISS-0613; do not merge this Issue without that fix.

## Completion

Approved by the Adjudicator on 2026-12-29, with the known gaps recorded in this Issue and LISS-0613.

Process review: see LISS-0613, which records the findings for all three Issues.
