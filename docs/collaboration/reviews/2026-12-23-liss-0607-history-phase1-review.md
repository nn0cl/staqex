# LISS-0607 History-Check Correction Phase 1 Red Test Review

2026-12-23. Feature Path. Verdict: corrections required, acceptance withheld. The human approved performing the review. The effective route is same_context. It is less independent than a separate context, and no large-change override is set.

Checked the [supplementary specification](2026-12-23-liss-0607-history-phase0.md), the [execution record](2026-12-23-liss-0607-history-phase1-red.md), the 3 tests, the original R1 acceptance test, and liss_0591_guard_support.py and liss_0605_history.py, which handle the historical path sets.

|Finding|Defect and evidence|Correction approach|
|---|---|---|
|H1 Identity of old version and copy|In the old-version comparison, the dictionary passed to the projection is the same object as the expected value. An implementation that mutates and returns the dictionary would still compare equal. There are normal and different-source controls for copies, but the case with no source given is not checked.|Build the expected value from fixed Git objects or an independent read. Compare no source, another source and the correct source on the same copy. Modifying both a source containing R1 and the copy identically must not be allowed just because they match.|
|H2 Single-file history read|0583 calls historical_bytes directly. The test can pass even if the candidate bytes are returned as fixed old bytes without authentication. Rejection of current modification acts only on project_files.|Pass the old version and canonical R1 through the real historical_bytes path, and match modification of changed files, another root and absence down to target path and diagnostic. Keep the fixed execution-module SHA and other adjacent comparisons.|
|H3 Per-generation test list|There were 6 test-list rejections in the whole-suite check, but this new Red covers only the product list. Excluding new R1 tests by a broad prefix would not be detected.|Pass to the existing history test-list entry point a fixed old list, a current list containing only the reviewed additions, and lists with an extra new test and a missing existing one, as controls. Also confirm that the tests changed this time do not leak into the original history evidence.|
|H4 Actual call sites|C06 uses only the file path and identity of the expression. In review, synthetic records with the unrelated line number 1 on the correct file and expression were all accepted. For example, another function in the same file passing the same expression would hide a mistaken owner.|Match the runtime call frame against the corresponding node of single binding, tuple binding and Dirac in the source, and add a control passing the same expression from another function or place. Keep the measured value 9 and scalar checks without introducing fixed line numbers.|

The correction candidates are tests/test_liss_0607_history_boundary_red.py and tests/test_liss_0588_closed_consumers_red.py. The existing 0583 assertions, the original R1 acceptance conditions and product code stay as they are. The lesson of matching every child ID, fixed bytes and target diagnostic applies to identity of old, current and copy and to reachability of negative cases.

## Re-verification

macOS arm64, Python 3.12.6. Working candidate on baseline f10f9dfd. SHA-256 of the 4 files matches the [execution record](2026-12-23-liss-0607-history-phase1-red.md). Ran the same 4 files with JUnit. 43 of 54 passed, 11 failed. 10 early stops from the unimplemented helper and 1 failure in the fixed comparison of the shared Context. The original 23 R1 acceptance cases passed. No collection errors or skips. All-blocking follows helper implementation. No test or product changes in this review.

Next is approval to correct the 2 test files for H1–H4, rerun and re-review. Changes to product implementation and history helpers are a separate decision.
