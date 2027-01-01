# LISS-0104: Compiler, simulator, and hardware debugging

## Metadata

- Local issue ID: LISS-0104
- GitHub issue: not created
- Initial/current planning size: L / L
- Owner/agent: unassigned
- Adjudicator decision points: checkpoint/diagnostic capabilities; each Slice/phase
- Status/phase: **in progress**; Slice C is implemented in two parts (`inspect --steps` and `--amplitudes`), the other Slices are not started (`phase-0-design`)
- Type/priority/size: diagnostics tooling / P1 / L
- Depends on: LISS-0087, LISS-0094 and LISS-0103
- Branch: `codex/liss-0104-debugger-design` (design); implementation: first part of Slice C

## Acceptance scenarios

1. IR/pass inspection is source-linked, deterministic and does not mutate the
   inspected artifact.
2. simulator checkpoints are non-collapsing capabilities and never become an
   unrequested measurement in a QPU artifact.
3. resource-cost reports identify stage, assumptions and profile snapshot.
4. hardware diagnostic jobs are explicit Host requests with separate results,
   consent and budget.

## Slices and boundaries

| Slice | Scope |
|---|---|
| A | inspection/query VOs and source links |
| B | pass trace and resource-cost report |
| C | simulator checkpoint port/capability |
| D | hardware diagnostic-job contract |
| E | CLI/presentation adapters |

Candidate writes: diagnostic use cases/ports and
`tests/test_debug_evidence_*.py`; semantic mutation, hidden measurement,
provider SDKs and direct UI-to-provider calls are forbidden. Use the
[bounded packet](../architecture/bounded-feature-execution-packet.md).

## Planning

- AIP-0104-001: proposed; L; strong capability review, code assistant per
  bounded diagnostic Slice.

## Phase 0, 2026-12-27: stage-by-stage state observation first

- Proposal: [ADR 0231](../architecture/adr/0231-simulator-stage-observation.md) and the [acceptance specification](../specs/staqex-simulator-stage-observation.md).
- Dependencies: LISS-0087 and LISS-0094 are complete. LISS-0103 is needed for the reports of Slices B and D, not for this part, so it does not block it.
- Order: this part of Slice C first; amplitudes and phase next, after their definition; Slices A, B, D and E unchanged.

Found during design, outside this part:

- On the deferred execution path, `Inspect` reached through a `State` binding prints nothing. Seen in `examples/applied/A09_qkd_corridor/main_qkd_corridor.sqx` and `examples/showcase/S01_quantum_disaster_response/main_route_interference.sqx`, which print their tables only on the statement loop.

## Implementation of the first part of Slice C, 2026-12-27

`inspect --steps` is implemented. Red: 7 of 8 tests failed, the eighth being the unchanged-behavior check. Green: 8 passed.

Over the `.sqx` files under `examples/`, the terminal distribution with and without the observer was the same for all 43 runnable files, and `--steps` ended without a traceback in every case and wrote no files. Five files on which plain `inspect` ends in a traceback complete with `--steps`; plain `inspect` is unchanged.

At `6caa5b0c`, macOS arm64, Python 3.12.6: 13 repository sanity steps passed, spec verification 161/161, `pytest tests/` 3,134 passed in 6 min 39 s, PR-only trace check passed.

### Review (same context)

- `execution.py` grows from 494 to 497 lines. It was retained without a split on 2026-12-26; the new logic is in `stage_observation.py`.
- Gaps: the source line shown is the first line of a statement; `dynamic_qpu` and `foreach` blocks are observed once, as a whole; amplitudes and phase are not shown.
- For the human reviewer: the observer switches off the deferred and plan-specific paths (`orchestration.py`, `execution.py`), so observation does not exercise the path a normal run takes.

## Phase 0, 2026-12-28: amplitude observation

- Accepted 2026-12-28: [ADR 0233](../architecture/adr/0233-observed-amplitudes.md) and the [acceptance specification](../specs/staqex-simulator-amplitude-observation.md).
- Depends on LISS-0610 (done) and on LISS-0611 to LISS-0613 reaching `main`. Related defect: [LISS-0614](LISS-0614-discard-of-entangled-coordinate.md); the display does not depend on its fix.
- Implementation plan after approval: Red for the nine scenarios; then a flag for an inexact reduction, an amplitude field on the observation port, the printer and the option.
- 2026-12-31: [implementation plan](../collaboration/traces/2026-12-31-liss-0104-amplitude-display-plan.md) proposed; Red not approved.

## Implementation of the amplitude display, 2027-01-01

`inspect --steps --amplitudes` is implemented under
[ADR 0233](../architecture/adr/0233-observed-amplitudes.md) and the
[specification](../specs/staqex-simulator-amplitude-observation.md). Red, Green
and Refactor are recorded in the
[trace](../collaboration/traces/2026-12-31-liss-0104-amplitude-display-plan.md),
the [review](../collaboration/reviews/2027-01-01-liss-0104-amplitude-phase3-review.md)
is same-context. This part of Slice C is implemented; this issue stays open for
its other slices.

Open: `foreach` register elements are not listed, so such programs show no
table ([LISS-0626](LISS-0626-steps-omit-foreach-register-elements.md)).
