# LISS-0628: further QASM projection defects around registers

- Status: proposed; items 1-6 fact checked, item 7 fact check pending. Priority to be decided. Found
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

Found 2026-12-31 while designing LISS-0627.

5. `Operator F = qft(register)` emits the QFT gates at the declaration, even if
   `F` is never applied. The simulator applies nothing there.
6. `apply(F, burst, probe)` with such an operator emits nothing. In S01 the
   gates reach those States only where their qubit numbers overlap the
   register's.

Found 2026-12-31 by the separate context that checked items 1-6; fact check
pending.

7. `State (x, y) = cnot(a, b)` maps `x` to the target's qubit and gives `y`
   none. With `a` = 0 and `b` = 1 the simulator gives `x` = 0 and the QASM
   measures 1. The `capply` branch has the same pattern.

## Fact check of items 1-6

2026-12-31, separate context (subagent) at 2318ebe5 (source equals
`origin/main`), Python 3.12. Submission was tested with a local fake adapter
only. The existing test suite was not run by the check.

| Item | Result | Notes |
|---|---|---|
| 1 | confirmed | Any measured name without a qubit falls back to `q[0]`. 11 examples do so (B01, B09, B10, B12, B13, B14, B17, B18, B19, A07, S01 comms channel). Two existing tests pin `measure q[0]` for a `Coin` program. |
| 2 | confirmed | `cqft` is also wrong when the target register is declared before the control. |
| 3 | confirmed, wider | Also outside `ForEach` (`rx(t * 2.0)`). An unreadable angle is rendered as `0.0`, against the capability rejection contract. |
| 4 | confirmed | Also without `ForEach`: `apply(U, a)` emits no gate. B09 emits a circuit with no gates. |
| 5 | confirmed | `test_qft_basic_gate_lowering_red.py` and `test_controlled_qft_red.py` require emission at the declaration. |
| 6 | confirmed | For S01 the check's own statevector script gives `probe` = 1 with probability 0.5 from the QASM; `inspect` gives 0. |

All reach provider submission. No existing issue records them; LISS-0372 fixed
the angle case of item 3 only in the older lowering.

## Acceptance notes

Not defined. Existing QPU IR tests pin the `measure q[0]` of item 1.

## Adjudicator decision points

Whether, when, and in which issue to fix these.

## Added 2027-01-01: a statement-form `apply` emits no gate

Found by the separate context that checked the R06 gap of
[LISS-0627](LISS-0627-foreach-blocks-share-register-wires.md), and reproduced
in the parent context, at 894028ed, Python 3.12.6. It is item 8 of this record.

`State x = |1>`, `apply(H, x)`, `Measure x`: the simulator gives 0 and 1, 0.5
each. The emitted QASM is `x` and `measure`, with no `h`, with or without a
`ForEach` in the program.

