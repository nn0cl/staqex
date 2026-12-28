# ADR 0232: `phase` is a physical phase; interference path phase gets its own name

## Status

Accepted (proposed 2026-12-27, accepted 2026-12-28). Acceptance authorizes no test or code change by itself.

## Context

`phase(src, θ[, only])` is specified as a "coordinate phase (shared amp intact)" and stores its factor beside the amplitude. Gates, time evolution and QASM export do not read it, so a value-specific phase is silently lost ([LISS-0610](../../issues/LISS-0610-phase-not-applied-by-gates-and-evolution.md)).

The one construct serves two different purposes:

1. a phase of the state, which later gates must see (A02 and A04 mark a value before `grover_diffuse`);
2. a relative phase between two branch values that only `interfer` compares (example B05, specification §5.10, SV-14, SV-18). Here `interfer(x, phase(x, pi))` cancels. As a phase of the state, that factor is global and nothing would cancel.

## Decision

1. `phase(src, θ[, only])` multiplies the shared amplitude of the matching components. Every later operation sees it. Without `only` it is a global phase and unobservable unless controlled.
2. `path_phase(src, θ[, only])` is the relative phase of a branch value for interference. It keeps today's per-coordinate factor.
3. A `path_phase` result may be consumed by `interfer` only. Any other use is a compile diagnostic, so the factor cannot be silently ignored.
4. QASM export of a `phase` it cannot emit is rejected with a capability diagnostic. Emitting phase gates is a later change.

## Alternatives

- Keep one name and fold the stored factor into the amplitude when a gate or evolution touches the coordinate. No source or test changes, but the same line then means a physical phase or a path phase depending on what follows.
- Keep the meaning and reject gates and evolution after a non-trivial coordinate phase. Stops wrong results, but a physical phase followed by a gate stays impossible to write.

## Evidence

On 2026-12-27 a temporary copy made only Decision 1. Of 44 compared programs (`examples/` and the gauge fixture), one changed: B05. `pytest tests/` gave 3,133 passed and 1 failed (`test_interfer_cancel_is_vacuum`); spec verification 159/161 (`sv14-destructive-Vacuum`, `sv14-double-slit-cancel`). All three use `phase` as a path phase. The two wrong rows of LISS-0610 gave the expected values.

## Consequences

Source that uses `phase` for interference must change to `path_phase`: B05, the specification example, SV-14, SV-18 and one test. These edits need an approved classification before they are made. A user program that relies on the old meaning changes result without a diagnostic if it uses `phase` before `interfer`; whether `interfer` should warn on a `phase` operand is decided in the specification.
