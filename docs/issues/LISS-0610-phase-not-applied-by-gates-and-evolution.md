# LISS-0610: `phase` has no effect on later gates or time evolution

- Status: proposed; awaiting a design decision. No code change.
- Priority P0 (silent wrong result), size L. Architecture Path. Found 2026-12-27 while designing the amplitude display of [LISS-0104](LISS-0104-compiler-simulator-hardware-debugging.md), which it blocks.

## Observed

On main `9fe8ccc6`, Python 3.12.6, simulator. `check` reports no hard diagnostic.

| Program (one wire, start `\|+>`) | Quantum mechanics | Simulator |
|---|---|---|
| `apply(Z, a)`, `apply(H, a)` | 1 | 1 |
| `phase(a, pi)`, `apply(H, a)` | 1 | 0 |
| `apply(Z, a)`, evolve under `X + Z` | P(1) = 0.887 | P(1) = 0.887 |
| `phase(a, pi)`, evolve under `X + Z` | P(1) = 0.887 | P(1) = 0.113 |

The evolution is `exp(-i * H * dur / hbar)` with `H = 1.0 eV * (X + Z)` and `dur = 0.5 fs`.

For the second row, `emit-qasm` also succeeds, and its output has a single `h` and no phase gate.

## Cause

`phase` stores the factor per coordinate and leaves the shared amplitude unchanged (`Joint.phase_copy`). `apply_unitary_on_wires` reads the shared amplitude only. Operations that read `amplitude_marginal`, such as `interfer` and `grover_diffuse`, do see the factor.

The language specification (§5.3) says `phase` is a "coordinate phase (shared amp intact)". It does not say what a later gate or evolution does with it.

## Options

- A. Define `phase` as a physical phase of the state that every later operation sees, and redefine how `interfer` compares branch values (example B05 relies on the per-coordinate factor). Needs an ADR.
- B. Keep the meaning and reject gates, evolution and QASM export applied after a non-trivial coordinate phase. Stops the silent results without deciding the semantics.
- C. Keep the behavior and document it.

Recommendation: A, with B first if A takes long.

## Not checked

Multi-wire programs, `capply` family, dynamic lane, and whether the QASM export is wrong for reasons other than the phase.
