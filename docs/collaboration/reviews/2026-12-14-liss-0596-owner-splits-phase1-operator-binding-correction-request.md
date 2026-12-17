# LISS-0596 Phase 1 Red correction — operator binding and F06 inventory

## Design intake

[DESIGN CHECK]
- Failing evidence: inherited cohort 782 passed / 25 failed, comprising the
  LISS-0590 O03/O04 dynamic `Ty` injection cases and one LISS-0593 F06
  successor-inventory check. The Phase 2 root verification was interrupted at
  1,033 passed while known regressions remained, so it is incomplete.
- Exact test/fixture paths: `tests/test_liss_0596_residual_body_split_red.py`,
  `tests/fixtures/liss_0596/baseline.json`, and
  `tests/test_liss_0593_pure_families_red.py`.
- Exact owner/support path: `tests/liss_0596_guard_support.py`.
- Production paths already inside approved Phase 2 set: `compiler/staqex/typecheck.py`,
  `compiler/staqex/typechecking/operators.py`, and
  `compiler/staqex/typechecking/operator_domains.py`.
- Correction: record `_operator_index_type` as retained in `operators.py`,
  require exactly 53 moved bodies, and make F06 add the validated exact
  LISS-0596 successor inventory to its existing production paths. Do not
  weaken O03/O04 assertions or change the moved method body/hash.
- Current phase: Phase 1 Red correction. Phase 2 remains paused until this
  correction is reviewed and accepted.
- Requested approval type: bounded test/manifest correction execution;
  implementation permission: only the named ownership adjustment above, no
  behavior change.
- Post-review: focused LISS-0596; O03/O04; F06; inherited and adjacent; then
  AI review/acceptance before Phase 2 resumes.
- Routing: same_context review; no separate-context route is configured.
