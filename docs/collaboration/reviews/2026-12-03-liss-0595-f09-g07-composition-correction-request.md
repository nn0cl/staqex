# LISS-0595 F09/G07 staged-carrier composition: Phase 1 correction request

## Review Target

- Artifacts: `tests/liss_0593_guard_support.py::carrier_after` for `CARRIERS[1]`, `g_liss0595_support`, and G05's exact-carrier assertion
- Current phase: Phase 2 Green, partially implemented; F09/G07 remain blocked
- Requested approval: authorize one bounded Phase 1 Red correction, then rerun/review/accept it
- Approval type: phase
- Approved scope: make the staged LISS-0591 carrier generated for F09/G07 include the exact accepted LISS-0595 support composition already pinned by G05. Keep all G01–G09 node IDs, historical fixtures/baselines, unrelated carrier digests, negative controls, and exact successor path/hash checks unchanged.
- Implementation allowed: no additional Phase 2 changes until this corrected test composition is reviewed and accepted. The prior Phase 2 authorization remains recorded.
- Post-review required: yes; rerun G01/G05/F09/G07, all three inherited suites, review the resulting artifact SHA, and obtain human acceptance.

## Evidence and Proposed Correction

The S07/G01/G05 correction was accepted at test SHA
`9d51a97169c5b68fabdd0fb4ab31576470a3cf0727a66d941ee5d72bfa0a553c`.
Phase 2 then added exact successor copying to `copy_parser_dependencies`.
The selected failing-consumer command reports 13 passed / 4 failed: B03/B07,
R06, and G05 pass; only F09/G07 pre/post fail.

Read-only probes confirm:

- `full_guard_root` contains the exact post-split source files.
- It then overwrites `tests/liss_0591_guard_support.py` with the LISS-0593
  `carrier_after` projection, which contains no LISS-0595 source validator.
- The live LISS-0591 carrier does contain the validator. The staged module
  therefore lacks `unitarity_source_shape`, so its facade reader returns raw
  changed bytes and O07 rejects them.

Proposed correction: extend the existing LISS-0593 carrier generator so its
staged LISS-0591 support carrier composes the exact LISS-0595 helper delta from
the accepted G05 projection. Keep the full byte comparison and the exact
six-successor inventory. No missing-path allowance or live-file-as-expected
shortcut is permitted. G05 must compare the staged carrier against this exact
composed generator.

## Verification Plan

- Focused: G01, G05, F09 pre/post and G07 pre/post.
- Consumer suites: LISS-0591 B03/B07, LISS-0592 R06, and LISS-0593 F09/G07.
- Static checks: Ruff, Active-Red lifecycle, document lifecycle, and
  `git diff --check`.
- Compare the same focused consumer command against its current result:
  13 passed / 4 failed, with all four failures in F09/G07.
- No additional implementation until human acceptance of the corrected Red
  artifact.

## Decision

- [ ] Approved
- [ ] Approved with comments
- [ ] Rejected
- [ ] Needs ADR
