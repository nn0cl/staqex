# Review Summary — LISS-0596 inherited-consumer Phase 1 Red

## Review packet

- **Scope:** Review the approved test/support-only Phase 1 correction for the
  inherited LISS-0590–0594 consumers. No product implementation, commit, or
  delivery action was authorized here.
- **Canonical documents re-read:** accepted LISS-0596 spec, Issue, WP-0176,
  accepted 2026-12-13 Phase 0 amendment and Phase 1 execution request,
  refactor-autonomy policy, verification policy, runtime-routing policy and
  settings, same-context review procedure, source-code-quality, and process
  lessons. The exact test/support diffs and deterministic outputs were read
  from disk.
- **Changed files:** 12 of the 15 pinned test/support files changed; three
  pinned files remained byte-identical. The five allowed lifecycle records,
  this Review Summary, and the Phase 1 execution request are the only other
  Phase 1 records in scope. Product files, fixtures, and baseline JSON were not
  edited as part of this correction. Other dirty product/template paths were
  already present in the shared worktree; they are not attributed to this
  Phase 1 correction and were left untouched.
- **Findings and dispositions:**
  1. O03/O04 now observe the relocated operator owner's `Ty`; the tests first
     assert identity with the facade-exported `Ty`. Factory freshness,
     exception-instance propagation, call-site and restoration assertions
     remain. **Closed** against the accepted contract, which names exported
     identity and operator behavior, not monkeypatch assignment to an internal
     facade global.
  2. Predecessor projection preserves parent package context and immutable
     source evidence. **Closed** by C11 and the inherited historical readers.
  3. Exact partial consumer roots and malformed complete successors remain
     distinct; strict successor and mutation controls remain. **Closed** by
     C12 and inherited copied-root checks.
  4. Parser-only/predecessor copies exclude LISS-0596-only successors while a
     validated post shape includes the exact successor closure. **Closed** by
     C13/G05 and inherited composition checks.
  5. One Active-Red/Issue phase mismatch was found during review. The Issue,
     WP, spec, manifest and trace now consistently record
     `Phase 1 Red reviewed; acceptance pending`. **Closed** by rerun lifecycle
     checks.
- **Remaining blockers:** Phase 1 acceptance is pending. Renewed Phase 2
  approval is still required before root all-blocking verification or any
  further production changes. No root all-blocking result is claimed.
- **Verification result:** Focused `python3.12 -m pytest
  tests/test_liss_0596_residual_body_split_red.py -q`: **109 passed** in
  118.22s. Inherited `python3.12 -m pytest tests/test_liss_059[0-4]*.py -q`:
  **807 passed** in 992.93s. `python3.12 tests/spec_verification/run_all.py`:
  **161/161**. `scripts/check-test-lifecycle.py`,
  `scripts/check-document-lifecycle.py`, and `git diff --check`: pass. The
  inherited cohort was rerun after all test/support corrections; the focused
  suite was rerun on the same source/test state. Lifecycle-only metadata was
  synchronized after those suites, with the lifecycle and diff checks rerun.
- **Tested revision/environment:** base HEAD
  `91f0f7a1268536095ec6f15130004f36201d7709` plus dirty worktree; CPython
  3.12.6, pytest 9.0.3, macOS. These are dirty-worktree results, not
  commit-SHA results. The 807-node inherited suite is not the repository's
  root all-blocking suite.
- **Failure comparison:** starting inherited baseline was **746 passed / 61
  failed** (807 collected). The corrected inherited cohort is **807 passed / 0
  failed**, resolving the 61 observed failures. The failure groups and
  prescribed corrections are enumerated in the accepted Phase 0 amendment.
  No exclusions were added. Root all-blocking and production behavior outside
  the specified inherited/focused cohorts remain unassessed at this phase.
- **Spec-to-change and assertion review:** changes map to Phase 0 clauses 1–6
  and the correction contract. C11–C13 add package-context, partial-vs-invalid
  root, and parser-only/pre/post closure coverage. The only observer retarget
  is the authorized O03/O04 owner binding. No historical fixture, baseline
  JSON, exclusion, or product assertion was changed. Existing negative
  controls continue to reject missing/extra owners, malformed successor
  shapes, and unauthorized carrier bytes.
- **Consumer/import and structure disposition:** this Phase 1 is test harness
  work; no product consumer/import path changed during this correction. The
  previously dirty production split remains under its separate Phase 2
  authorization and has not been certified by this review. Source structure
  budget is not assessed in a test-only correction.
- **Effective review route:** `same_context`, as configured. This is weaker
  isolation than `separate_context`; the host could not switch models in
  session. The reviewer re-read source artifacts and diffs and reran focused,
  inherited, spec and lifecycle checks rather than relying on implementation
  recollection. No separate-context reviewer was available or required by the
  configured route.
- **AI-delegated decision:** Phase 1 Red accepted on 2026-12-13 under the
  active LISS-0596 grant after same-context review. The 109 focused checks,
  807 inherited checks, spec verification, and lifecycle checks provide the
  acceptance evidence above. This accepts the test/support correction only;
  it does not itself renew Phase 2 or authorize delivery.
- **Next decision:** AI-delegated Phase 2 renewal review against the exact
  accepted test/support hashes and original 17 production paths. The human
  approval button was an erroneous extra gate. Root all-blocking remains
  sequenced after the Phase 2 renewal decision.

## Pinned test/support hashes

SHA-256 values below are the final reviewed worktree bytes. All 15 files are
listed to make unchanged paths explicit.

| Path | SHA-256 |
|---|---|
| `tests/liss_0590_guard_support.py` | `b9768b534576ad6db05c53a0b80f4407ddc4e4e0e073a202d35118c62d58918b` |
| `tests/test_liss_0590_operator_behavior_red.py` | `a2faff56d1813d587b12261cbc74e0844a47081ca7c35c340f500de7762c68b4` |
| `tests/test_liss_0590_operator_guard_migration_red.py` | `7c7f57a747b7d93a6ae15e2269a905c85f5bedf6953d167c6b6414ac8403026f` |
| `tests/test_liss_0590_operator_ownership_red.py` | `5d9618f91304f696296009489d1c6733ba51f45d9afed3a11e755aed2a9ca671` |
| `tests/liss_0591_guard_support.py` | `297a47bea8629fa81ee1155ad94ca4a45f241e4819054a1d0665b9df668b1b41` |
| `tests/test_liss_0591_guard_migration_red.py` | `6994f0f3e70b6a88b5f90b795cb93366dce9eb93693809f85e6cebd256a4a606` |
| `tests/test_liss_0591_ownership_red.py` | `04d967380221caad8b83894ec5c05cd53317ce7339036129a1952f3bfc559eec` |
| `tests/liss_0592_guard_support.py` | `9d3aaa0e620af826dba3ac09a98f8c2aed62767ceee70ebb386ac04d2683af3a` |
| `tests/test_liss_0592_boundary_red.py` | `9b6eca628ae947dcd3c742f1381440fdeea80b80bdb89337672b94934cb3ddad` |
| `tests/test_liss_0592_guard_migration_red.py` | `4524a168dc8e94d001e115fa116d8793a0cdf72e9e74300764c5798a986f5cea` |
| `tests/liss_0593_guard_support.py` | `14d1350b8d0227ef664c347564e650667e71baf7dc4b61a20c18518f72139a7d` |
| `tests/test_liss_0593_guard_composition_red.py` | `b2be13e21c210627062919c7a3ae9ae7f4a59c38ea0fd9e2d3f9a6447a1f6311` |
| `tests/test_liss_0593_pure_families_red.py` | `3eaf59db3149175f85cfd6a3f3cdd0d17d4266b222b7e90a6e25be39af94fafd` |
| `tests/liss_0596_guard_support.py` | `8470994fb1dc4ec7c9db1970adaf8480f77d8b55da1ea65e705e6a4ea95d43b2` |
| `tests/test_liss_0596_residual_body_split_red.py` | `739b9fb1781b0f6621cdc1f2814522917138a55a7cd12fd9b96e7a53ac58f821` |

## Evidence links

- Canonical Register: [LISS-0596](../../issues/LISS-0596-typechecker-parser-residual-body-split.md)
- Work plan: [WP-0176](../../work-plans/WP-0176-responsibility-split-batch-program.md)
- Representative Trace: [LISS-0596 post-shape harness amendment](../traces/2026-12-12-liss-0596-post-shape-harness-amendment.md)
- Detailed Evidence: [Phase 1 execution request](2026-12-13-liss-0596-inherited-consumer-phase1-execution-request.md), [Phase 0 amendment](2026-12-13-liss-0596-inherited-consumer-phase0-amendment-request.md)
