# Register element layout

Status: approved 2026-12-31, implemented 2027-01-01 (LISS-0627, [ADR 0236](../architecture/adr/0236-register-element-layout.md)).

## Acceptance

```gherkin
Scenario: R01 two blocks over one register act on the same wires
  Given QubitRegister<1> reg
  And two ForEach blocks over reg, each applying H
  When the program is simulated
  Then there is one element wire for reg, with value 0 and mass 1
  And the total mass of the state is 1

Scenario: R01b a user function call does not reset an element
  Given a ForEach block applying X over a register
  And a user function call, then another block applying X over the same register
  When the program is simulated
  Then the element has value 0 with mass 1

Scenario: R02 the loop variable name does not decide identity
  Given one register visited by two blocks with different loop variables
  When the program is simulated
  Then both blocks act on the same wires

Scenario: R03 registers do not share wires
  Given QubitRegister<1> a and QubitRegister<1> b
  And a block applying X over a and a block applying H over b, both with loop variable q
  When the program is simulated
  Then the element of a is 1 with mass 1
  And the element of b is 0 and 1 with mass 0.5 each
  And the emitted QASM applies x to one qubit and h to another

Scenario: R04 a register element and a State do not share a qubit
  Given a ForEach over a register and a measured State declared with a ket
  When QASM is emitted
  Then the measured qubit receives no ForEach gate

Scenario: R05 register Fourier operators follow the layout
  Given a second register with a ForEach block and qft over that register
  When QASM is emitted
  Then the qft gates use the same qubits as the ForEach gates

Scenario: R06 a Fourier operator applied to States is rejected with ForEach
  Given a program with a ForEach that applies qft(register) to States
  When QASM is emitted
  Then emission fails with E_QPU_CANONICAL_PROJECTION_UNAVAILABLE
  And no QASM is produced

Scenario: R07 programs without ForEach are unchanged
  Given a program that declares a register and has no ForEach
  When QASM is emitted
  Then the output is the same as before this change
```

## Proposed revision of R06 (2027-01-01, not approved)

R06 above stays. These are added, for
[the proposed amendment of ADR 0236](../architecture/adr/0236-register-element-layout.md).

```gherkin
Scenario: R06b any other use of a declared Fourier operator is rejected
  Given a program with a ForEach and Operator F = qft(register)
  When F is used in any way: under another name, inside another operator
    expression, with apply or capply, as a statement or a binding, inside a
    ForEach body, or passed to a user function
  And QASM is emitted
  Then emission fails with E_QPU_CANONICAL_PROJECTION_UNAVAILABLE
  And no QASM is produced

Scenario: R06c a Fourier constructor outside a declaration is rejected
  Given a program with a ForEach
  When qft, iqft, cqft or ciqft appears anywhere but as the whole value of an
    Operator declaration in main: inline in apply or capply, inside another
    expression, or in a user function
  And QASM is emitted
  Then emission fails with E_QPU_CANONICAL_PROJECTION_UNAVAILABLE

Scenario: R06d declaring Fourier operators is still emitted
  Given a program with a ForEach that declares qft, iqft and cqft operators
  And never references them
  When QASM is emitted
  Then emission succeeds as R05 describes
```

The same register identity applies to the compatibility AST lowering
(`lower_unit_to_circuit`). The direct-AST form `register(N)`, which has no
register name and which the compiler rejects, keeps its current wire name.

F01 of
[`evaluator-static-foreach-elaboration.md`](evaluator-static-foreach-elaboration.md)
is amended for named registers: the wire is `__register_<register>_<index>`,
and a wire that already exists is not bound again. F02–F08 are unchanged.

## Not covered

`ForEach` inside `ForEach`; the items of
[LISS-0628](../issues/LISS-0628-qasm-projection-defects-in-registers.md) other
than the register offset of `qft` in `ForEach` programs; a measured name that
has no qubit of its own, such as a `Coin` State, which still falls back to
`q[0]` (B10); source labels for element wires
([LISS-0626](../issues/LISS-0626-steps-omit-foreach-register-elements.md)).
