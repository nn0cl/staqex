# LISS-0627: `ForEach` blocks with the same loop variable share qubits

- Status: proposed; fact check pending. Proposed priority P0 (silent wrong
  result). Found 2026-12-31 by the separate context that checked
  [LISS-0626](LISS-0626-steps-omit-foreach-register-elements.md).

## Observed

Branch `codex/liss-0104-amplitude-display` at a59f1403, Python 3.12.6. `check`
reports no hard diagnostic for either program.

```
// staqex-lane: circuit
QubitRegister<1> reg = system()
ForEach q in reg {
    apply(H, q)
}
ForEach q in reg {
    apply(H, q)
}
State o = |0>
Measure o
```

`inspect` prints `o` = 0 with mass 2.0. `emit-qasm` prints `h q[0];` twice.

```
// staqex-lane: circuit
QubitRegister<1> a = system()
QubitRegister<1> b = system()
ForEach q in a {
    apply(X, q)
}
ForEach q in b {
    apply(H, q)
}
State o = |0>
Measure o
```

`inspect` lists one element. `emit-qasm` declares `qubit[2]` and applies both
gates to `q[0]`.

The checker context reports the same simulator behavior on `origin/main`, and
separate wires when the loop variables differ.

## Cause

Unverified: `static_foreach.py` names a wire `__foreach_<element>_<index>`, so
the register is not part of the name.

## Adjudicator decision points

Whether, when, and in which issue to fix this.
