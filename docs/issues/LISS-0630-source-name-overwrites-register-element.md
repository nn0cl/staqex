# LISS-0630: a source name can overwrite a register element

- Status: implemented and reviewed; not merged; fact checked
- Phase: none (no fix approved)
- Type: bug
- Priority: P0 proposed (silent wrong result)
- Initial planning size: S
- Current planning size: S
- Owner or agent: Claude
- GitHub issue: none
- Parent issue: none
- Depends on: none
- Blocks: none
- Related branch: codex/liss-0630-reserved-names

## Observations

Found 2027-01-01 while designing
[LISS-0626](LISS-0626-steps-omit-foreach-register-elements.md), at `ce647374`,
Python 3.12.6. The work that found it did not cause it.

`check` accepts a program in which a State is named like the internal wire of a
register element, and `inspect` then shows one value where two were computed.

```
// staqex-lane: circuit
pub fn main() -> Unit {
  QubitRegister<2> reg = system()
  ForEach q in reg {
    apply(X, q)
  }
  State __register_reg_0 = |0>
  Measure __register_reg_0
}
```

`inspect --seed 1` lists `__register_reg_0` as 0 with mass 1 and
`__register_reg_1` as 1 with mass 1. Both elements had `X` applied. The QASM
projection was not checked.

## Acceptance notes

Not defined.

## Adjudicator decision points

Whether, when, and in which issue to fix this.

## Fact check

2027-01-01, separate context (subagent) at 30d03697 (compiler equal to
`origin/main` `ce647374`). Confirmed.

- Cause: element wires are ordinary coordinate names, and the lexer accepts any
  name that starts with `_`. Nothing reserves the prefix.
- Worse case, also reproduced by the parent: with
  `State __register_reg_0 = |0>` declared before the `ForEach`, the loop reuses
  the wire. `run` gives 1; the emitted QASM measures the untouched `q[2]`,
  which is 0.
- Other `__` spellings tried (register, loop variable, function, `State __u`,
  `State __expr_stmt`, `Operator __G`) gave no wrong value. Not exhaustive.
- No specification read states a rule either way. No `.sqx` under `examples/`
  and no test source uses a `__` name in a program.

Options: (1) reject every source name that starts with `__`, recommended;
(2) reject only `__register_` and `__foreach_`; (3) generate names the lexer
cannot produce, which changes F01, ADR 0236 and tests.

Not checked: class methods, dynamic-lane bodies, collisions with other
generated names, imports across modules, whether a compiler step lexes
generated `__` names again.

## Design, 2027-01-01

The Adjudicator decided to fix this before LISS-0626. Proposed:
[ADR 0237](../architecture/adr/0237-reserved-name-prefix.md) and the
[specification](../specs/staqex-reserved-name-prefix.md), N01-N06. Not
approved. Planning size: S (the lexer and the hard-code list). Phases after
approval: Red (`tests/test_liss_0630_reserved_prefix_red.py`), Green, Refactor.
