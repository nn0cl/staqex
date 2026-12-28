# LISS-0610: `phase` has no effect on later gates or time evolution

- Status: done (2026-12-28). Merged into main with [PR #644](https://github.com/nn0cl/staqex/pull/644) (merge commit `4f7f27db`) on the human's instruction, after its three CI checks passed. [ADR 0232](../architecture/adr/0232-phase-is-a-physical-phase.md), the implementation plan and completion were approved on 2026-12-28.
- Priority P0 (silent wrong result), size L. Architecture Path. Found 2026-12-27 while designing the amplitude display of [LISS-0104](LISS-0104-compiler-simulator-hardware-debugging.md), which it blocks.

## Observed (before the change)

On main `9fe8ccc6`, Python 3.12.6, simulator. `check` reports no hard diagnostic. `phase(a, pi, 1)` shifts only the component with value 1, so on one wire it equals `apply(Z, a)`.

| Program (one wire, start `\|+>`) | Expected | Simulator |
|---|---|---|
| `apply(Z, a)`, `apply(H, a)` | 1 | 1 |
| `phase(a, pi, 1)`, `apply(H, a)` | 1 | 0 |
| `apply(Z, a)`, evolve under `X + Z` | P(1) = 0.887 | P(1) = 0.887 |
| `phase(a, pi, 1)`, evolve under `X + Z` | P(1) = 0.887 | P(1) = 0.113 |

The evolution is `exp(-i * H * dur / hbar)` with `H = 1.0 eV * (X + Z)` and `dur = 0.5 fs`.

For the second row, `emit-qasm` also succeeds, and its output is two `h` gates with no phase gate.

Correction, 2026-12-27: the first version of this table used `phase(a, pi)` without a value and gave wrong expected results for it. That form shifts the whole state, which is a global phase with no observable effect, and the simulator result there is right.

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

## Implementation plan (approved 2026-12-28)

Acceptance: [physical phase and path phase](../specs/staqex-physical-phase-and-path-phase.md). One branch, one PR, in Red, Green, Refactor order.

1. Red: add `tests/test_liss_0610_physical_phase_red.py` for the nine scenarios.
2. Green: `phase` multiplies the shared amplitude; add `path_phase` to the prelude, type check, runtime and semantic classification; add the two diagnostics; reject value-specific `phase` in QASM export.
3. Refactor, update specification §5.3 and §5.10, run all blocking checks.

### Test and source changes to existing files

Each keeps its expected result; only the spelling `phase` becomes `path_phase`.

| File | Change |
|---|---|
| `tests/test_interference_prune_mvp_red.py` | `test_interfer_cancel_is_vacuum` |
| `tests/spec_verification/suites/sv14_complex_phase_interference.py` | destructive cases and `sv14-constructive-Dirac` |
| `tests/spec_verification/suites/sv18_physical_axioms.py` | `sv18-interfer-shared-ok` |
| `examples/basics/B05_phase_interference/phase_interference.sqx` | interference phase |
| `docs/specs/staqex-language-specification.md` | §5.3 table and §5.10 example |
| `examples/showcase/S01_quantum_disaster_response/main_route_interference.sqx` | comment only: its two phases are global, so they cause no interference |

No assertion is removed or loosened.

### Effect on QASM export

On 2026-12-28, `emit-qasm` succeeds for A02 and A04, which use a value-specific `phase`, although its output cannot carry that phase. After this change both are rejected. A01, the S01 route program and the gauge fixture still emit. No test found by search exports A02 or A04.

### Diagnostic names

`PATH_PHASE_CONSUMER_ERROR` and `INTERFER_PHASE_OPERAND_ERROR`. The QASM rejection code follows the emitter's existing rejection naming.

### Stop conditions

Return for a decision if another existing expectation changes, or if a consumer outside this plan needs a new behavior.

## Result

- Red: 18 of 21 tests failed; the other three described unchanged behavior. Green: all passed, after adding one test for the Host parametric QASM route, which emits from the compiled QPU IR and bypasses the source rejection.
- Existing tests changed exactly as listed. Specification verification returned to 161 of 161.
- `phase` also reaches later gates through the pipe form and on an entangled pair.

## Known limits

- QASM rejection scans the whole linked program, so an unused function with a value-specific `phase` also blocks emission.
- `interfer` does not trace a `phase` result through later bindings or function returns.
- `runtime/joint.py` and `runtime/evaluation/calls.py` were already over the 300-line guide; this change adds a few lines and does not split them.
- Found during checks and also present on main `9fe8ccc6`: calling a `fn` on a state can lose its phase, including a physical `phase`, and give a wrong distribution. An earlier version of this line said `return apply(Z, x)` works; it does so only when the result reuses the argument's name. Tracked as LISS-0611. Not part of this Issue.

## Completion

2026-12-28. Process review: no operating-contract deviation or operational problem found.
