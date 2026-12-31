# ADR 0236: A register element is one wire, identified by register and index

## Status

Accepted by the Adjudicator on 2026-12-31 with the specification (LISS-0627).
Phase 1 Red approved
the same day; Phase 2 implementation approved on 2027-01-01.

Amendment to decision 3 accepted by the Adjudicator on 2027-01-01 (see below);
its Phase 1 Red and Phase 2 implementation were approved the same day.

## Context

`ForEach` over a `QubitRegister` is lowered twice, and both lowerings lose
which register an element belongs to
([LISS-0627](../../issues/LISS-0627-foreach-blocks-share-register-wires.md)).
The simulator names the wire by loop variable and index and sets it to `|0>`
again in every block. The canonical QPU projection uses the index alone as the
qubit, so it collides with other registers and with ordinary States. `check`
reports nothing, and the wrong QASM reaches provider submission.

The projection has a second, older assumption: ordinary States are numbered
from 0, on top of the register qubits. Some accepted outputs depend on it (a
register is declared and one State lives on it). It also carries the register
Fourier operators: `qft(register)` is emitted on the register's qubits, and a
later `apply` of that operator to States emits nothing.

## Decision

1. A register element is identified by (register, index). It is one wire, set
   to `|0>` once, at the first `ForEach` that reaches it. Later blocks act on
   the same wire.
2. When `main` contains a `ForEach`, the canonical projection gives registers
   consecutive qubits in declaration order, and places ordinary States and
   evolution seeds after them. `qft`, `iqft`, `cqft` and `ciqft` use their
   registers' positions.
3. When `main` contains a `ForEach` and applies a register Fourier operator to
   States, the projection is unavailable. It rejects instead of guessing which
   qubits the operator acts on.
4. A program without `ForEach` is projected as before.

## Alternatives

- Separate registers and States in every program. Changes accepted output for
  programs that declare a register and keep one State on it.
- Model `apply(qft(register), states)` in the projection. The complete answer,
  but it decides what a register operator applied to States means. Separate
  decision.
- Reject every `ForEach` program that the current projection gets wrong.
  Smaller, but removes QASM output from four examples instead of one.

## Consequences

- The simulator wire name changes, which amends F01 of
  [the static `forEach` elaboration specification](../../specs/evaluator-static-foreach-elaboration.md).
- The QASM of `ForEach` programs uses more qubits and different indices.
- Defects of the same projection stay open (LISS-0628), including B10, whose
  measured `Coin` State still reads a register element.
- `ForEach` programs and other programs follow two layout rules. A later
  decision on register operators should remove that split.

## Amendment to decision 3 (accepted 2027-01-01)

Why: the implementation rejects only `State ... = apply(F, ...)`. Many other
spellings still emit QASM that disagrees with the simulator
([LISS-0627](../../issues/LISS-0627-foreach-blocks-share-register-wires.md)).
The wording "applies ... to States" invites a check per spelling.

Replace decision 3 with:

3. When `main` contains a `ForEach`, a register Fourier constructor (`qft`,
   `iqft`, `cqft`, `ciqft`) may appear only as the whole value of an
   `Operator` declaration in `main` whose name is referenced nowhere. In every
   other case the projection is unavailable.

This allows what the projection can express, a declaration, and rejects
everything else, including spellings that do not exist yet. Alternatives:

- Add the missing spellings to the check. Smaller change in wording, but the
  next new spelling is emitted silently.
- Reject every `ForEach` program that constructs a Fourier operator. Removes
  QASM output from B11 and contradicts R05.

Cost: a program that only mentions such an operator in a harmless way, for
example by observing it, is rejected too.
