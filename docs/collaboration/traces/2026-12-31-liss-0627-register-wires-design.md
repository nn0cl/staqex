# LISS-0627 design: register element layout

Path: Architecture Path, design only. Requested by the Adjudicator
("fix 0627 first"). Phase 1 is not approved.

## [DESIGN CHECK]

- Scope and expected behavior: one wire per (register, index) in the simulator
  and in the canonical QPU projection; R01–R07 of the specification.
- Specifications and files inspected: `static_foreach.py`,
  `operation_projection.py`, `evolution_operations.py`, `register_expansion.py`,
  `qpu_ir_fourier.py`, the static `forEach` elaboration specification, the
  register examples.
- Component boundaries: no new port, adapter or dependency. Changes stay in
  the existing runtime, projection and compatibility lowering modules.
- Constraints: no new syntax; accepted output of programs without `ForEach`
  is kept.
- Unresolved: decisions in ADR 0236; LISS-0628.
- Context: the sources above; providers and unrelated backlog omitted.
- Routing: host; a subagent only for the required check of LISS-0628.
- Evidence contract: no AI runtime output.
- Verification: Red tests for R01–R07, amended F01 tests, all blocking suites,
  example comparison for `inspect` and `emit-qasm`.

## Measurements

Prototypes in a scratch copy of `codex/liss-0104-amplitude-display`
(`08328825`), Python 3.12.6, macOS. No prototype is committed.

- Separate registers and States in every program: 22 tests failed, 3256
  passed. Four of them, outside LISS-0583, pin output where a State lives on a
  declared register.
- ADR 0236 rule: 18 tests failed, 3260 passed. All 18 are LISS-0583 `forEach`
  tests (wire name; their joint double has no `variables()`).
- Examples, ADR 0236 rule: `emit-qasm` qubit count changes A01 11 to 14, A10 3
  to 5, B11 3 to 5; S01 `main_burst_spectrum.sqx` is rejected. B10, B15, A08
  keep their counts.
- Simulator change, 100 examples (`inspect --seed 0`): after normalizing wire
  names and paths, no output differs. Three lines of difference were caused by
  the comparison script replacing the program name `probe`.

## Why S01 is rejected

It runs `ForEach` with `H` over `register`, then applies `qft(register)` to the
States `burst` and `probe`. The current output puts the `ForEach` gates on the
qubits that also carry those States, which the simulator keeps separate. The
`qft` gates reach the States only through that overlap.

## Next Safe Action

The Adjudicator accepts or changes ADR 0236 and the specification, then
approves Red.
