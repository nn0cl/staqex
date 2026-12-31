# LISS-0627: `ForEach` blocks with the same loop variable share qubits

- Status: implemented 2027-01-01 (Phase 2); Phase 3 and delivery pending.
  Priority P0 (silent wrong result). Found 2026-12-31 by the separate context that checked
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

## Cause (confirmed by the fact check)

Two independent causes.

1. Simulator, `runtime/evaluation/static_foreach.py`: the wire name
   `__foreach_<element>_<index>` ignores the register, and every block binds the
   element to `|0>` again, over a live value.
2. QASM and QPU IR, the ForEach branch of
   `scientific_semantic/operation_projection.py`: the qubit is the element index
   alone, with no register offset. Ordinary States are also numbered from 0.

## Fact check

2026-12-31, separate context (subagent) at 652a9b25 and `origin/main` 548bd5b6,
same behavior on both. Nothing was submitted to a provider.

| Source form | Simulator | QASM |
|---|---|---|
| One register, same loop variable twice | wrong | right |
| One register, different loop variables | wrong (two separate qubits) | right |
| Two registers, same loop variable | wrong | wrong |
| Two registers, different loop variables | right | wrong |
| Register element and an ordinary State | right | wrong |
| One block, two gates | right | right |
| Nested `ForEach` | `check` ok; `run` errors, `inspect` traceback | nested part dropped |

- `run` is affected, not only `inspect`: in one program an unrelated State
  became vacuum, and `run` printed nothing and exited 0.
- The wrong QASM reaches provider submission (`submit_live_qpu` with a local
  fake adapter). The static checker detects none of this.
- Specifications: the static Hilbert kernel expands `forEach` over the factors
  of the register. F01 of `evaluator-static-foreach-elaboration.md` pins the
  wire name, so a fix changes that specification and the LISS-0583 tests. When a
  register is initialized is not specified.
- No duplicate record found. Related QASM defects:
  [LISS-0628](LISS-0628-qasm-projection-defects-in-registers.md).

A third cause, found while writing Red: in the statement loop, the cleanup
after a user function call removes the element wire.

## Proposed fixes (not approved)

1. Reject what cannot be lowered correctly. Small; rejects valid programs.
2. Recommended: one register layout for both paths. Identity is (register,
   index), initialized once; QASM offsets registers by declaration order and
   places ordinary States after them, also for `qft` and `cqft`.
3. One elaboration step shared by the simulator and the backends. Needs an ADR.

## Adjudicator decision points

2026-12-31: the Adjudicator decided to fix this first. Design accepted and
Red written: [ADR 0236](../architecture/adr/0236-register-element-layout.md),
[specification](../specs/staqex-register-element-layout.md).
Phase 2 implemented 2027-01-01. S01 `main_burst_spectrum` is no longer
emitted as QASM (R06).
