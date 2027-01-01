# LISS-0627: `ForEach` blocks with the same loop variable share qubits

- Status: done. Completion approved by the Adjudicator on 2027-01-01. Merged
  into main with [PR #654](https://github.com/nn0cl/staqex/pull/654) (merge
  commit `b8f9a161`) after its three CI checks passed. One question stays open
  for the Adjudicator and is not part of this completion: method and attribute
  spellings of a constructor (the section on them below).
- Verification of `b8f9a161` (2027-01-01, Python 3.12.6, macOS): repository
  sanity, spec 161/161, pytest 3308 passed.
- Priority: P0 (silent wrong result). Found 2026-12-31 by the separate context
  that checked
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

## Open after Phase 2: R06 rejects only one spelling (fact checked)

Found 2027-01-01 in the Phase 3 review, at 894028ed, Python 3.12.6.

R06 and ADR 0236 decision 3 say that a main with `ForEach` that applies a
register Fourier operator to States is rejected. The check sees only a
`StateBind` of the form `State ... = apply(F, ...)` where `F` is the name bound
to `qft`, `iqft`, `cqft` or `ciqft`. These spellings are still emitted, with
the `ForEach` block and `Operator F = qft(register)` of the R06 test,
`State x = |1>`, `State y = |0>` and `Measure y tracing_out x`:

| Spelling | Simulator `y` | Emitted QASM, measured qubit |
|---|---|---|
| `Operator G = F`, then `State (x, y) = apply(G, x, y)` | 0 and 1, 0.5 each | no gate, always 0 |
| `State (x, y) = apply(qft(register), x, y)` | 0 and 1, 0.5 each | no gate, always 0 |
| `apply(F, x, y)` as a statement | 0 and 1, 0.5 each | no gate, always 0 |

A separate context confirmed the three rows (compile, simulator, QASM, and
submission to a local fake adapter) and corrected the rest of this section, as
follows.

- The three emit the same circuit as the program with no `apply`: the QFT gates
  of the declaration `Operator F = qft(register)` on the register qubits, and
  nothing on `x` or `y`. The `apply` itself adds no gate in any of them.
- Passing `F` to a user function is emitted in these forms: statement
  `use(F, x)`, `State (x, y) = use(F, x, y)` returning `(State, State)`, and
  `State x = use(F, x)` returning `Qubit`. `State z = use(F, x)` returning
  `State` is rejected with `QASM_FUNCTION_CALL_UNSUPPORTED`. The simulator
  stops on a program with such a function with ``unknown function `system` ``,
  at 894028ed and at 5fc254a9, so there is no value to compare.
- Further silently wrong spellings: statement `capply(c, F, x)`, one-qubit
  `apply(F, x)` and `State x = apply(G, x)`, and `iqft` with a statement apply.
- Emitted and submitted, while the simulator raises `KernelError`:
  `apply(dagger(F), ...)`, `apply(adjoint(F), ...)`, `apply` of `F * F * F`,
  `1.0 * F` or `compose(F, F)`, and `State (c, x) = capply(c, F, x)`.

At 5fc254a9 (before Phase 2) the four cases above were emitted too, and the
Fourier gates of all four overlapped `x` and `y`, since States started at
qubit 0.

Because there are this many spellings, rejecting by spelling is likely to miss
some again. A rule that does not depend on it is: in a main with `ForEach`,
reject when a register Fourier constructor appears anywhere together with any
use of an operator that is not a `ForEach` body or a plain gate. Its exact form
is a design decision.

Closed 2027-01-01 by the amendment of ADR 0236 decision 3 (R06b-R06d): in a
`main` with `ForEach`, the spellings above are now rejected.

## Open: a constructor named without a call is not seen (fact checked)

Found 2027-01-01 in the Phase 3 review of R06b-R06d, at f8b66394, Python
3.12.6. ADR 0236 decision 3 lets a constructor appear only as the whole value of
an `Operator` declaration. The check looks for calls, so these compile with no
hard diagnostic, are emitted with the `ForEach` block, and reach submission to a
fake adapter, with nothing on `x` or `y`:

- `State (x, y) = apply(register |> qft, x, y)`
- `Operator make = qft`, `Operator F = make(register)`, then
  `State (x, y) = apply(F, x, y)`
- bare `Operator F = qft`, then `apply(F, x, y)`
- `apply(register |> qft, x, y)` as a statement

The binding forms stop in the simulator (for the pipe form, `run` reports an
unrelated ``unknown function `system` ``). The statement form runs with exit 0
and ignores the `apply`, as the QASM does; see
[LISS-0629](LISS-0629-pipe-in-main-drops-statements.md).

Closed 2027-01-01: a constructor name alone is now rejected too (R06c).

## Open: method and attribute spellings of a constructor (fact checked)

Found 2027-01-01 in the Phase 3 review of cf71bbf3, Python 3.12.6. These
compile with no hard diagnostic and are emitted with the `ForEach` block,
because the constructor name sits in an attribute node, not in a name or a
call: `apply(register.qft(), x, y)`, `Operator F = register.qft()`, and
`Operator F = lib.qft` followed by `apply(F, x, y)`. The simulator stops on all
three with a `KernelError`, so no program that runs gives a different value.

A separate context confirmed this and tried 13 receiver spellings in `main`:
none builds or applies a transform in the simulator. A program still runs when
such an expression is never used (an unused local in a method, an uncalled
`fn`); those are emitted too. The only fields the check misses are the names of
attribute nodes. Whether to reject them is for the Adjudicator.

## Process review

2027-01-01, same context. Operational problems found. Disposition agreed
by the Adjudicator: record as lessons in the process lessons log. No planning
record is written after the fact.

1. The R06 rejection was keyed on one source spelling. The other spellings were
   probed only at the Phase 3 review, which needed an ADR amendment and two
   further rounds. This is a recurrence already noted on the open lesson
   `changing-an-operation-needs-every-lowering-path`.
2. The issue states no planning size and has no AI planning record, though the
   change spans several modules and phases. Lesson
   `record-planning-size-before-design`.
