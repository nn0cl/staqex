# LISS-0607 History-Check Correction Phase 1 Red H1–H4 Re-review

2026-12-23. The human approved correcting, rerunning and re-reviewing the 2 test files for [findings H1–H4](2026-12-23-liss-0607-history-phase1-review.md). Feature Path. host / same_context. Less independent than a separate context. Baseline f10f9dfd, macOS arm64, Python 3.12.6.

|Finding|Correction and re-review result|
|---|---|
|H1 Copy evidence|Expected list and bytes of the published version are obtained independently from fixed Git. Copies compare correct source, no source and another-generation source under the same conditions. The control modifying both source and copy to identical bytes first requires a normal projection. Awaits helper implementation.|
|H2 Direct read|A single read of the execution module matches published, current and copy against fixed blobs. Modification, absence and wrong source are judged down to reason and target path. Awaits helper implementation. Keeps the existing 0583 fixed comparison and test SHA.|
|H3 Per-generation test list|Checks through the real existing list entry point using only the fixed published list and the 3 R1 added paths. Extra, missing prior test and missing R1 test are tried only after the positive control with current R1 passes. Only the published version succeeds; current R1 and later negative cases stop early. Reads of the 2 changed tests must return the fixed digests of the old 0591 manifest. Confirmed on an isolated copy that the canonical read of the published version matches both digests.|
|H4 Execution site|Obtains call positions from the AST inside functions of the loaded implementation and matches file, dynamic line and expression of the actual record. Rejects both a control passing an unrelated expression at the correct position and a control placing the same expression in another function. Keeps the existing measured values and scalars. All 5 cases of 0588 passed.|

## Rerun

Reran the same 4 test files as before. Of 70 cases in JUnit, 44 passed and 26 failed, no collection errors or skips. Breakdown: 19 early stops from the unimplemented helper, 4 where the current check rejects the R1 list (3 of which stop at the positive control and do not reach the negative verdict), 2 failed old-bytes matches of changed tests, 1 failure in the fixed comparison of the shared Context. The original 23 R1 acceptance cases passed. All-blocking belongs to later Green verification. Evidence is focused.xml in the directory indicated by /tmp/liss0607-h1-h4-dir.

Recommend accepting the H1–H4 corrections. Reconfirm up to the intended rejection after implementing the helper in Green. Besides source and copy being in the same state, matching against the pinned current bytes is required. No changes to implementation, history helpers or rule proposals. Next is human acceptance of the corrected Red.

## SHA-256

    aeb76361467c7946aa30ab8a2975e01ce10e04bd6c028b7244fa88fe114eeac2  tests/test_liss_0607_history_boundary_red.py
    ea63569ec55d15c87953cc5ba7bed7527121c1d397d79d18c486870b8f6f4d9c  tests/test_liss_0588_closed_consumers_red.py
    aac2ba492e5654cfb91b79ac7e50a9b912833c32c27c53053c6d2d03f3300226  tests/test_liss_0583_guard_migration_red.py
    3505426a9f3743673dfc48be972a9e7cf2652afc3aee08ace5a3b5396112ab3a  tests/test_liss_0607_local_iteration_red.py

## 2026-12-23 Human acceptance

The human accepted the review of the H1–H4 corrected tests of the history-check correction Phase 1 Red. SHA-256 of the 4 tests above matched the files. The 70-case results and the 26 failures remaining in history helpers, list check and fixed comparison carry over. Next is approval of Phase 2 implementation and verification within the scope of the supplementary specification. The accepted tests are the baseline; if further changes beyond helper implementation and product connection become necessary, the grounds will be presented.
