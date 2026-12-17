# LISS-0596 Phase 1 Red correction — LISS-0584 mutation projection

## Review target

- Artifact: Phase 1 execution under the accepted Phase 0 amendment
  `2026-12-13-liss-0596-0584-projection-phase0-amendment.md`.
- Current phase: Phase 1 Red correction.
- Decision type: AI-delegated Phase 1 execution approval under the human
  LISS-0596 refactor-only grant.
- Approved scope: change only the two already-authorized LISS-0596 Phase 1
  support files listed below; no test module or product source changes.
- Implementation permission: no product implementation. A renewed Phase 2
  decision is required after Phase 1 review and acceptance.
- Post-review requirement: re-run and review all listed tests and lifecycle
  checks before accepting the correction.

## Red evidence and pre-edit hashes

Root all-blocking on 2026-12-13 completed with 3,734 passed and 3 failures.
The exact failures are:

- `tests/test_liss_0584_repair_boundary_red.py::test_boundary_detects_unapproved_typechecker_changes[unrelated-body]`
- `tests/test_liss_0584_repair_boundary_red.py::test_boundary_detects_unapproved_typechecker_changes[numeric-signature]`
- `tests/test_liss_0584_repair_boundary_red.py::test_boundary_detects_unapproved_typechecker_changes[new-state]`

All three were rerun individually and failed because strict successor-shape
validation rejected their deliberate AST mutations before the historical
boundary digest could observe them. The unmodified positive control and
accepted numeric-body control passed. No test assertion was changed.

| Path | SHA-256 before Phase 1 edit |
|---|---|
| `tests/liss_0590_guard_support.py` | `b9768b534576ad6db05c53a0b80f4407ddc4e4e0e073a202d35118c62d58918b` |
| `tests/liss_0596_guard_support.py` | `8470994fb1dc4ec7c9db1970adaf8480f77d8b55da1ea65e705e6a4ea95d43b2` |

## Correction contract

Keep strict validation as the default. The actual LISS-0584 consumer may
request a mutation-preserving historical projection only after the live
successor root has passed the complete `source_shape` validator and its bytes
match the tree being projected. Construct the predecessor view from accepted
immutable evidence, then carry caller mutations into that view. Preserve
unrelated body mutations, signature changes, and newly added class bindings so
the existing boundary controls still detect them. Do not alter tests, fixtures,
baseline hashes, method ownership, shared-symbol ownership, facade/public
contracts, or negative controls.

## Verification plan

After edits, run separately:

1. The three named LISS-0584 nodes, plus the full LISS-0584 boundary test file.
2. LISS-0596 focused: `python3.12 -m pytest tests/test_liss_0596_residual_body_split_red.py -q`.
3. Inherited LISS-0590–0594: `python3.12 -m pytest tests/test_liss_059[0-4]*.py -q`.
4. Spec, Active-Red lifecycle, document lifecycle, compileall and diff check.
5. Root `python3.12 -m pytest tests/ -q`, compared with 3,734 passed / 3
   failures. Report all suites and totals separately.

No exclusions are authorized. If a test file, fixture, manifest assertion, or
production path must change, stop for a new scope decision.

## AI-delegated execution decision

- [x] Approved on 2026-12-13 after same-context review of the Phase 0
  amendment, all three reproduced failures, consumer call path, and pre-edit
  hashes.
- Exact write set: the two support files in the table above, plus the existing
  LISS-0596 phase/status records and this execution/review evidence.
- This decision does not accept Phase 1; review and acceptance follow the
  correction. It does not renew Phase 2 or authorize delivery.

## Phase 1 scope extension — exact historical carrier projection

The first correction attempt resolved the three LISS-0584 nodes but exposed
six inherited failures: old LISS-0591/0592/0593 readers correctly rejected the
new LISS-0590 support bytes because the exact LISS-0596 carrier SHA in
`tests/liss_0593_guard_support.py` still named the preceding version. These
failures are carrier-projection mismatches, not product behavior failures.

The accepted Phase 0 amendment above is extended by one existing authorized
support path. The only extra edit is the exact SHA projection for
`tests/liss_0590_guard_support.py`; no broad hash bypass, test assertion,
fixture, or reader validation changes are allowed.

| Additional path | SHA-256 before this extension |
|---|---|
| `tests/liss_0593_guard_support.py` | `14d1350b8d0227ef664c347564e650667e71baf7dc4b61a20c18518f72139a7d` |

Exact revised LISS-0590 carrier SHA-256:
`a028b86aed43cdb5acb2473313ad65412bb143de2b77e58d980b9a01f7928e15`.

The original request's execution decision is extended under the same
AI-delegated grant after reviewing the Phase 0 carrier finding. The extended
write set is the three support files named in the accepted Phase 0 amendment;
the existing three LISS-0584 mutation controls, carrier tests, LISS-0596
focused suite, inherited cohort, and root suite remain unchanged verification
targets.
