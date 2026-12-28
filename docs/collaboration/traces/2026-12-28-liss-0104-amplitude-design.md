# AI Work Trace: design of amplitude observation (LISS-0104)

## Request

- Date: 2026-12-28
- User request: start the design of the amplitude display.
- Current phase: Architecture Path, design only.
- Canonical issue: [LISS-0104](../../issues/LISS-0104-compiler-simulator-hardware-debugging.md)

## Context Ledger

- Included: LISS-0104; ADR 0231 and its specification; `cli_steps.py`, `stage_observation.py`, `joint.py`; the `joint.py` change on `claude/liss-0613-phase-project-copies`.
- Omitted: provider adapters, dynamic lane, density-matrix internals.
- 2026-12-28: ADR 0233 and the specification approved by the Adjudicator.
- Open decisions: implementation approval; LISS-0614.

## Routing

- Model/assistant/tool: Claude Code (Claude Sonnet 5.6), review isolation `same_context`.
- Privacy constraints: repository content only.

## Verification

- Probes on main `791d652f` recorded in LISS-0614.

## Changed Files

- `docs/architecture/adr/0233-observed-amplitudes.md`, `docs/architecture/README.md`
- `docs/specs/staqex-simulator-amplitude-observation.md`
- `docs/issues/LISS-0104-compiler-simulator-hardware-debugging.md`, `docs/issues/LISS-0614-discard-of-entangled-coordinate.md`
- this trace

## Next Safe Action

- After LISS-0611 to LISS-0613 reach `main`, ask for approval of the implementation plan.
