# LISS-0628: further QASM projection defects around registers

- Status: proposed; fact check pending. Priority to be decided. Found
  2026-12-31 by the separate context that checked
  [LISS-0627](LISS-0627-foreach-blocks-share-register-wires.md).

## Observations

Reported at 652a9b25 with the same behavior on `origin/main` 548bd5b6; not
reproduced separately.

1. `State<Int> observed = Coin()` gets no qubit, so `Measure observed` measures
   `q[0]`, a register element. The B10 example is affected.
2. `qft` ignores the register offset: a second register's QFT acts on `q[0..]`.
   In S01 `main_burst_spectrum.sqx`, `qft` and `cqft` use different qubits.
3. Inside `ForEach`, `apply(rx(pi / 2.0), q)` emits `rx(0.0)`.
4. Inside `ForEach`, `apply(U, q)` with an Operator variable emits no gate,
   while the simulator applies it.

Found 2026-12-31 while designing LISS-0627; fact check pending.

5. `Operator F = qft(register)` emits the QFT gates at the declaration, even if
   `F` is never applied. The simulator applies nothing there.
6. `apply(F, burst, probe)` with such an operator emits nothing. In S01 the
   gates reach those States only where their qubit numbers overlap the
   register's.

## Acceptance notes

Not defined. Existing QPU IR tests pin the `measure q[0]` of item 1.

## Adjudicator decision points

Whether, when, and in which issue to fix these.
