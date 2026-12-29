# LISS-0613: `phase` and `Evolve` results copy the coordinate

- Status: done. Completion approved by the Adjudicator on 2026-12-29. In [PR #647](https://github.com/nn0cl/staqex/pull/647), not yet merged.
- Phase: phase-3-refactor. Type: bug fix (Feature Path). Priority P1. Size M (initial M).
- Owner: Claude Code. Branch: `claude/liss-0613-phase-project-copies` (LISS-0612 plus a local merge of `codex/liss-0610-phase-design` at `8494615d`).
- Depends on: LISS-0610, LISS-0611, LISS-0612, all unmerged. The Adjudicator approved starting on the stacked branch on 2026-12-28.
- Related decisions: ADR 0168, ADR 0232.

## Problem

Python 3.12, on the stacked head. Both programs below should measure 1.

```staqex
State a = |+>
State b = phase(a, 3.141592653589793, 1)
State b = apply(H, b)
Measure b                      // 0 or 1
```

```staqex
State a = |+>
State b = Evolve a times 1 { apply(Z, a) }
State b = apply(H, b)
Measure b tracing_out a        // 0
```

Rebinding the same name gives 1 in both cases. `check` reports nothing for either program as written (statements shown without `main`).

## Cause

The result is written to a new coordinate and the source stays, as in LISS-0612.

- `phase` (physical since ADR 0232) goes through `phase_copy` with `dest != src`.
- `Evolve` initialises its working coordinates by copying the seeds (`runtime/evaluation/evolution_ops.py`).

## Findings for `project`

No wrong result was found, and no change is proposed.

- `project(a, k)` leaves every world at the same value, so the leftover copy is not correlated with anything.
- `project a onto P` needs a tuple-valued coordinate, which gates do not accept.
- `examples/basics/B19_constrained_selection` reads `psi_0` again after projecting it.

This covers what was probed, not a proof that no program can observe the copy.

## Proposed scope

1. `phase` takes the source wire (`take_wire`). `path_phase` keeps copying: it makes the second path for `interfer`.
2. `Evolve` seeds bound under another name take the seed wire.
3. `project` unchanged.

A trial of item 1 alone in a scratch copy: `pytest tests/` 3,187 passed, spec verification 161/161, the `run --seed 0` output of the five examples that call `phase` unchanged. Item 2 was not trialled.

`check` treats an `Evolve` seed as still live, so programs discharge it with `tracing_out` (a `trace_out(a)` statement did not discharge it). With item 2 that discharge has nothing left to trace and does nothing; reading the seed in any other way fails at runtime.

## Acceptance

- Given a State, when physical `phase` or `Evolve` is bound to a new name and followed by gates that interfere, then the result equals the same-name form.
- Given `path_phase`, then `interfer(x, y)` gives the same distribution as today.
- Given a renamed `phase` source is read, then execution fails saying it was moved.
- Given an `Evolve` seed renamed this way, then `tracing_out` of the seed succeeds and changes nothing.

## Plan

1. Red: tests for the clauses above; inventory programs that read an `Evolve` seed or a `phase` source.
2. Green: both renames; make tracing of a moved name an explicit no-op.
3. Verify: focused tests, `examples/` before and after, all blocking suites on the final commit.

## AI planning record PR-0613-1

Accepted: 2026-12-28 (plan). Agent: Claude Code (Claude Sonnet 5.6), reasoning setting N/A. Created 2026-12-28. Size M. Token estimate: N/A. Assumption: no program reads an `Evolve` seed after renaming it, other than to discharge it. Confidence: medium, lower for `Evolve`.

## Phase 1 record

Spec: `docs/specs/staqex-phase-evolve-result-takes-wire-acceptance.md`. Tests: `tests/test_liss_0613_phase_evolve_takes_wire_red.py`. Python 3.12, macOS: 4 failed, 2 passed (the `path_phase` guard, and the moved-read case for `Evolve`).

### LISS-0612 changed the `Evolve ... times n` form

The `times` block body names the seed. Its bare `apply(Z, a)` is bound to the result name, and since LISS-0612 that renames `a`. Results of `run --seed 0..5` for a new result name:

| Program | main and LISS-0611 | LISS-0612 |
| --- | --- | --- |
| `times 1` (want 1) | random | always 0 |
| `times 2` (want 0) | random | runtime error: `a` was moved |

Rebinding the same name is unchanged and correct. Both new-name results were already wrong on main, but LISS-0612 changed how they fail and its tests did not cover this. Scope item 2 must keep the seed name as the working coordinate during the iterations and rename it once at the end. LISS-0612 should not merge without this.

## Phase 2: the `Evolve` rule needs a narrower form (2026-12-28, awaiting decision)

`Evolve ... times n` has two kinds of body. An arithmetic body (`let` bindings or expressions) borrows its seeds, which stay readable: accepted tests (`tests/test_evolve_trace_out_gc_red.py`, LISS-0174, ADR 0142) and spec suite SV-13 depend on it. Moving every seed, as planned, failed 3 tests and 1 spec suite.

Implemented and awaiting approval: seeds move only when the body is a single gate call (`apply`, `hadamard`, `phase`, `cnot` and the other LISS-0612 operations) with no `let`. This matches the LISS-0612 rule that gates take a wire and arithmetic borrows. A body with a `let` followed by a gate still copies.

Trial result: `pytest tests/` 3,193 passed, spec verification 161/161. The only `examples/` difference from the stacked base is that A02 `inspect` no longer lists `route` after `phase` takes its wire.

## Result (2026-12-28)

The Adjudicator approved the narrower gate-body rule. Before closing, two more cases were found and fixed, each with a test written first:

- A `State`-returning `fn` call body failed at `times 2` with a moved-read error. LISS-0611 introduced this for a new result name (main was random there), so **LISS-0611 and LISS-0612 should merge together with this Issue**.
- The first gate-body implementation also moved seeds the gate never touched.

The final rule extends the approved one in two ways: `fn` calls count like gates, and a `let` before the call no longer disables it (with the `let` restriction, `times 2` failed with a moved-read error).

Known gaps:

- A gate or `fn` call bound by `let` inside the body (`let x = apply(Z, a)` then `x`) is not covered; under a new result name, `times 2` or more fails with a moved-read error where main was random.
- A body that applies a gate to a `State` that is not a seed (`Evolve a times 2 { apply(X, o) }`) fails with a moved-read error at the second step. It ran on main (with random results) and has failed since LISS-0612. Not fixed here: it needs a rule for what such a body means.
- `project` is unchanged.

## Completion

Approved by the Adjudicator on 2026-12-29, with the known gaps recorded in this Issue and LISS-0613.

## Process review (2026-12-29, LISS-0611 to 0613)

Two operating problems. Disposition agreed 2026-12-29: lesson only (`docs/collaboration/process-lessons-log.md`).

1. LISS-0612 changed how a gate treats its operand but did not inventory every place that lowers to a gate. `Evolve` bodies regressed while all blocking suites passed, and it was found only while writing LISS-0613 tests.
2. In LISS-0613 the `Evolve` rule was widened past the approved wording, with its tests, before asking again. It was disclosed at Phase 3 completion.

Path, phase approvals, push and PR approval, and traces followed the contract. Review isolation was `same_context`.
