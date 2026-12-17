# Review Summary — LISS-0596 C05/C10 alias-oracle amendment

## Review packet

- Scope: same-context review of the proposed bounded Phase 0 correction for a contradictory C05 import-alias oracle and C10 private-facade alias contract. No tests or production source were edited.
- Canonical artifacts reread: LISS-0596 accepted spec (C05/C10), Phase 2 renewal request, `tests/liss_0596_guard_support.py`, `tests/test_liss_0596_residual_body_split_red.py`, plus Phase 1 acceptance evidence.
- Changed files: this Phase 0 amendment and its Review Summary only.
- Findings and dispositions:
  - The accepted C10 test requires private aliases `_check_access_bounds`, `_type_of`, `_parse_module_info`; C05's `APPROVED_FACADE_IMPORT_ALIASES` currently lists only `_register_parser_constructor`. Disposition: request adds only the three exact name-to-alias pairs and preserves all C10 checks.
  - Applying each exact import to the accepted post-shape fixture is rejected by the live C05 validator with `unapproved facade import alias`. Disposition: independently reproduced for all three symbols without changing production source.
  - Importing these symbols under their public names would violate the accepted public export manifest. Disposition: no relaxation proposed; exact private aliases remain required.
  - The proposed correction adds positive/negative controls and changes no production path, historical fixture, existing behavior assertion, or exclusion. Disposition: limited to two test/support paths plus separately listed phase/status records in the future Phase 1 execution request.
- Remaining blockers: Phase 0 amendment was accepted on 2026-12-11. Separate Phase 1 execution approval, review/acceptance, and renewed Phase 2 approval are required. No implementation permission arises from this design packet.
- Verification: read-only reproducer rejected all three exact alias imports as `unapproved facade import alias`; `git diff --check` passed; document lifecycle passed. No pytest suite was rerun for this design review.
- Tested SHA/environment: HEAD `91f0f7a1268536095ec6f15130004f36201d7709`, dirty worktree; Python 3.12.6, macOS 27.2.0 arm64. Previously authorized pre-implementation focused LISS-0596 run: 61 passed, exactly nine declared C03/C05/C07/C08/C10 Reds; no production source was changed.
- New/resolved failures: no suite failures were introduced or resolved. The three exact candidate facade imports are each rejected by C05, demonstrating the oracle conflict. Other suites were not run for this design review.
- Spec-to-change mapping: C05 permits only reviewed owner imports and aliases; C10 requires these exact three private compatibility aliases and stable public exports. No acceptance assertion is weakened; the proposed new controls make the allowed syntax explicit.
- Consumer import compatibility and structural budgets: no product source changed. C10's public identity/export consumers remain unchanged. Source structure budgets are not applicable; no `[source_structure]` threshold is configured.
- Effective review route: `same_context`, weaker than separate-context; implementation route is `host`; no model identifiers are configured. No separate-context reviewer was available or required by runtime routing.
- Process lessons applied: do not weaken exact predecessor/import guards; test both positive accepted successor shapes and negative alias mutations; stop implementation when accepted Red contracts conflict rather than coding around the oracle.
- Next approval: Phase 1 Red correction execution only. Implementation permission: none for this correction; the previously approved Phase 2 cannot proceed until the corrected test oracle is reviewed/accepted and Phase 2 is renewed.

## Evidence links

- Canonical Register: [LISS-0596 spec](../../specs/typechecker-parser-residual-body-split.md).
- Representative Trace: [LISS-0596 handoff](../traces/2026-12-10-liss-0596-phase0-handoff.md).
- Detailed Evidence: [Phase 0 alias-oracle amendment](2026-12-11-liss-0596-c05-alias-oracle-amendment.md), [Phase 2 renewal request](2026-12-10-liss-0596-phase2-renewal-request.md), and the accepted C05/C10 implementation tests and guard support.
