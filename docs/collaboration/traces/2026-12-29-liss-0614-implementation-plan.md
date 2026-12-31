# AI Work Trace: implementation plan for discarding an entangled coordinate (LISS-0614)

## Request

- Date: 2026-12-29
- Request: plan the implementation of LISS-0614 before the amplitude display.
- Current phase: Phase 2 Green of step 2.
- Canonical issue: [LISS-0614](../../issues/LISS-0614-discard-of-entangled-coordinate.md)
- Design: [ADR 0234](../../architecture/adr/0234-discard-keeps-environment.md),
  [specification](../../specs/staqex-discard-keeps-environment-acceptance.md)

## Context Ledger

- Included: ADR 0234, its specification and trace; on `main` `463a38fe`:
  `joint.py`, `trace_reduction.py`, `calls.py`, `binding.py`, `liveness.py`,
  `frame_moves.py`, `wire_moves.py`, `state_ops.py`, `dynamic_lane.py`,
  `hamiltonian_evolution.py`, `unitaries.py`, `stage_observation.py`.
- Also read, not on `main`: the uncommitted LISS-0615 issue, specification and
  ADR 0235 of another session.
- Omitted: provider adapters, QASM backend, `DensityState` internals.

## Probes on `main` `463a38fe` (Python 3.12.6, `inspect`)

- Bell pair `(x, y)`, then `State y = |0>`, `apply(H, x)`,
  `Measure u tracing_out y`: `u` is always 0. The rebinding defect reproduces.
- `State x = |+>`, `State k = cis(0.5)`, `Measure x tracing_out k`: no
  diagnostic, and `x` is missing from the joint. LISS-0615 covers this.
- `State x = |+>`, `State x = x + 1`: values 1 and 2 with 0.5 each. An
  in-place reversible update must stay as it is.

## Scope proposed for this Issue

The prerequisite and Slice A of the specification.

Slice B (ADR 0234 item 3: operations do not add across the environment) is
proposed to be implemented once, in LISS-0615. ADR 0235 states the same rule
for every coordinate, environment included, and amends the `interfer` clause.
Implementing item 3 here would change the same functions twice, and the
`interfer` behavior would be replaced.

Until LISS-0615 lands, `expect`, `occupation`, `inner`, `outer`, `interfer`,
`grover_diffuse`, Fock and grid evolution stay wrong after a discard, as today.
Phase 1 must record what each of them does on an entangled discard, so a change
from a wrong value to an empty state or an error is seen.

The Adjudicator approved this boundary change on 2026-12-29.

## Steps

Each step is its own Red, Green and Refactor. Order matters: step 1 first,
because a faithful discard changes B19 while `project` leaves a copy.

1. **`project` takes over its source** (`calls.py`, `wire_moves.py`).
   Tests: projected State stays pure; reading the source fails as moved;
   B19 at seed 0 keeps its selection.
2. **A discard that is not a product keeps the coordinate.**
   - New module `runtime/environment.py`: reserved name (`%env:` prefix, as
     `%caller:` in `frame_moves.py`) and visibility test.
   - `Joint.trace_out`: remove on a product, otherwise rename. The `sqrt(mass)`
     branch goes.
   - `Joint.variables` and `joint_coord_names` hide environment names. Check
     every other reader of `World.assign`.
   - `evolve ... until converged(...)` (`evolution_ops.py`), see open point 1.
   - Tests: the routes explicit, function return, liveness, reset,
     `tracing_out`; GHZ; twice; independent coordinate; not observable;
     convergence. Replace
     `test_trace_out_of_entangled_coordinate_is_unchanged` (already approved).
3. **Rebinding a live name** (`binding.py`), see open point 2.
4. **Documentation**: the `trace_out` row of the language specification, the
   Issue, and `evaluator-coordinate-liveness.md` if it describes the removed
   behavior.

`joint.py` (467 lines) is over the structure budget, so new logic goes into the
new module.

## Decided points

1. **Convergence.** A body that discards on every step adds a new environment
   coordinate each time, so comparing amplitude tables never converges.
   When either side has an environment, compare the reduced state of
   the visible coordinates; otherwise keep the current comparison.
2. **Self-referential rebinding.** If the new expression reads the
   old value and the update is reversible on the current support (`x = x + 1`),
   replace in place. Otherwise (`y = |0>`, `x = x * 0`) discard the old value
   first, by the rule of step 2.

## Coordination

LISS-0615 is designed and approved in another session, its files are
uncommitted in the shared checkout, and it changes `joint.py` and `calls.py`
too. Its implementation should start after this one reaches `main`.

## Verification

Per phase: focused tests, then all blocking suites after the final commit
(`pytest tests/`, spec verification, repository sanity, PR checks), with tested
SHA and environment. Official examples run at seed 0 before and after.

## Approval

2026-12-29: the Adjudicator approved the scope (Slice B moves to LISS-0615),
both decided points and Phase 1 Red of step 1. Phase 2 is not approved.

## Phase 1 Red, step 1

`tests/test_liss_0614_project_takes_source_red.py` on `main` `463a38fe` plus
these documents, Python 3.12.6: 4 failed, 2 passed.

- Fail as intended: relative phases are lost after the source is discarded;
  the source can still be read (Operator and label forms); the source stays in
  the joint.
- Pass, guards: projecting onto the same name; B19 at seed 0.
- Revised at the Adjudicator's request: every program the tests expect to run
  has no hard diagnostic. The phase test applies `apply(I, rot)` first, because
  the static checker reports `PREDICATE_PROJECTOR_ERROR` for `project` on an
  `Evolve` result. That checker limitation is not part of this Issue.
- The static checker already rejects reading a projected source
  (`LINEAR_DUPLICATE_USE`); only the evaluator allows it. The read tests now
  assert both.

## Phase 2 Green, step 1

2026-12-29: approved by the Adjudicator. Tests unchanged since Phase 1.

- `wire_moves.py`: `drop_projected_source`, used by `project` in `calls.py` and
  by the norm-divided form in `state_ops.py`.
- `observation_eligibility.py`: a binding that projects is no longer skipped on
  the terminal-`Measure` path; skipping it left the source readable.
- Found, not changed: that path still skips unused `apply` and `phase`
  bindings, so the evaluator alone allows a read the static checker rejects.
- Structure budget: `calls.py` (already over 300 lines) grows by a few lines;
  the logic is in `wire_moves.py`. Splitting it is left to a refactor Issue.

## Phase 3 Refactor and review, step 1

2026-12-29: approved by the Adjudicator. Behavior and tests unchanged.

- Removed the call added to the scaled form in `state_ops.py`. That path only
  receives ket literals, so the call never did anything. A scaled projection
  (`2.0 * (project psi onto k)`) fails in the evaluator, before and after.
- `wire_moves.py`: one helper records a moved name for all three moves.

Review isolation: `same_context` (weaker than `separate_context`). Re-read: the
diff 761232e6..8296f0ac, the step 1 tests, `calls.py`, `state_ops.py`,
`wire_moves.py`, `observation_eligibility.py`, `frame_moves.py`. Projection forms
beyond the tests were run before and after.

| Finding | Disposition |
|---|---|
| The scaled-form call was unreachable | Applied: removed. |
| `State u = psi` after `project psi` raises a raw `KeyError`, not the "was moved" error. Reading a wire moved into a call already does this on `origin/main`; only `Measure` checks moved names. The static checker rejects such programs. | Open: changes the error, so it needs a Red test and approval. |
| The "was moved" message says "into a function call" also after `project` | Open: diagnostic wording, same approval. |
| With only the source measured, a function that projects its argument is still skipped, and the evaluator reads the source | Out of scope: the known skip of unused bindings; the static checker rejects it. |

`scripts/review-change.py` (base 463a38fe): module ownership is not configured,
so its module assessment is unknown; `calls.py` is 561 lines (560 before).

## Phase 1 Red, binding read of a moved name

2026-12-29: the Adjudicator asked to fix it. A binding that copies or does
arithmetic on a moved name must say the name was moved, after `project` and
after a function call (the latter also fails on `origin/main`). Four cases
fail; one guard passes. The wording "into a function call" is not asserted.

## Phase 2 Green, binding read of a moved name

2026-12-30: approved by the Adjudicator. Tests unchanged since Phase 1.

`binding.py` runs the existing `reject_moved_reads` before a binding that reads
rows directly (name, arithmetic, attribute, unit conversion). The message still
says "into a function call" after `project`.

Full run at e40d97c7: 3206 passed, 2 failed (spec 161/161, document checks
pass). `test_c06_actual_dirac_constant_and_pushforward_paths` (both cases) in
`tests/test_liss_0588_closed_consumers_red.py` requires a call at
`binding.py` line 168. The added import moved that unchanged line to 169.

## Phase 1 Red, step 2

2026-12-30: approved by the Adjudicator. Tests only, plus the approved
replacement of the `sqrt(mass)` test in `test_liss_0611_call_move_keeps_phase_red.py`.
On this commit: 10 fail (9 new, 1 replaced), 4 new guards pass.

The static checker rejects (`LINEAR_IMPLICIT_DISCARD`) an entangled discard by
`trace_out`, liveness cleanup and reset, so those tests use the evaluator.
Return from a function and `measure tracing_out` are accepted programs.

No source form discards inside an `evolve ... until` body (the explicit form
takes only `propagator * state`), so convergence is tested at the predicate.

`measure tracing_out` cannot show the defect: nothing runs after it. Its test
is a guard.

### Operations after an entangled discard, before the change

Bell pair, one half discarded by `trace_out`. They stay LISS-0615 work.

| Operation | Now (`sqrt(mass)`, same as a pure `\|+>`) |
|---|---|
| `expect(Z, c)` | 0.0 (also 0.0 for `\|+>`) |
| `occupation(c, 0)` | 1.0, rows summed across a second State |
| `inner(c, d)` with `d = \|+>` | 2.0, also 2.0 for two pure States |
| `outer(c, d)` | runs, same as pure |
| `interfer(c, d)` | rejected statically; the evaluator runs it, same as pure |
| `grover_diffuse(c)` | runs, same as pure |
| Fock and grid evolution | not run; the code reads one coordinate's `amplitude_marginal`, which adds across other coordinates |

## Phase 2 Green, step 2

2026-12-30: approved by the Adjudicator. Tests unchanged since Phase 1.

- New `runtime/environment.py`: reserved `%env:` names and the comparison of
  visible states. `joint.py`: `trace_out` renames instead of `sqrt(mass)`, and
  `variables` hides the names. `liveness.py` hides them too.
  `evolution_ops.py` compares visible states when an environment exists.
- `Joint.support_rows` still returns the hidden names. Only spec verification
  suites read it; none of them filters by name.

One new test still fails: `test_cleanup_after_a_call_leaves_a_mixed_half`. The
test is wrong. A program with functions runs on the terminal-`Measure` path,
which skips the unused `cnot`, so the cleanup never runs, and the assertion
that `b` is gone holds vacuously. On the statement-by-statement path
(`_run_legacy_ast_body`, with one `trace_out` statement in `main`) the cleanup
traces `b` and `H c` measures 0 and 1 with 0.5 each; before the change, always 0.

Found, not changed:
- That path skips an unused entangling `cnot`, so the evaluator alone gives a
  wrong result for a program the static checker rejects.
- `grover_diffuse` adds amplitudes across environment values. (Corrected
  2026-12-30: the loss of half the probability first recorded here came from a
  second live State, happens on `origin/main` too, and is LISS-0615 work.)
- `expect`, `occupation`, `inner`, `outer`, `interfer` give the same values as
  in the Phase 1 table on the Bell case. With phases across environment values,
  operations that add across rows can now differ.

## Step 2 test correction and verification

- 2026-12-30: the Adjudicator approved correcting the cleanup test. It now runs
  statement by statement and requires a discarded `b`; without the step 2
  implementation it fails.

At 88533c7a, Python 3.12.6, macOS: 3221 tests passed, spec verification 161/161,
document checks pass. All 100 `examples/**/*.sqx` with `run` and `inspect` at
seed 0 give the same exit code and output as `origin/main`, apart from the
checkout path inside tracebacks. Examples that fail, fail on both.

## Phase 1 Red, diffusion with a discarded partner

2026-12-30: the Adjudicator moved the `grover_diffuse` part of ADR 0234 item 3
back into this Issue. Fock and grid evolution, `expect`, `occupation`, `inner`,
`outer` and `interfer` stay in LISS-0615, as does diffusion beside another live
State.

When the two environment values hold `|+>` and `|->`, diffusion now keeps only
the outcome 0 with probability 0.5. Before step 2 the `sqrt(mass)` state gave
0.5 and 0.5, which is correct here, so this is a regression of step 2. Two
tests fail, two guards pass.

## Phase 2 Green, diffusion with a discarded partner

2026-12-30: approved by the Adjudicator. Tests unchanged since Phase 1.

`environment.py` has the per-branch diffusion and `joint.py` uses it when an
environment exists; without one, nothing changes. A branch is one assignment of
all other coordinates, hidden and visible: the environment alone is not enough
to build the rows for a value that a branch lacks. 200 random three-coordinate
states match the exact reduced state. `joint.py` is 483 lines (467 before this
Issue), over budget; splitting it is left to a refactor Issue.

## Phase 1 Red, step 3

2026-12-30: approved by the Adjudicator. Tests only, in
`tests/test_liss_0614_rebinding_red.py`: 12 fail, 5 guards pass.

Accepted programs give wrong results today, beyond the Bell case in the plan:
rebinding a lone `|+>` (`x = x * 0`, `|0>`, `Dirac(0)`) and then applying H
gives total probability 2.

Probes with the rebound name unused showed correct-looking results because the
binding is skipped, so every test reads or traces out the rebound name.

Not covered: rebinding to `vacuum` (retired spelling, raises `KeyError`),
classical `Float` or `Int` binds over a State name, and block or `when`
expressions (the probe spellings did not parse).

## Phase 2 Green, step 3

2026-12-30: approved by the Adjudicator. Tests unchanged since Phase 1.

`evaluation/rebinding.py`, called from `binding.py`: a value that does not read
the name discards the old one first; a computed value that reads it replaces it
in place only if, with the other coordinates fixed, old values stay distinct,
and otherwise keeps the old value as environment. "Reversible on the current
support" is read this way: judged on the rows alone, `b * 0` on a Bell pair
would count as reversible. The check tries every value against every assignment
of the other coordinates, which grows with their product.

Checks on 517ca75f (Python 3.12.6, macOS): sanity and PR checks pass, spec
161/161, `pytest tests/` 3236 passed and 6 failed. Official examples (`run` and
`inspect`, seed 0): only traceback paths differ from `origin/main`.

The six failures:
- `test_liss_0614_rebinding_red.py`, `...leaves_its_partner_mixed[ket-sum]`:
  the test is wrong. A `Sigma` ket-sum is unnormalized by design (LISS-0422),
  so each value has mass 1.0, not 0.5.
- both cases of `test_c06_actual_dirac_constant_and_pushforward_paths`: the
  pinned `binding.py` line moved again.
- `test_liss_0610_physical_phase_red.py`, `...still_amplifies_a_marked_value`,
  and two tests in `test_prelude_pi.py`: each computes `idx` from `b0`, `b1`
  and then writes `|0>` over them. By ADR 0234 item 1 that discards `b0`, `b1`
  and leaves `idx` mixed, so `grover_diffuse` gives four equal outcomes. The
  expected single outcome came from the overwrite dropping the correlation.
  Without the two overwriting lines the checker rejects `b0`, `b1` as
  implicitly discarded. Without them and with
  `Measure amplified tracing_out b0, b1`, it is accepted and gives `{2: 1.0}`.
  That result still relies on `grover_diffuse` adding across the live `b0`,
  `b1`, which LISS-0615 proposes to change.

## Test corrections, step 3

2026-12-30: the Adjudicator approved changing the six failing tests ("テストを直す").

- `ket-sum` case: expects each value at mass 1.0 (the sum is unnormalized).
- 0588 audit: pinned `binding.py` line 169 to 171.
- three `grover_diffuse` tests: the two overwriting lines are removed and the
  program ends with `Measure amplified tracing_out b0, b1`; `_distribution` in
  the 0610 file takes an optional `tracing_out`.

## Main merge

2026-12-30: main 1230a557 (PR #650, #651) merged as d6580e81, on the
Adjudicator's request relayed by another session. One conflict, the imports in
`joint.py`; both kept. The merged docstrings of `trace_out` and `diffuse_copy`
match the behavior. LISS-0617 to LISS-0625 do not duplicate LISS-0616.

## Phase 3, step 3

2026-12-30: approved by the Adjudicator. Behavior and tests unchanged: in
`rebinding.py` the construction of the probe joint moved to `_probe_joint`.
Same-context review.

Found in this review, not fixed (it needs a new test):
- `State b = abs(b)`, a math function called by its bare name, is not treated
  as a computed value (`_computes_a_value`), so the old value is not kept. With
  `b` first set to `b * 2 - 1` on a Bell pair, `H` on the partner then measures
  0 with probability 1; `Math.abs(b)`, `b.abs()`, `b.map(...)` and `b * b`
  give equal halves. The checker accepts the program. It is inside this step's
  rule, so it blocks the PR.

Residual risks:
- The probe grows with (values of the name) x (assignments of the others).
- An exception while probing counts as irreversible, which keeps the old value.
- `_keep_old_value` keeps a path phase recorded under the name, unlike
  `trace_out`; no program was found where this shows.
- `joint.py` is 669 lines, over the budget, mostly contracts; splitting it is
  not part of this Issue.

## Phase 1 Red, bare math function

2026-12-30: approved by the Adjudicator ("Red から直す"). Two tests added to
`test_liss_0614_rebinding_red.py`: `abs(b)` on a partner holding -1 and 1 fails
(H on the other half measures only 0); a reversible `abs(x)` on a lone name is
a guard and passes. 1 failed, 18 passed. No production code changed.

## Phase 2 Green, bare math function

2026-12-30: approved by the Adjudicator. `_computes_a_value` also counts a math
function called by its bare name, unless a user function has that name. Tests
unchanged since the Red.

## Step 4, documentation

2026-12-30: approved by the Adjudicator. Updated the `trace_out` row of the
language specification, the status of the specification and the Issue, the
decision register, and the trace-out section of the compiler optimizations.
Not covered by this Issue: Slice B (LISS-0615).

## Phase 1 Red, newly found items 1 and 2

2026-12-30: the Adjudicator asked to fix both in this Issue, starting from Red
("2件を Red から直す"). Added:
- `support_rows` lists no environment name; rows stay one per stored row.
- the moved-read error is "`name` was moved and cannot be read again", for
  `project` and for a function call.
3 failed (as expected), 24 passed. No production code changed.

## Phase 2 Green, newly found items 1 and 2

2026-12-30: approved by the Adjudicator. `support_rows` filters environment
names; the moved-read error names no cause. Tests unchanged since the Red.

## Next Safe Action

- Done: PR #652 merged as 93686ad6 on the Adjudicator's instruction, after its
  three CI checks passed; its tree equals the verified head e8362daf.
- Process review: see the Issue; recorded as a lesson (Adjudicator, 2026-12-30).
