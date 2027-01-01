# LISS-0631: a register declared in a user function stops the simulator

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

`check` accepts the program; `inspect` ends in a traceback,
``KernelError: unknown function `system` ``. With `--steps` it prints
``RUNTIME_ERROR: unknown function `system` ``.

```
// staqex-lane: circuit
fn f() -> State<Qubit> {
  QubitRegister<2> r = system()
  ForEach q in r {
    apply(X, q)
  }
  return |0>
}
pub fn main() -> Unit {
  f()
  State a = |0>
  Measure a
}
```

The same message is mentioned, for other programs, in
[LISS-0627](LISS-0627-foreach-blocks-share-register-wires.md); no record of its
own was found. Whether a function may declare a register was not checked.

## Acceptance notes

Not defined.

## Adjudicator decision points

Whether, when, and in which issue to fix this.

## Fact check

Pending.
