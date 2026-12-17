# LISS-0596 relative-import Phase 1 Red correction request

## Review Target

- Artifact: accepted [LISS-0596 specification](../../specs/typechecker-parser-residual-body-split.md)
  and accepted [Phase 0 amendment](2026-12-04-liss-0596-relative-import-phase0-amendment.md)
- Current phase: Phase 0 amendment accepted; Phase 1 Red correction execution pending
- Requested approval: authorize the bounded Phase 1 Red oracle correction and execution
- Approval type: Phase 1 execution approval
- Approved scope: C03 normalization of only the nine manifest-pinned relative-import levels
- Implementation allowed: no
- Post-review required: yes; same-context review and separate Red acceptance, then renewed Phase 2 approval
- Execution batch ID: `WP-0176-LISS-0596-core-facades`
- Base: `d79fd9cf7eaaf705c5d97d76c2ec1a34657d10d4`

## Exact paths

1. `tests/test_liss_0596_residual_body_split_red.py`
2. `tests/liss_0596_guard_support.py`
3. `tests/fixtures/liss_0596/baseline.json`

No production source, existing carrier, predecessor fixture, active-Red
registration, or other test path is included.

## Authorized correction

- Add immutable `method_relative_imports` baseline evidence for exactly these
  nine methods: TypeChecker `_check_qft_call`, `check_access_bounds`,
  `_member_visibility`, `_check_external_member_access`,
  `_check_mixed_units`, `_promoted_result_unit`; Parser `_use_decl`,
  `_is_type_first_start`, `_unary`.
- Record original import level, module, imported names, aliases, and source
  order. Preserve existing original method AST hashes and source snapshots.
- In C03, normalize only the exact level field for imports identified by that
  manifest. Assert candidate owner imports increase the level by exactly one,
  preserve module/names/aliases/order, and resolve to the same absolute module
  using `importlib.util.resolve_name` with the original and owner packages.
- Reject unlisted or additional relative imports, altered import targets,
  names, aliases, ordering, duplicate/missing owners, and any other AST change.
- Keep the expected pre-implementation C03 ownership failure; this correction
  must not make the implementation-dependent assertion pass prematurely.

## Required verification and review

After the authorized edit, report exact file SHA-256 values and run focused
LISS-0596 Red, relevant inherited consumer/root checks, lifecycle and spec
verification as required by repository policy. Separate the expected C03 Red
from unexpected failures. Produce a review record; do not proceed to Phase 2
until the Adjudicator separately accepts the corrected Red result and grants
renewed Phase 2 implementation approval.

## Decision

- [ ] Approved
- [ ] Approved with comments
- [ ] Rejected
- [ ] Needs revision
