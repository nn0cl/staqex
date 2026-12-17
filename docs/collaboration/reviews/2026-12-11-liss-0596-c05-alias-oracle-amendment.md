# LISS-0596 C05/C10 alias-oracle Phase 0 amendment

## Decision requested

- Current state: Phase 2 implementation approved but stopped before source edits; the focused pre-implementation run reproduced the accepted nine Reds and exposed a conflict between two accepted test clauses.
- Requested approval: accept this bounded Phase 0 amendment design only.
- Approval type: scope / Phase 0 acceptance.
- Implementation allowed: no. Test/support edits require separate Phase 1 Red execution approval, review, and acceptance. Production implementation then requires renewed Phase 2 approval against the corrected accepted artifacts.
- Post-review required: yes; Phase 1 execution/review/acceptance and renewed Phase 2 remain separate.

## Finding

Accepted C10 requires three private facade aliases with exact owner identity:

- `check_access_bounds` as facade `_check_access_bounds`.
- `type_of` as facade `_type_of`.
- `parse_module_info` as facade `_parse_module_info`.

The accepted C05 oracle in `tests/liss_0596_guard_support.py` permits only same-name imports and aliases listed by `APPROVED_FACADE_IMPORT_ALIASES`. That mapping currently lists only the Parser constructor registration alias. Therefore a conforming facade import for any of the three C10 aliases is rejected by C05, while importing each under its public name violates C10's public-export manifest. The contradiction is reproducible from the accepted test code without changing production files.

## Proposed bounded correction

Amend the C05 alias oracle to allow only:

```python
{
    "register_parser_constructor": "_register_parser_constructor",
    "check_access_bounds": "_check_access_bounds",
    "type_of": "_type_of",
    "parse_module_info": "_parse_module_info",
}
```

Add positive and negative test controls proving each exact owner/alias pair is accepted by `assert_facade_projection` and a different alias for the same import is rejected. Keep the existing C10 owner-identity and public-export assertions unchanged. Preserve all node IDs and meanings unrelated to these controls. No production source, immutable evidence, historical guard, or test exclusion changes.

### Proposed Phase 1 path set

- `tests/liss_0596_guard_support.py`
- `tests/test_liss_0596_residual_body_split_red.py`
- `docs/testing/active-red-tests.toml` for the approved phase transition only
- LISS-0596 Issue/spec, WP-0176 and the representative handoff for synchronized phase fields and next-gate recording

The exact test nodes, pre-edit SHA values, and transition text will be frozen in the separate Phase 1 execution request after this design is accepted. All accepted test assertions remain unchanged except for adding the explicit alias-guard controls.

## Red expectations and verification

- The new alias-oracle controls should pass against the current pre-implementation source projection because they test the harness's accepted import language.
- The existing C03/C05/C07/C08/C10 structural Red set must remain exactly those nine declared failures until production implementation; the accepted Phase 1 extension reported 61 passed plus those nine failures.
- No existing failure may be relabeled expected or excluded. Run focused LISS-0596, inherited LISS-0590–0594 consumers, spec verification, Active-Red lifecycle and the root blocking suite; report focused and blocking results separately with actual SHA/environment.
- The initial accepted Phase 1 file-attribution limitation remains disclosed. This correction does not claim to reconstruct its prior dirty bytes.

## Decision

- [x] Accepted — Phase 0 design only; Adjudicator replied `Phase 0 amendmentを承認` on 2026-12-11.
- [ ] Needs revision.
- [ ] Rejected.

Acceptance does not authorize Phase 1 edits or execution, production implementation, or any commit/delivery action.

The separate Phase 1 Red execution request is
[`2026-12-11-liss-0596-c05-alias-oracle-phase1-request.md`](2026-12-11-liss-0596-c05-alias-oracle-phase1-request.md).
