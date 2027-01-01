# Staqex simulator amplitude observation

## Status

Implemented 2027-01-01; approved 2026-12-28 for LISS-0104 Slice C, under [ADR 0233](../architecture/adr/0233-observed-amplitudes.md). It extends [stage observation](staqex-simulator-stage-observation.md).

## Scope

`inspect <file> --steps --amplitudes` adds, after the marginals of each block, one row per assignment of the live coordinates: the values, the complex amplitude and the probability. Amplitudes are printed as stored; the overall phase of the table has no physical meaning. A `path_phase` factor, where present, is printed in its own column and not multiplied in.

Out of scope: per-coordinate amplitudes, mixed (`DensityState`) contents, QPU targets, filtering or truncating large tables, and changes to what the simulator computes.

## Acceptance scenarios

1. Given `State a = |->`, then its block shows two rows with amplitudes of opposite sign.
2. Given an entangled pair, then one table lists both coordinates and only the assignments that occur.
3. Given a `path_phase` result, then the factor appears in a separate column and the amplitude is unchanged.
4. Given the discard of a coordinate independent of the rest, then the later table keeps the relative phases.
5. Given the discard of a coordinate entangled with the rest, then that block and all later ones say amplitudes are not shown and give the reason, and the marginals are printed as before.
6. Given a `DensityState` binding, then its contents are not shown.
7. Given `--amplitudes` without `--steps`, then the command is rejected with a diagnostic.
8. Given no `--amplitudes`, then output is unchanged.
9. Given `--amplitudes`, then the terminal distribution equals that of a normal run and no value is sampled.
