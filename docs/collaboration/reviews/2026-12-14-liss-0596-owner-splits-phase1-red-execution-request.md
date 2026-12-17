# LISS-0596 additional owner modules — Phase 1 Red execution

## Decision record

- Current phase: Phase 0 design accepted on 2026-12-14.
- Requested approval type: AI-delegated Phase 1 Red execution under the human
  LISS-0596 refactor-only grant.
- Approved design: [Phase 0 design](2026-12-14-liss-0596-owner-splits-phase0-design.md)
  and its [Review Summary](2026-12-14-liss-0596-owner-splits-phase0-review-summary.md).
- Scope: tests, support, baseline owner/path metadata and five current-state
  records only, on `codex/liss-0596-residual-bodies`.
- Implementation permission: no product-source edits; no source implementation.
- Post-review: same-context test review and Phase 1 acceptance are required
  before a separate Phase 2 implementation decision.
- Delivery: commit/push/PR/CI delivery/merge remain excluded.

## Exact test/support path boundary and pre-edit hashes

All 16 file hashes were checked immediately before this request was written.
These files already contain unrelated or earlier accepted dirty work; edit
only the exact projection/owner-map changes required below, preserve all other
bytes and report the attributable diff.

| Path | Pre-edit SHA-256 |
|---|---|
| `tests/liss_0590_guard_support.py` | `a028b86aed43cdb5acb2473313ad65412bb143de2b77e58d980b9a01f7928e15` |
| `tests/test_liss_0590_operator_behavior_red.py` | `a2faff56d1813d587b12261cbc74e0844a47081ca7c35c340f500de7762c68b4` |
| `tests/test_liss_0590_operator_guard_migration_red.py` | `7c7f57a747b7d93a6ae15e2269a905c85f5bedf6953d167c6b6414ac8403026f` |
| `tests/test_liss_0590_operator_ownership_red.py` | `5d9618f91304f696296009489d1c6733ba51f45d9afed3a11e755aed2a9ca671` |
| `tests/liss_0591_guard_support.py` | `297a47bea8629fa81ee1155ad94ca4a45f241e4819054a1d0665b9df668b1b41` |
| `tests/test_liss_0591_guard_migration_red.py` | `6994f0f3e70b6a88b5f90b795cb93366dce9eb93693809f85e6cebd256a4a606` |
| `tests/test_liss_0591_ownership_red.py` | `04d967380221caad8b83894ec5c05cd53317ce7339036129a1952f3bfc559eec` |
| `tests/liss_0592_guard_support.py` | `9d3aaa0e620af826dba3ac09a98f8c2aed62767ceee70ebb386ac04d2683af3a` |
| `tests/test_liss_0592_boundary_red.py` | `9b6eca628ae947dcd3c742f1381440fdeea80b80bdb89337672b94934cb3ddad` |
| `tests/test_liss_0592_guard_migration_red.py` | `4524a168dc8e94d001e115fa116d8793a0cdf72e9e74300764c5798a986f5cea` |
| `tests/liss_0593_guard_support.py` | `9aa2b6fc67724a3a0d77558ffee375c2b372ceab761285f1c62ae8fe6a87237a` |
| `tests/test_liss_0593_guard_composition_red.py` | `b2be13e21c210627062919c7a3ae9ae7f4a59c38ea0fd9e2d3f9a6447a1f6311` |
| `tests/test_liss_0593_pure_families_red.py` | `3eaf59db3149175f85cfd6a3f3cdd0d17d4266b222b7e90a6e25be39af94fafd` |
| `tests/liss_0596_guard_support.py` | `28055fc8010e22403e887869a637ea1db9943a263fdae7a8c5ff756555ed0e09` |
| `tests/test_liss_0596_residual_body_split_red.py` | `739b9fb1781b0f6621cdc1f2814522917138a55a7cd12fd9b96e7a53ac58f821` |
| `tests/fixtures/liss_0596/baseline.json` | `291c7528b8c3f11b53a44bc6b0e3d75cfa806e227e3512bd1179d9738390a836` |

## Exact lifecycle-record paths

Only synchronize these existing records to this Phase 1 correction/result:

- `docs/issues/LISS-0596-typechecker-parser-residual-body-split.md`
- `docs/work-plans/WP-0176-responsibility-split-batch-program.md`
- `docs/specs/typechecker-parser-residual-body-split.md`
- `docs/testing/active-red-tests.toml`
- `docs/collaboration/traces/2026-12-13-liss-0596-phase3-scope-amendment-handoff.md`

The Phase 1 execution request and its Review Summary are new records. The
accepted Phase 0 design and Phase 0 Review Summary are immutable inputs.

## Red correction contract

1. Update `baseline.json` owner-map values for exactly the 54 methods in the
   accepted Phase 0 table. Keep every `method_ast_sha256` value, predecessor
   source snapshot, historical carrier byte, public export, relative-import
   manifest and shared-symbol owner unchanged.
2. Add exactly the eight Phase 0 paths to `successor_production_paths`, making
   the successor set 25. Keep the original 17 paths and accepted baseline
   source/hash inventory unchanged.
3. Update `assert_exact_owner_layout()` to require exactly the 25-path
   successor module set and exact single owners for the 54 revised mappings.
   Update `write_successor_shape()` to remove all eight modules when building
   a predecessor root and synthesize them from the immutable original method
   ASTs at their declared new owners.
4. Preserve every current C/T/P node and all negative controls. Add a named Red
   check for each of: (a) exact 25-path successor inventory, (b) no new module
   in predecessor roots, and (c) each of the 54 methods owned once with its
   accepted hash. The expected Red is structural only: implementation modules
   do not yet exist and implementation bodies remain in their current owners.
5. Adapt only the four existing LISS-0590–0593 consumer projections needed to
   compose the exact new `liss_0596_guard_support.py` bytes. Preserve each
   predecessor candidate, exact carrier SHA, order and missing/extra/mutation
   rejection controls. Do not broaden dynamic path discovery.
6. No production source, immutable evidence fixture, behavioral assertion,
   feature, test exclusion or blocking-suite definition may change. If another
   test/support path or frozen fixture must change, stop and prepare a new
   bounded Phase 0 amendment.

## Process lessons applied

- Hash every dirty overlapping test/support path before editing; preserve the
  captured starting bytes except for the listed correction.
- Keep AST hashes pinned to CPython 3.12.6 and apply only the two already
  accepted relative-import normalizations.
- Treat every copied-root generator and exact carrier byte projection as a
  consumer. Validate partial historical roots separately from complete
  malformed successors.
- Update Issue/spec/WP/Active-Red phase fields together and run lifecycle checks.

## Verification plan

- Before edits, recheck every pre-edit SHA above; any mismatch invalidates this
  execution record.
- Run the focused LISS-0596 Red suite and report expected Red IDs separately
  from passing controls.
- Run inherited LISS-0590–0594 and adjacent LISS-0584/0585/0587/0588/0589
  consumer checks; no root all-blocking run is required before Phase 2.
- Run spec verification, Active-Red/document lifecycle, syntax/import/cycle
  checks and `git diff --check`.
- Record changed paths, post-edit hashes, tested dirty HEAD/environment,
  failures against baseline, and residual unknown dynamic reachability. Tests
  verify acceptance only; this packet does not authorize implementation.

## AI-delegated decision

- Phase 0 accepted under the human grant on 2026-12-14; see the Phase 0 Review
  Summary.
- Phase 1 Red execution is approved by AI under the same human grant only after
  a same-context pre-edit review confirms all 16 hashes and the exact boundary.
- Phase 1 review/acceptance and Phase 2 implementation remain separate.
