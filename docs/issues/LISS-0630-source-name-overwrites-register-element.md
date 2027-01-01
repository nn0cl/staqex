# LISS-0630: a source name can overwrite a register element

- Status: fact check pending
- Phase: none (no fix approved)
- Type: bug (suspected)
- Priority: to be decided
- Initial planning size: S
- Current planning size: S
- Owner or agent: Claude
- GitHub issue: none
- Parent issue: none
- Depends on: none
- Blocks: none
- Related branch: codex/liss-0626-register-element-listing (records only)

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

Pending.
