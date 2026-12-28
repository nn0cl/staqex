# AI Work Trace: design of discarding an entangled coordinate (LISS-0614)

## Request

- Date: 2026-12-28
- Request: design only for LISS-0614, comparing a faithful representation with rejection.
- Current phase: Architecture Path, design only.
- Canonical issue: [LISS-0614](../../issues/LISS-0614-discard-of-entangled-coordinate.md)

## Context Ledger

- Included: LISS-0614; ADR 0233; `joint.py`, `trace_reduction.py` and the `trace_out` callers on `claude/liss-0613-phase-project-copies` (`26ccb8cd`); readers of `amplitude_marginal`.
- Omitted: provider adapters, QASM backend, `DensityState` internals.
- 2026-12-29: ADR 0234 and the specification approved by the Adjudicator.
- Open decisions: phase approval; a separate Issue for live correlated operands.

## Routing

- Model/assistant/tool: Claude Code (Claude Sonnet 5.6), review isolation `same_context`.
- Privacy constraints: repository content only.

## Verification

- Probes and scratch prototypes outside the repository, on snapshots of `791d652f` and `26ccb8cd`, Python 3.12.6, simulator.
- Full `pytest tests/` on the unchanged `26ccb8cd` snapshot: 3,194 passed, 3 failed (`test_liss_0606_legacy_retirement.py`).
- Rename-only prototype, with the S02 benchmark file deselected: 3,188 passed, 5 failed (the same 3, the S02 seed-0 selection, and the `sqrt(mass)` assertion of LISS-0611).
- Same prototype plus `project` taking over its source, full suite: 3,193 passed, 4 failed (the same 3 and the LISS-0611 assertion).
- Not run: `scripts/run-regression-tests.py`, spec verification.
- Same-context self-review: rebinding and the per-environment operations are designed but not prototyped.

## Changed Files

- `docs/architecture/adr/0234-discard-keeps-environment.md`, `docs/architecture/README.md`, `docs/architecture/current-decision-register.md`
- `docs/specs/staqex-discard-keeps-environment-acceptance.md`
- `docs/issues/LISS-0614-discard-of-entangled-coordinate.md`
- this trace

## Next Safe Action

- After LISS-0611 to LISS-0613 reach `main`, ask for Phase 1 approval.
