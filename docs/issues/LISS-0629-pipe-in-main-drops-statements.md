# LISS-0629: a `|>` anywhere in `main` drops every statement-form operation

- Status: proposed; reproduced. Proposed priority P0 (silent wrong result).
  Found 2027-01-01 by the separate context that checked the last gap of
  [LISS-0627](LISS-0627-foreach-blocks-share-register-wires.md).

## Observed

At f8b66394 on `codex/liss-0627-register-wires`, Python 3.12.6. `check` reports
no hard diagnostic.

```
QubitRegister<1> r = system()
State x = |0>
State z = |0>
apply(X, x)
apply(r |> qft, z)
Measure x tracing_out z
```

`run` prints 0. Without the line with `|>` it prints 1. The parent context
reproduced both.

The finder reports, not reproduced here: a `Pipe` anywhere in `main` selects the
`pure_transformation` plan (`runtime_nodes.py`), and
`execute_pure_transformation_plan` (`orchestration.py`) then takes the deferred
path without the `_main_deferred_eligible` check; that path runs `StateBind`
only. `inspect` on such a program ends in an `AssertionError`
(`observation_deferred.py`). Whether a `|>` with a user function does the same
is not known.

Whether `origin/main` behaves the same was not run; this branch does not change
those two files.

## Acceptance notes

Not defined.

## Adjudicator decision points

Whether, when, and in which order with the other projection issues to fix this.
