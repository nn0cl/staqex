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

## Phase 1 Red (2026-12-31)

The Adjudicator accepted ADR 0236 and the specification and approved Red.

Found while writing the tests: in the statement loop, the cleanup after a user
function call removes the element wire, so a later block sets it to `|0>`
again. R01b was added for this. It follows from decision 1; it was not in the
text the Adjudicator accepted. The path that runs `run` on a program with user
functions (deferred State binds) does not execute `ForEach` at all; no wrong
value was seen from that, and it is not changed here.

- New tests: `tests/test_liss_0627_register_layout_red.py` (R01-R07 and the
  compatibility lowering).
- Amended: the LISS-0583 `forEach` tests (element wire name, a joint double
  that lists its wires, one new case: an existing wire is not bound again).
  The amendment expects the implementation to ask the `Joint` which wires it
  holds.
- Result, Python 3.12.6, no source change: 15 failed, 3264 passed; spec
  161/161. The 15 failures are 11 new tests and 4 LISS-0583 tests. The new
  tests that pass are the two R07 guards.
- A throwaway implementation in a scratch copy made the three files pass
  (54 tests). It is not committed, and the full suite was not run on it.

## Phase 2 Green (2027-01-01)

The Adjudicator approved the implementation. No test was changed.

- `register_wires.py` names element wires; `ForEach` binds a wire only when the
  `Joint` does not hold it, and caller cleanup keeps element wires.
- `scientific_semantic/register_layout.py` holds the projection layout. It
  applies only when `main` contains a `ForEach`.
- The compatibility lowering uses the same wire name.

Comparison with 5fc254a9 over the 100 `.sqx` files under `examples/`, Python
3.12.6: `inspect` and `run --seed 1` give the same output (wire names and
directory paths normalised). `emit-qasm` differs in four files: A01 11 to 14
qubits, A10 3 to 5, B11 3 to 5, and S01 `main_burst_spectrum` is now rejected
with `E_QPU_CANONICAL_PROJECTION_UNAVAILABLE` (R06).

## Phase 3 (2027-01-01)

The Adjudicator approved Phase 3. One refactor: the wire name of a `ForEach`
element is chosen in `register_wires.foreach_wire_name` only.
[Review](../reviews/2027-01-01-liss-0627-phase3-review.md), `same_context`.
The review found that R06 rejects only one spelling; a separate context
confirmed it (recorded in LISS-0627).

## R06 revision design (2027-01-01)

The Adjudicator chose to close the gap before delivery.

[DESIGN CHECK]

- Scope: which `ForEach` programs with Fourier operators the canonical
  projection rejects. No change to the simulator, to the layout, or to programs
  without `ForEach`.
- Inspected: ADR 0236, the specification, `register_layout.py`, the AST node
  shapes, the LISS-0627 fact check, the examples that construct a Fourier
  operator (B11, S01 `main_burst_spectrum`).
- Boundaries: the rule stays in `scientific_semantic/register_layout.py`. No
  port, adapter or AI contract.
- Decision for the Adjudicator: the proposed amendment of decision 3.
- Lesson applied: `changing-an-operation-needs-every-lowering-path`; the rule
  is stated as what is allowed, so it does not depend on listing spellings.
- Not covered: the items of LISS-0628, including statement-form `apply` of a
  plain gate; the generic note shown for the rejection.

Prototype in a scratch copy of ed46444f, not committed: a walk over the AST
rejected 23 of 23 other uses and constructions and emitted the two
declaration-only programs; on ed46444f itself, 2 of the 23 were rejected. B11
QASM is the same, and S01 `main_burst_spectrum` stays rejected.

## Phase 1 Red for R06b-R06d (2027-01-01)

The Adjudicator accepted the amendment and approved Red. Tests added to
`tests/test_liss_0627_register_layout_red.py`; no other test changed.

- 20 new cases fail, each because QASM is emitted where the rejection is
  expected.
- Two new cases pass: `State x = apply(F, x)`, which the current check already
  rejects, and R06d, which guards emission of declarations.
- The throwaway prototype, in its scratch copy, passes the whole file.

## Phase 2 for R06b-R06d (2027-01-01)

The Adjudicator approved the implementation. No test was changed.
`register_layout.fourier_used_beyond_declaration` walks the whole unit.

Compared with 447d25dc over the 100 `.sqx` files under `examples/`, Python
3.12.6: `inspect`, `emit-qasm` and `run --seed 1` give the same output.

## Phase 3 for R06b-R06d (2027-01-01)

The rejection rule moved to `fourier_eligibility.py`. The review left one gap
(a constructor named without a call, LISS-0627) and found LISS-0629.

## Phase 1 Red for constructors named without a call (2027-01-01)

The Adjudicator chose to fix the gap, starting from Red. The accepted R06c
("appears anywhere but as the whole value") already covers it, so the
specification is unchanged. Seven cases added, no other test changed; all seven
fail because QASM is emitted. A throwaway change in a scratch copy makes them
and the `qft` tests pass (58 tests; the full suite was not run on it).

## Phase 2 for constructors named without a call (2027-01-01)

The Adjudicator approved the implementation. No test was changed. The rule now
looks at every name, so a call needs no separate check. Over the 100 `.sqx`
files under `examples/`, `inspect`, `emit-qasm` and `run --seed 1` are the same
as at dd84bc77 (Python 3.12.6).

## Phase 3 for constructors named without a call (2027-01-01)

No code change. Method and attribute spellings still pass (LISS-0627).

## Delivery (2027-01-01)

Merged with PR #654 (merge commit `b8f9a161`). The Adjudicator approved
completion the same day; the attribute spellings are delivered as a recorded
gap (LISS-0627).

## Next Safe Action

None for delivery. The process review is agreed and recorded in LISS-0627; the
attribute-spelling question stays open for the Adjudicator.
