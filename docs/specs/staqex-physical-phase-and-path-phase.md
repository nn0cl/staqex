# Staqex physical phase and path phase

## Status

Approved 2026-12-28 and implemented for LISS-0610 under [ADR 0232](../architecture/adr/0232-phase-is-a-physical-phase.md). Scenario 8 also covers the Host parametric QASM route.

## Acceptance scenarios

1. Given `State a = |+>` and `phase(a, pi, 1)`, when `apply(H, a)` is measured, then the result is 1, as with `apply(Z, a)`.
2. Given the same start, when the state evolves under `X + Z`, then `phase(a, pi, 1)` and `apply(Z, a)` give the same distribution.
3. Given `phase(a, θ)` without `only`, then no measurement distribution changes.
4. Given `grover_diffuse` after a value-specific `phase`, then the result is the same as before this change.
5. Given `interfer` with a `path_phase` operand, then B05 and the destructive-cancel cases give the results they give today with `phase`.
6. Given a `path_phase` result used by a gate, evolution, `Measure` or `tracing_out`, then compilation reports `PATH_PHASE_CONSUMER_ERROR`. Passing it to a function or returning it is also such a use.
7. Given `interfer` with a `phase` operand, then compilation reports `INTERFER_PHASE_OPERAND_ERROR`, which names `path_phase`. Such an operand is a `phase` call or a name bound directly by one, with or without `only`; it is not traced through later operations.
8. Given `emit-qasm` for a program containing a value-specific `phase` (with `only`), then it rejects with a capability diagnostic and emits no program.
9. Given `emit-qasm` for a program whose only phases have no `only`, then it emits as before, because a global phase needs no gate.

## Out of scope

Emitting phase gates, controlled phase through `capply`, the dynamic lane, and amplitude display (LISS-0104).
