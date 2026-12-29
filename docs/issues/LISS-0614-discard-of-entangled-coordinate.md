# LISS-0614: a gate after discarding an entangled coordinate gives a wrong result

- Status: design approved 2026-12-29, not implemented
  ([ADR 0234](../architecture/adr/0234-discard-keeps-environment.md),
  [specification](../specs/staqex-discard-keeps-environment-acceptance.md)).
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

ADR 0234 recommends keeping the environment (A). It also records the routes
affected, including rebinding a name, requires `project` to take over its
source first, and records a related defect on live entangled
coordinates that is proposed as a separate Issue.

Related: LISS-0611 to LISS-0613 keep amplitudes exact only when the discarded
coordinate is independent.

## Implementation plan

Approved 2026-12-29 up to Phase 1 Red of step 1:
[plan](../collaboration/traces/2026-12-29-liss-0614-implementation-plan.md).
This Issue covers the prerequisite and Slice A; Slice B is implemented with
LISS-0615.

## Newly found problems (fact check pending)

Observed 2026-12-30 on 16e92aea. No fix approved.

1. `Joint.support_rows()` returns the hidden `%env:` names. ADR 0234 says
   environment coordinates are never listed.
2. After `project psi`, reading `psi` says it was "moved into a function call".
   Caused by this Issue's step 1; on `origin/main` the read succeeds.
3. With a second live State, `grover_diffuse` loses half the probability and
   `inner` of two `|+>` States gives 2.0, on `origin/main` as well. Whether
   LISS-0615 covers both is to be checked.
