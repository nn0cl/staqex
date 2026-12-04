# LISS-0595 copied-root composition: bounded Phase 1 correction request

## Review Target

- Artifacts: `tests/liss_0593_guard_support.py::carrier_after`, G01 in `tests/test_liss_0593_guard_composition_red.py`, and its G05 `g_liss0595_support` expected carrier transform
- Current phase: Phase 2 Green is paused at inherited O07 failures
- Requested approval: authorize a bounded Phase 1 Red correction, then rerun/review/accept it
- Approval type: phase
- Approved scope: update the exact G01 staged-reader composition and G05 expected helper bytes so inherited consumer roots stage all six declared LISS-0594 successor modules with their pinned SHA-256 values and the staged LISS-0590 reader delegates the historical facade projection. Keep the six-path allowlist exact; preserve all unrelated G01–G09 assertions, node IDs, historical fixtures, baseline evidence, and negative controls.
- Implementation allowed: no Phase 2 implementation until this corrected test artifact is reviewed and accepted. The separately approved Phase 2 authorization remains recorded but paused.
- Post-review required: yes; rerun the corrected Red and all three inherited consumer suites, compare failure IDs, review the new digest, and obtain human acceptance.

## Evidence and Proposed Correction

The G05 corrected artifact was accepted at SHA-256
`afaaf7f49526daae360aeae6ff4473a29684564014c0cb894db4d9ebbbe13826`.
Its Phase 2 consumer rerun now passes G01/G05 but leaves 16 O07 failures.

Two source-shape gaps cause those failures:

1. LISS-0591 B03/B07 and LISS-0592 R06 dependency roots contain the current
   `unitarity_check.py` facade but no `unitarity_*.py` successors. The exact
   source validator correctly rejects this mixed shape.
2. LISS-0593 F09/G07 copies all six successor files, but its generated staged
   `tests/liss_0590_guard_support.py` carrier does not include the accepted
   historical-facade delegation used by the live carrier.

A read-only probe confirms `full_guard_root` has all seven expected files and
passes `unitarity_source_shape`; `dependency_root` has only the facade and is
rejected as an unauthorized/mixed source shape.

Proposed test correction:

- Add explicit raw-byte composition for the staged 0590 historical-facade
  projection in `carrier_after` and assert that exact generated carrier in G01.
- Extend the G05 expected carrier transform with the bounded exact-source
  dependency staging behavior used by the inherited copied-root setup. It must
  copy/validate only the six declared successor files, using the pinned hashes,
  and retain the live G05 full-byte equality assertion.
- Leave all historical baselines, fixture bytes, and unrelated carrier
  assertions unchanged. No wildcard, partial successor allowance, or fallback
  to missing-source snapshots is allowed.

## Verification Plan

- Focused: G01, G05, and the full LISS-0594 acceptance test module.
- Consumer matrix: LISS-0591 B03/B07, LISS-0592 R06, and LISS-0593 F09/G07.
- Static checks: Ruff, Active-Red lifecycle, document lifecycle, and
  `git diff --check`.
- Report the same consumer command's failure IDs against its last result:
  326 passed / 16 failed, all 16 O07 source-shape projection failures.
- Phase 2 remains paused until the new artifact is reviewed and accepted.

## Decision

- [x] Approved on 2026-12-03 for the bounded S07/G01/G05 Phase 1 correction described above.
- [ ] Approved with comments
- [ ] Rejected
- [ ] Needs ADR
