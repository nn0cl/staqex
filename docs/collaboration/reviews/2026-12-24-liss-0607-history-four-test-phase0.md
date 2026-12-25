# LISS-0607 Phase 0 Supplementary Specification for the 4 History-Check Files

2026-12-24. The human approved the [additional correction scope of 4 files](2026-12-24-liss-0607-history-phase2-blockers.md) and the start of the Phase 0 supplementary design. Feature Path, size M. Inherits the [R1 acceptance specification](../../specs/staqex-r1-reproducible-local-iteration.md) and the [preceding supplementary specification](2026-12-23-liss-0607-history-phase0.md). The existing checks depended on are LISS-0591, LISS-0593 and LISS-0606. R2, product code, history helper modules, other tests and protected Git refs are outside this change.

## Acceptance conditions J01–J08

|ID|Change target|Acceptance condition|
|---|---|---|
|J01|`tests/test_liss_0607_history_boundary_red.py`|Correct only the 1 line in H3 that builds `actual` as `set(valid)`. Positive controls for the old and R1 layouts succeed, and the 3 cases of extra, missing old required and missing R1 required are each rejected at the call with abnormal input. Keep the 5 node IDs, assertions and exception conditions.|
|J02|`tests/test_liss_0593_guard_composition_red.py`|G05 matches the live 0591 helper strictly by generation. The published version is the old SHA `d881d729…`; the current version is `143b0800…`, pinned as the review subject. Only after verifying the current version, compare the published Git bytes with the old SHA, and also match that the real entry point `prior_inventory_reader` returns the corresponding fixed 0596 bytes. Keep the 0593, 0595 and 0596 generators and existing fixed comparisons. Do not accept another path, appended text, altered newlines or the old wrong candidate.|
|J03|Same|Copy preparation for G02, G04, G05 and G07 builds the old generation the test specifies from fixed inputs. At the `g_stage` / `g_proposed_helper` stage, take the inputs of the old generator from Git blobs of the same generation and place explicit dependencies only when needed. Keep the parser-only / pre / post distinction, exact presence of real files, individual absence and modification, real consumers and diagnostics. Synthetic list patches are limited to list negative cases and are removed before running the real Git list and real consumers.|
|J04|`tests/test_liss_0606_legacy_retirement.py`|Keep the original 754→756→758 set comparisons of R3. Current R1 matches both the real Git list and real files at 761: the 758 plus the 3 fixed R1 added paths. Match the clue selecting old or R1 layout independently against the real files, and verify the old list even without R1 additions in the published version and old rehearsal. Reject extras, missing old required, and absence or replacement of each of the new 3 paths, and have the real history-list entry point return the same old set.|
|J05|Same|Keep C01's `PATH_READERS`, `READER_INPUTS`, `DYNAMIC_INPUTS` and `DYNAMIC_TARGETS`. For changes to the 0591 helper and the 0593 test containing G05, independently assemble an expected candidate by applying the reviewed limited delta to the fixed published bytes, and pass to the old read only on an exact match. Apply the original fixed values and negative cases to the old path too. Reject incomplete deltas, other paths and unapproved input additions.|
|J06|Same|Run C01's dynamic audit on the real candidate in an isolated child process. Keep old-name blocking, the IDs and count of executed children, capture of every dynamic import site, and fixed comparison of resolution targets. If line shifts are unavoidable, state the correspondence from fixed old input and reviewed delta, match the runtime file and line, then compare in old coordinates. Reject new, unexecuted, unresolved, old-name-resolving or changed targets. Do not update expected values from runtime observation.|
|J07|`tests/test_liss_0606_history.py`|Keep `protected_parent`'s fixed R5→R7 14 paths, O09, fixed B and the real Git checks of parent and copy. Verify the test delta between the current candidate and published version, the existing 6 changed paths, the 3 existing tests of this change and the 3 added paths, each by set and bytes. Do not put R1-only modules into the R5/R7 reproduction; for inputs among the 6 delta paths needed by the old copy, use fixed bytes of published Git. Re-measure the delta from the selected old parent on the real copy, and reject unknown paths, added old names, absence, modification and another root.|
|J08|Same|Keep the original absence rehearsals of 8 individual plus 1 all-at-once, the R7 baseline comparison, the R8 declaration and parent/index/worktree matching, and complete execution of old-name revival and child tests. Keep corrections needed for loading the old rehearsal within existing fixtures, and match original history coordinates and staged content independently. If a past test fails, report child ID and stop point without loosening expected values or selection.|

The existing 6 changed paths of J07 are `liss_0591_guard_support.py`, `liss_0593_guard_support.py`, `liss_0596_guard_support.py`, `liss_0605_history.py`, `test_liss_0583_guard_migration_red.py` and `test_liss_0588_closed_consumers_red.py`. The 3 existing test paths of this change are the G05, C01 and protected-parent files. The H3 test is one of the 3 added paths. For the 0583 and 0588 tests and the 0605 helper that the old R5 `protected_parent` currently rejects, confirmed there is no difference in those 3 files between R5 and the published version. Simply widening the current allowed set of the existing parent would mix those 3 files into the past parent, so J07 selects fixed inputs.

### Independent fixed grounds

Published version `f10f9dfd719b39cb3eca34fbb1e4c80f413ff488`, R5 `1ccb75fd049f0e7223349fa3bd2b3876132b1297`, R7 `e1aa873c5aa75874279e04254ffe3ef14ea57ba5`, R8 rehearsal `72475fac3b5f8eba0d693e97213717cab942995a`. The current list is equivalent to `git ls-files --cached --others --exclude-standard -- tests`; the published version to `git ls-tree -r --name-only <sha> tests`. All 758 published paths are also present currently, and the only current additions are `tests/liss_0607_history.py`, `tests/test_liss_0607_history_boundary_red.py` and `tests/test_liss_0607_local_iteration_red.py`.

The SHA-256 of the 4 files to be edited is pinned as of design time. Expected bytes after correction are reviewed in Phase 1. Expected values are not taken from the candidate itself.

```text
aeb76361467c7946aa30ab8a2975e01ce10e04bd6c028b7244fa88fe114eeac2  tests/test_liss_0607_history_boundary_red.py
93b1abe2d400608c1d150942c61d47bf0ec336295e22ed64bde36987c583d6ad  tests/test_liss_0593_guard_composition_red.py
716f4aca542bc626d6a5b488ee744330b986495978460b6498b811d8f04e15f1  tests/test_liss_0606_legacy_retirement.py
c30b79a01a9133e042fc757fba05b1cf6ce057bb9bb2f965e462dc035d0869b5  tests/test_liss_0606_history.py
```

The current value of the 0591 helper is `143b08007bf1f87bdcfff75b12b8e76db9ba5d41cd10b5abd636655dbf36df92`; the published version is `d881d729c87e980fe67ee312330604266b64780ddeecdfc5a93dcff141ece6e9`. Where inputs including existing tests produce mutually referring fixed values, do not regenerate one current hash from the other; inspect a limited delta reconstructed independently from fixed Git.

## Verification and resume conditions

- Phase 1 edits only the 4 approved files and compares before and after correction on the same fixed candidate. Run the 5 H3 cases, live G05, the G02/G04/G05/G07 copies, R3 and C01, and the child selection of the protected parent separately. Distinguish failures resolved by test correction, expected rejections of abnormal controls, and unresolved implementation failures.
- The next all-blocking runs, with the same candidate frozen, the CI-equivalent repository checks, `python3 -m pytest tests/ -q`, `python3 tests/spec_verification/run_all.py` and distribution verification. Record the 23 R1 feature acceptance cases and adjacent regression separately. Confirm zero exclusions, the set of child IDs, the execution environment, and the candidate's SHA and delta. After the final commit, rerun on that actual SHA.
- Phase 0 verification is Git list, fixed bytes and AST reads on the working branch plus document checks. The preceding focused 84/87, inherited 10/10 and specification 161/161 are [existing results](2026-12-24-liss-0607-history-phase2-blockers.md). This design did not edit or run tests or product.

## Review and decision request

- The current phase is the Phase 0 supplementary design. The request is **Phase 0 acceptance of J01–J08**. The approved scope is investigation and design of the 4 files. No implementation permission. Editing and running tests is a separate decision in the following Phase 1, and review and acceptance after correction are also required.
- Review is `same_context`, implementation is `host`. No model designation, large-change override, batch or AI delegation applies. Rechecked the design that pins comparison sources in Git and retains test selection and observation in both current and old rehearsals. Conditions preventing R1 from mixing into old rehearsals and short-circuiting of the current G05/C01 audits are stated in J05–J08. Child tests may still fail further inside after correction. If it cannot be resolved within the 4 paths, record the grounds and re-present.
- The working branch is `codex/wp-0177-experiment-releases`, HEAD `f10f9dfd`. Changes are limited to this supplementary specification, LISS-0607, WP-0177, the work trace and reused process records. The earlier uncommitted implementation can be restored from the [Phase 2 record](2026-12-24-liss-0607-history-phase2-blockers.md).

## Phase 0 acceptance and Phase 1 execution request

The human approved Phase 0 acceptance of J01–J08. At record time the working branch is `codex/wp-0177-experiment-releases`, HEAD `f10f9dfd`. Reconfirmed the pre-correction SHA-256 of the 4 files above; the body of the supplementary specification is unchanged.

- The next decision requested is **approval to execute Phase 1 Red**. The subject is correcting the 4 test files in the table above and running the relevant cases and adjacent regression with that candidate frozen.
- Record positive controls for the old version and R1, abnormal controls for absence, addition and modification, and the actual child test IDs and stop points separately. Corrected tests are reviewed with their delta and SHA-256, and acceptance is requested.
- Implementation changes to product code and existing history helper modules are a separate decision, not included in Phase 1 execution.
