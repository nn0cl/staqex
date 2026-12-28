# LISS-0614: a gate after discarding an entangled coordinate gives a wrong result

- Status: proposed (found 2026-12-28); not designed.
- Priority P0 (silent wrong result). Architecture Path.

## Observed

On main `791d652f`, Python 3.12.6, simulator, no hard diagnostic:

```
State a = |+>
State b = |0>
State (x, y) = cnot(a, b)
State g = trace_out(y)
State u = apply(H, x)
Measure u tracing_out g
```

Expected `{0: 0.5, 1: 0.5}`: `x` is half of an entangled pair. The simulator gives `{0: 1.0}`.

## Cause

`Joint.trace_out` keeps `sqrt(mass)` per remaining assignment and treats the result as a pure state. A mixed reduced state cannot be held that way. The language specification describes the `sqrt(p)` amplitudes, so the fix changes a documented behavior.

## Options

- A. Represent the reduced state faithfully (density matrix or kept environment).
- B. Reject gates and evolution on a state after an inexact discard.

Not decided. Related: LISS-0611 to LISS-0613 keep amplitudes exact only when the discarded coordinate is independent. Other sources of the same reduction (function-local cleanup, liveness) have not been checked for this.
