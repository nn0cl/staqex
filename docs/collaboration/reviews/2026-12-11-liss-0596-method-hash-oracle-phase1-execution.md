# LISS-0596 method-hash oracle — Phase 1 Red execution

## Design and readiness

- Current phase: Phase 1 Red correction.
- Approval type: AI-delegated Phase 1 execution under the 2026-12-11 human
  LISS-0596 refactor-only grant.
- Phase 0 amendment: accepted by the Adjudicator on 2026-12-11; see the
  [Phase 0 amendment](2026-12-11-liss-0596-method-hash-oracle-phase0-amendment.md).
- Approved scope after interpreter audit: retain the accepted 195 baseline
  hashes, verify them under CI's Python 3.12 runtime, and add exact
  hash-integrity negative controls.
- Implementation permission: no product implementation.
- Exact paths: `tests/liss_0596_guard_support.py` and
  `tests/test_liss_0596_residual_body_split_red.py`. The baseline fixture is
  read-only and retains its accepted SHA.
- Starting SHA-256:
  - baseline: `291c7528b8c3f11b53a44bc6b0e3d75cfa806e227e3512bd1179d9738390a836`
  - support after the approved shared-helper correction:
    `724756bdcac518adab9f946787c4f0521ef7ee8354aac836a6efdccd7857c259`
  - test after the approved shared-helper correction:
    `3eccbcefec4677aa93e9acfba63fd1e87e1f8b491966de9f58190779594905e3`
- Baseline result: all 195 hashes match immutable snapshots under Python
  3.12.6. CPython 3.14/3.15 produce different AST dump hashes; those runtimes
  are not used for the accepted baseline comparison.
- Applicable lessons: derive expectations from immutable evidence; preserve
  all fixture fields outside the explicitly approved map; retain negative
  controls for missing, extra, and modified entries; label expected Red
  separately from unexplained failure.

## Phase 1 execution boundary

1. Preserve all 195 accepted hash values and the baseline fixture unchanged.
2. Run snapshot/hash checks under Python 3.12, the CI-pinned runtime.
3. Add controls proving a changed, missing, or extra method hash is rejected.
4. Keep the separately accepted `_call_op_name` import normalization and its
   controls intact.

## AI-delegated decision

- [x] Phase 1 Red execution approved by the AI under the human LISS-0596
  grant on 2026-12-11, after Phase 0 acceptance.
- Implementation permission: no.
- Result: accepted by the AI under the LISS-0596 grant on 2026-12-11 after
  same-context review; see the linked [Phase 1 Review Summary](2026-12-11-liss-0596-method-hash-oracle-phase1-review-summary.md).
- Post-review required: yes; renew Phase 2 review/approval before product
  edits.
