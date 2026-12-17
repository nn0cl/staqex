# Review Request: qpex template regression fixture correction

## Review Target

- Artifact: bounded correction to the newly synchronized template distribution test fixture
- Current phase: Phase 1 fixture correction completed; review/acceptance pending
- Requested approval: accept the reviewed Phase 1 fixture correction
- Approval type: phase
- Approved scope if accepted: `scripts/tests/support.py` only, plus this request's outcome records and the process lesson application
- Implementation allowed: no product implementation; test-helper correction only after this approval
- Post-review required: Adjudicator acceptance before relying on the corrected suite
- Branch / SHA: `codex/refactor-autonomy-template-sync-20261211-86353382` / `60638266e821afa9968ab273520199b2959ce345` (dirty)

## Observed Failure

The synchronized regression suite ran 21 cases on macOS 27.2.1 arm64 / Python
3.15.2: 2 failures, 1 error, 18 passes.

- `test_selected_base_is_passed_to_github` and
  `test_update_preserves_target_owned_settings` reached the updater's expected
  safety refusal because the fixture includes qpex's two distinct ADR 0217
  files. The fixture copies adopter architecture history into a template
  source/target and therefore creates a real numbered-file collision unrelated
  to those test scenarios.
- `test_branch_collision_preserves_target` errored while `shutil.copytree`
  copied the fixture Git `.git/objects` directory; the report contains missing
  loose-object paths during that copy.
- The independent invisible-Unicode tests pass 8/8 when run from
  `scripts/tests/`.

The same template regression suite passed in template CI run #103 on the
template PR head; the failures are specific to running its unadapted fixture
inside qpex, whose ADR sequence intentionally differs from the template.

## Proposed Bounded Correction

Modify only `scripts/tests/support.py`:

1. Build the synthetic template snapshot without qpex-only architecture ADRs
   numbered above the shared template ADR range. Keep the dedicated synthetic
   `0099` collision test intact so collision refusal remains covered.
2. Clone the committed fixture repository with Git instead of recursively
   copying its `.git/objects` directory.

Preserve every test ID, assertion, fixture control, and test count. Do not
change product code, `test_distribution.py`, `test_invisible_unicode.py`,
verification exclusions, or qpex ADR numbering.

## Verification After the Correction

- Run all synchronized template regression cases; require all 21 to be
  collected and passing, including the explicit synthetic number-collision
  control.
- Rerun qpex document lifecycle, invisible-Unicode, contract mirror, workflow
  syntax, and `git diff --check` checks.
- Run qpex CI on the final sync branch SHA; preserve kernel and spec-verification
  jobs. Report these results separately from the template regression cohort.

## Decision

- [x] Execution approved — support-fixture correction completed within scope
- [ ] Review/acceptance pending
- [ ] Accepted
- [ ] Rejected

Approval authorizes test-support edits and their focused verification only.
Review/acceptance and merge remain separate gates.
