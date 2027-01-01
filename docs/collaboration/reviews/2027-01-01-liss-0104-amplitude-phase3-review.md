# Review Summary: LISS-0104 amplitude display, Phase 3

Derived summary, not an approval. Isolation: `same_context`, which is weaker
than `separate_context`.

## Review packet

- Scope: `inspect --steps --amplitudes`
  ([ADR 0233](../../architecture/adr/0233-observed-amplitudes.md)).
- Canonical documents: the
  [specification](../../specs/staqex-simulator-amplitude-observation.md), the ADR
  with its amendment, the
  [trace](../traces/2026-12-31-liss-0104-amplitude-display-plan.md).
- Changed files: the observation port, `stage_observation.py`, `cli_steps.py`,
  `cli.py`, `cli_local.py`, one test file, records. `joint.py` is unchanged.
- Findings and dispositions:
  1. The withheld reason was a string shared by two modules. Applied: the
     `AmplitudesWithheld` enum in the port.
  2. The rule that hides `__` names was written twice. Applied: `_listed_names`.
  3. ADR 0233 still described a kernel flag. Applied: the approved amendment.
  4. A `path_phase` column appears only for a factor other than 1; no test pins
     it. Not applied: Phase 3 adds no behavior test.
  5. Programs with a `foreach` register show no table. Out of scope:
     [LISS-0626](../../issues/LISS-0626-steps-omit-foreach-register-elements.md).
- Remaining blockers: none.
- Verification result and tested SHA: recorded in the trace.
- Spec-to-change mapping: scenarios 1-9 and the unlisted-value rule to the test
  names (`a01`-`a10`).
- Assertion or behavior changes: no test edited after Red. The refactor changes
  no output.
- Consumer compatibility: the port field `amplitudes_withheld` changes type; its
  only reader is `cli_steps.py`, and it is not on `main` yet.
- Structure budget: `cli.py` is 312 lines (307 on `main`); kept, since the
  addition is one argument declaration in the parser. The other files are under
  150.
- Effective review route: `same_context` (`runtime-routing.toml`).
- Next approval required: pull request request and merge instruction.

## Limits

The table shows what the simulator stores. Where a recorded defect makes that
state wrong (LISS-0615, LISS-0617 to LISS-0625), the table shows it wrong.
