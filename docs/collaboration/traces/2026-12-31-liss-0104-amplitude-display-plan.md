# AI Work Trace: implementation plan for the amplitude display (LISS-0104)

## Request

- Date: 2026-12-31
- Request: proceed to the amplitude display (ADR 0233) after LISS-0614.
- Phase: planning. No test or production code is written; Red is not approved.
- Canonical issue: [LISS-0104](../../issues/LISS-0104-compiler-simulator-hardware-debugging.md)
- Design: [ADR 0233](../../architecture/adr/0233-observed-amplitudes.md),
  [specification](../../specs/staqex-simulator-amplitude-observation.md)
- Branch: `codex/liss-0104-amplitude-display` from `548bd5b6`.

## Observed at 548bd5b6 (Python 3.12.6)

Stored rows seen by wrapping the statement observer:

- Bell pair, one half discarded: the rows keep the discarded coordinate as
  `%env:0`; its amplitudes are exact. No `sqrt(mass)` reduction happens.
- `path_phase(x, 1.0)`: the factor is in `coord_phase["y"]` and the amplitude
  is unchanged.

## Proposed decisions (need the Adjudicator's approval)

1. **When amplitudes are withheld.** ADR 0233 decision 2 has the kernel record
   an inexact reduction. LISS-0614 removed that reduction, so the rule becomes:
   withhold when a row carries a hidden environment coordinate. The state is
   then mixed for the visible coordinates. No kernel flag is added, and
   scenario 5 is unchanged. An environment coordinate is not removed by
   `trace_out`, so later blocks stay withheld, also when a newly bound State is
   pure by itself. Showing that case would need factoring the environment out;
   it is not proposed. ADR 0233 gets an amendment note saying this.
2. **Internal `__` coordinates** are not columns. If dropping them would leave
   two rows with the same values, amplitudes are withheld.
3. **Table.** One table per block: the live coordinates by name, `amplitude`,
   `mass` (|c|², as in the marginal tables), and one `path_phase(name)` column
   where such a factor exists. Rows with equal values and factors are added
   first (`Joint.merge_support`). Rows are sorted by value. A state that is not
   normalized (`project`, `Sigma`) is printed as stored.
4. **Option without `--steps`** is rejected on standard error with
   `E_AMPLITUDES_REQUIRES_STEPS`.

## Changes

| File | Change |
|---|---|
| `stage_observation_port.py` | amplitude rows and the withheld reason, as values |
| `runtime/evaluation/stage_observation.py` | build them from the joint |
| `cli_steps.py` | print them when asked |
| `cli.py`, `cli_local.py` | `--amplitudes`, the diagnostic |

`joint.py` is not changed. Observation stays on the statement loop, so what the
simulator computes does not change.

## Phases

1. Red: `tests/test_liss_0104_amplitude_observation_red.py`, the nine scenarios,
   the case where a new State is bound after an entangled discard, and that no
   `%env:` name is printed. Each test is run, and why it fails or passes is
   recorded, before approval of Green is asked.
2. Green.
3. Refactor and same-context review.

## Process lessons applied

- `approval-and-record-before-observation`: the statement under Red above.
- `changing-an-operation-needs-every-lowering-path`: no operation changes; the
  step output is checked on block, function and `foreach` forms.

## Limits

The table shows what the simulator stores. Where a recorded defect makes that
state wrong (LISS-0615, LISS-0617 to LISS-0625), the table shows the wrong
state. LISS-0615's Fock and grid evolution may also drop the environment rows,
after which amplitudes would be shown again.

## Context

Read: ADR 0233, the specification, LISS-0104, `environment.py`,
`stage_observation.py`, its port, `cli_steps.py`, parts of `joint.py` and
`trace_reduction.py`. Omitted: provider adapters and QASM.

## Phase 1 Red

2026-12-31: the Adjudicator approved the four decisions and Red. Tests only, in
`tests/test_liss_0104_amplitude_observation_red.py`; Python 3.12.6: 11 failed,
2 passed.

- The 11 fail for one reason: `--amplitudes` is unknown, so the argument parser
  exits with 2. Their assertions have therefore not run yet.
- Pass, guards: `--steps` without the option prints nothing about amplitudes;
  an observer does not change the terminal distribution.
- Preconditions run under `--steps` today: every program is accepted and shows
  the line numbers the tests use. Stored rows were read for the discard cases
  (independent: no environment; entangled and the later State: environment) and
  for the unlisted value (rows differ only in `__expr_stmt`).
- The test for hidden names holds without much force: its program withholds the
  table, so it guards the marginals and the reason text only.

The tests fix what the plan did not: the two reason texts, the `# amplitudes`
heading, and six decimals as `+0.707107+0.000000i`.

## Phase 2 Green

2026-12-31: approved by the Adjudicator. Tests unchanged since Phase 1.

- Changed: the observation port, `stage_observation.py`, `cli_steps.py`,
  `cli.py`, `cli_local.py`. `joint.py` is unchanged.
- Corrected while checking: `phase` leaves a stored factor of 1, which printed
  an empty-looking `path_phase` column. Only a factor other than 1 gets a
  column. No test covers this.
- Forms checked (process lesson): a function call, and `foreach` through the
  examples.
- Over the 100 `examples/**/*.sqx` with `inspect --steps` at seed 0, adding
  `--amplitudes` changes no exit code, only inserts lines, and raises no
  traceback: 95 run, 35 print a table, 1 withholds for a discarded entangled
  coordinate, 5 for an unlisted value.
- The 5 are `foreach` register elements:
  [LISS-0626](../../issues/LISS-0626-steps-omit-foreach-register-elements.md).

## Next Safe Action

- Phase 3 when the Adjudicator approves; decide LISS-0626.

## Phase 3 Refactor

2027-01-01: the Adjudicator asked to return to the amplitude display. `main`
(`1c70f102`) was merged in; the two conflicting issue files (LISS-0627,
LISS-0628) take `main`'s newer text.

- Refactor: the `AmplitudesWithheld` enum and `_listed_names`. Tests unchanged.
- Over the 100 examples, exit code, standard output and standard error of
  `inspect --steps --amplitudes` are equal before and after: 95 run, 35 print a
  table, 1 withholds for the environment, 5 for an unlisted value. The counts
  equal those of Phase 2.
- Records synchronized: specification status, ADR 0233 amendment, decision
  register, LISS-0104.

Verification of `b431db41` (2027-01-01, Python 3.12.6, macOS): `pytest tests/`
3336 passed, spec 161/161, the repository sanity steps and the PR-only check
passed. This record is a later, documentation-only commit.
