# Staqex simulator stage observation

## Status

Accepted for LISS-0104 Slice C (first part) on 2026-12-27.

## Scope

`python3 -m compiler.staqex inspect <file> --steps [--seed N]` prints, after each top-level statement of `main` before the terminal `Measure`, the statement's source line and the marginal distribution of each live quantum coordinate.

Out of scope: stepping into functions, breakpoints or an interactive session, amplitudes and phase, mixed (`DensityState`) contents, QPU targets, result reports, and any new source syntax.

Amplitudes and phase are deferred because the simulator stores a phase per coordinate, so the displayed quantity needs its own definition.

## Acceptance scenarios

1. Given a program with several statements in `main`, when `inspect --steps` runs, then one block is printed per executed statement in source order, with the line number and the marginals of the live coordinates.
2. Given the same program, then the terminal measurement distribution under observation equals that of a normal run, and no value is sampled.
3. Given a coordinate removed by `tracing_out` or by liveness, then later blocks do not list it.
4. Given a `DensityState` binding, then its block says the contents are not shown.
5. Given a statement that fails at run time, then the blocks up to the previous statement are printed, followed by the diagnostic, without a traceback.
6. Given a QPU target, then the command rejects the request with a diagnostic and submits nothing.
7. Given no `--steps`, then `run` and `inspect` behave as before.
