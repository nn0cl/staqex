# ADR 0234: A discard that is not a product keeps the coordinate as environment

## Status

Accepted by the Adjudicator on 2026-12-29 with the specification (LISS-0614). Implementation is not approved yet.

## Context

The simulator holds one amplitude per assignment of the live coordinates.
`Joint.trace_out` of a coordinate that is not a product factor of the rest
replaces the amplitudes with `sqrt(mass)`. That treats a mixed state as a pure
one, and later operations give wrong distributions with no diagnostic.

Reproduced on main `791d652f` and on the LISS-0613 branch `26ccb8cd` (which
adds the product test but keeps the `sqrt(mass)` fallback). With a Bell pair
`(x, y)`, discarding `y` and applying `H` to `x` must give `{0: 0.5, 1: 0.5}`:

| Route that discards `y` | Result |
|---|---|
| explicit `trace_out(y)` | always 0 |
| function-local cleanup (`return x`) | always 0 |
| liveness cleanup after a user function call | always 0 |
| dynamic lane `reset y` | `x` is left as a pure `\|+>` (observed in the joint) |
| rebinding the name (`State y = \|0>`) | always 0; `trace_out` is not called |

`Measure ... tracing_out` samples immediately after the discard, so its
distribution is unaffected.

A related defect exists without any discard: operations that treat their
operand as if it were alone add amplitudes that belong to different values of
the other live coordinates. `expect(X, x)` on half of a live Bell pair returns
1 instead of 0 (`Joint.amplitude_marginal`; also `occupation`, `inner`,
`outer`, `interfer`, `grover_diffuse`, Fock and grid evolution).

The official city-route example (A04) depends on it. Its `amplified` wire is
derived by arithmetic from `b0` and `b1`, which stay live and record its value.
On `791d652f` A04 measures 1 with probability 1
(`test_city_route_example_linked` accepts 1 or 2). A scratch copy with the
per-value diffusion gave all four values about equally.

## Options

**A1. Density matrix for the whole joint.** Exact. Memory grows with the square
of the support, every joint operation needs a second implementation, and it
selects a general Hilbert-space storage strategy, which
`project-conventions.md` lists as a current non-decision.

**A2. Keep the discarded coordinate as hidden environment (purification).**
Exact. The joint stays a single amplitude table. A discard renames the
coordinate to a name that source cannot spell; equal assignments of the
remaining coordinates then stay separate when the environment differs. The
number of rows does not change at the discard. Later operations cost the same
as if the coordinate had not been discarded, which can be much more than
today's cost, because today the rows are merged.

**B. Reject later operations after an inexact discard.** No wrong numbers, but
cleanup is automatic, so programs that never write `trace_out` would fail. It
rejects textbook programs, such as operating on one half of a Bell pair. It
needs the simulator to track which coordinates became mixed, which is new
machinery that A2 does not need. It does not fix the `expect` case above.

## Prototype evidence

Scratch copies of `26ccb8cd`, not part of the repository. A2 here means only
the rename in `Joint.trace_out` and hiding the names in `variables()` and
`joint_coord_names`.

- The explicit, function-return, liveness and reset routes became correct.
  Rebinding stayed wrong.
- The official example B19 changed. `project psi_0 onto P_F` filters `psi_0`
  in place and writes the normalized result as a copy, then the program calls
  `trace_out(psi_0)`. Faithfully, that leaves a mixture of the 25 feasible
  patterns, not their superposition. The seed-0 selection changed, the run
  took 45.7 s instead of 5.4 s, and the four-test S02 benchmark file did not
  finish when the full suite was run (172 s before).
- Today B19 gives the intended superposition because `sqrt(mass)` happens to
  restore it: the copy and the wrong reduction cancel.
- With `project` also taking over its source, B19 gave the same selection,
  leading probabilities and run time as before. The full `pytest tests/` run
  then had 3,193 passed and 4 failed: three tests that also fail on the
  unchanged snapshot, and the LISS-0611 assertion of the `sqrt(mass)` values.
- Not prototyped: rebinding (item 1) and the operations of item 3. Their
  effect on existing tests is unmeasured.

The LISS-0613 note that the leftover copy of `project` is harmless does not
hold once a discard is faithful.

## Decision: A2

1. A coordinate leaves the joint only when the state is a product of that
   coordinate and everything else (the LISS-0613 test). Otherwise it is kept
   as environment. The `sqrt(mass)` reduction is removed. This applies to
   `trace_out` and all its callers, and to rebinding a live name.
2. Environment coordinates are never visible: not readable, not listed, not
   observed, not traced again.
3. No operation adds amplitudes from different environment rows, and none
   drops the environment.
   - `grover_diffuse`, Fock and grid evolution act separately per environment
     row.
   - `expect` and `occupation` sum the values computed per row.
   - `interfer`, `inner` and `outer` fail with a diagnostic when their
     operands are not a product factor with respect to the environment.
4. `project` takes over its source wire, as other operations do (ADR 0168).
   The source can no longer be read, and `trace_out` of it does nothing. It
   must land no later than item 1. This reverses the exclusion of `project`
   approved for LISS-0612 and LISS-0613.
5. Under ADR 0233, "a reduction was not exact" means the joint holds an
   environment coordinate. No separate flag is kept.
6. The `trace_out` row of the language specification changes from
   "`sqrt(p)` amps on remainder" to the rule in item 1.

## Not decided here

Applying item 3 to live coordinates as well. It is the same principle, but it
changes results of programs that never discard anything, including the
official city-route example, and needs a decision on what an
arithmetic-derived coordinate means (ADR 0142: arithmetic borrows its seeds).
It is proposed as a separate Issue at the same priority. Until then
`expect(X, x)` gives a wrong value while the partner is live and the right
value once it is discarded.

## Consequences

- A program that reads a State again after projecting it stops with an error.
  Without item 4, B19 would report a different result.
- Other copies remain real correlations: after `y = f(x)`, discarding `x`
  decoheres `y` when `f` distinguishes the values of `x`.
- Fixing `trace_out` covers its callers. Rebinding and the operations in
  item 3 bypass it and need their own change.
- A program that discards entangled coordinates keeps their rows, so later
  splits multiply them, as if they were still live. No size limit is added.
- Results change for programs that relied on the wrong values.
- Stored amplitudes of a mixed state are no longer real square roots of
  probabilities. Code that reads `Joint.worlds` must not merge rows that
  differ in the environment.
- `evolve ... until converged(...)` compares joint amplitude tables. A body
  that creates a new environment coordinate on every step would not compare
  equal. Phase 1 must include this case.
- Compressing the environment (for example by Schmidt decomposition) is not
  part of this decision.
