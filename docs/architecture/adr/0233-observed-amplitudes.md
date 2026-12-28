# ADR 0233: Observed amplitudes are shown only while the stored state is exact

## Status

Accepted by the Adjudicator on 2026-12-28 with the specification. Implementation is not approved yet.

## Context

ADR 0231 observes the state after each statement and left amplitudes out. The simulator stores one complex amplitude per assignment of the live coordinates. That is the state vector only while no information has been lost: `Joint.trace_out` of a coordinate entangled with the rest replaces the amplitudes with `sqrt(mass)` (language specification, `trace_out`), which is not the reduced state ([LISS-0614](../../issues/LISS-0614-discard-of-entangled-coordinate.md)).

## Decision

1. Amplitudes are shown as one table over all live coordinates, never per coordinate.
2. The kernel records that a reduction was not exact. From then on the run shows no amplitudes, and says why. Exactness is the factorization test introduced with LISS-0613.
3. The observation port carries amplitudes as values. Without the new option nothing changes.

## Alternatives

- Show the stored numbers always. It presents values that are not amplitudes of any state.
- Represent mixed states as density matrices. That is a change to the simulator, decided under LISS-0614, not by a display.
- Show amplitudes per coordinate. An entangled coordinate has none.

## Consequences

The display depends on LISS-0611 to LISS-0613 reaching `main`: before them, some statements copy a coordinate instead of taking it over, and an independent discard loses phases.
