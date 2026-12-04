# LISS-0595 G05 Phase 1 Red correction request

## Review Target

- Artifact: `tests/test_liss_0593_guard_composition_red.py::g_liss0595_support` and `test_g05_live_generator_and_installed_caller_match_exact_repaired_bytes`
- Current phase: Phase 2 Green, blocked by the G05 exact-carrier mismatch
- Requested approval: authorize a bounded Phase 1 Red correction and Red rerun/review
- Approval type: phase
- Approved scope: update only the expected raw-byte composition for `tests/liss_0591_guard_support.py` so G05 models the exact LISS-0593 repaired carrier followed by the LISS-0595 source-projection additions; retain the G05 exact equality check, all other G01–G09 assertions and node IDs, all unrelated carrier digests, fixtures, and historical cohorts
- Implementation allowed: no additional implementation until the corrected G05 test artifact is reviewed and accepted; the existing Phase 2 approval remains recorded but is not executable until this Red correction is accepted
- Post-review required: yes; rerun G05 and the declared Red/consumer cohorts, review the resulting test SHA, and obtain human acceptance

## Evidence and Proposed Change

G01's exact LISS-0595 projection correction was accepted at SHA-256
`d96930f87ca4c7482597159391e2f81bc3a6f37ed909c48f38dac781b510e52d`.
The isolated G05 test still fails because `g_repaired_carriers()` reconstructs
the LISS-0593 carrier but does not include the exact LISS-0595 additions now
present in `tests/liss_0591_guard_support.py`.

At dirty HEAD `3a2b0bf71528108085ebdce8ce053d647fd5a330`, G05 reports the first
byte difference at offset 209; current and expected carrier sizes are 17,827
and 14,376 bytes. Inspection shows the expected bytes omit the LISS-0595 source
manifest/projection and related exact support, while the live file contains
the approved implementation. The current G05 failure does not show a runtime
semantic regression.

The proposed test-only correction will explicitly compose the exact
LISS-0595 support delta over the reviewed LISS-0593 repaired carrier and keep
the live-vs-generated full-byte equality assertion. No historical fixture,
baseline, production file, or other accepted guard assertion is proposed for
change. G01 and all unrelated G nodes remain byte-for-byte unchanged.

## Verification Plan

- Focused: isolated G05 exact-carrier test.
- Red cohort: LISS-0594 acceptance tests plus the complete LISS-0593 guard-composition tests.
- Consumer matrix: inherited LISS-0591/0592/0593 copied-root suites, with failure IDs compared to the current 324-pass/18-failure run and later 266-pass/5-failure combined run; totals across unlike cohorts must remain separate.
- Static checks: Ruff, Active-Red lifecycle, document lifecycle, and `git diff --check`.
- Implementation remains paused until human acceptance of the exact corrected Red artifact. The remaining O07 consumer behavior must then be solved within the existing S01–S11 Phase 2 scope or brought back for a separate decision if it requires any new test/assertion change.

## Decision

- [x] Approved on 2026-12-03 for the bounded test-only expected-composition correction described above.
- [ ] Approved with comments
- [ ] Rejected
- [ ] Needs ADR
