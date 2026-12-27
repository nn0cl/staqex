# Staqex physical phase and path phase

## Status

Proposed for LISS-0610. Not approved.

## Acceptance scenarios

1. Given `State a = |+>` and `phase(a, pi, 1)`, when `apply(H, a)` is measured, then the result is 1, as with `apply(Z, a)`.
2. Given the same start, when the state evolves under `X + Z`, then `phase(a, pi, 1)` and `apply(Z, a)` give the same distribution.
3. Given `phase(a, θ)` without `only`, then no measurement distribution changes.
4. Given `grover_diffuse` after a value-specific `phase`, then the result is the same as before this change.
5. Given `interfer` with a `path_phase` operand, then B05 and the destructive-cancel cases give the results they give today with `phase`.
6. Given a `path_phase` result used by a gate, evolution, `Measure` or `tracing_out`, then compilation reports a diagnostic.
7. Given `interfer` with a `phase` operand, then compilation reports a diagnostic that names `path_phase`.
8. Given `emit-qasm` for a program containing `phase`, then it rejects with a capability diagnostic and emits no program.

## Out of scope

Emitting phase gates, controlled phase through `capply`, the dynamic lane, and amplitude display (LISS-0104).
