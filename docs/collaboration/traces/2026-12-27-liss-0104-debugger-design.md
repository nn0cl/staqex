# AI Work Trace: LISS-0104 debugger design, first part

## Request

- Date: 2026-12-27
- User request: start the Phase 0 design of the debugger.
- Current phase: Architecture Path, design only.
- Canonical issue: [LISS-0104](../../issues/LISS-0104-compiler-simulator-hardware-debugging.md)
- AI planning record: AIP-0104-001.

## Context Ledger

- Included: LISS-0044, 0103, 0104; ADR 0225; observation specifications; language north star section on debugging; evaluator execution paths; `inspect` and `Snapshot`.
- Omitted: provider adapters, hardware diagnostics, result report design.
- Assumptions: none recorded as decisions.
- Open decisions: acceptance of ADR 0231 and the specification.

## Routing

- Model/assistant/tool: Claude Code (Claude Sonnet 5.6), review isolation `same_context`.
- Privacy constraints: repository content only.

## Adjudicator Decisions

- 2026-12-27: ADR 0231, the specification and the plan were approved.

## Verification

- Probe over `examples/`: statement loop against normal execution, 43 runnable files: 38 same, 2 differ in printed `Inspect` tables, 3 fail the same way.

## Changed Files

- `docs/architecture/adr/0231-simulator-stage-observation.md`, `docs/architecture/README.md`
- `docs/specs/staqex-simulator-stage-observation.md`
- `docs/issues/LISS-0104-compiler-simulator-hardware-debugging.md`
- this trace

## Next Safe Action

- Ask the Adjudicator to accept or revise the proposal. No tests or code before that.
