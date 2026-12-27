# ADR 0231: Stage-by-stage observation runs the statement loop behind an observer port

## Status

Accepted by the Adjudicator on 2026-12-27 with the specification and the Issue plan.

## Context

A user who wants to see the state between two statements must edit the source and add `Snapshot`. `inspect` shows only the state after the last statement. The Host observation model of LISS-0044 has no evaluator connection; its local adapter returns fake values.

The evaluator may run `main` by deferred or plan-specific paths that skip or reorder statements, so those paths have no "state after statement N". On 2026-12-27 the existing statement loop was compared with normal execution on the 43 runnable `.sqx` files under `examples/`: 38 gave the same output, 2 differed only in printed `Inspect` tables that normal execution omitted, and 3 failed the same way in both.

## Decision

1. The evaluator takes an optional observer port. It is called after each top-level statement of `main` with the statement location and a read-only view of the live coordinates. Without an observer, behavior is unchanged.
2. With an observer, execution uses the statement loop. Canonical authority validation (ADR 0225) still applies.
3. Observation is simulator-only, does not sample, does not change the state, and never adds a measurement or a job.
4. The view is a value object. `Joint`, AST nodes and buffers do not cross into Host results or presentation.
5. No source syntax is added.

## Alternatives

- Insert `Snapshot` statements into the parsed unit before execution. No new port, but it mutates the artifact under inspection and changes which execution path runs.
- Re-run the program truncated after each statement. No evaluator change, but cost grows with the square of the length and truncated programs do not compile to the same meaning.
- Connect the LISS-0044 `ObservationPlan` first. It needs a way to name checkpoints, which the source does not have; it can consume the same port later.

## Consequences

The observed path can differ from the normal path. Acceptance therefore requires the terminal measurement distribution of both to match. Statements that normal execution skips are executed under observation, so they can raise errors that a normal run does not show.
