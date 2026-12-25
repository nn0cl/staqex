# LISS-0607 History-Check Correction Phase 1 Red

2026-12-23. Feature Path. The human's "then continue" (「では続けて」) was treated as the instruction to write and run the next phase listed in the [accepted supplementary specification](2026-12-23-liss-0607-history-phase0.md). Baseline f10f9dfd, macOS arm64, Python 3.12.6. Product implementation and the project rule proposal were not edited in this work.

|Subject|What is checked|Result|
|---|---|---|
|test_liss_0607_history_boundary_red.py|v0.2.0 Git copy, current R1, copy with an explicit source. Sets and bytes of past-facing results, no change to current files, wrong source, extra, missing, altered and revived old names|9 await helper implementation. They pass preparation of old evidence, candidate and omissions, and stop before the intended verdict|
|test_liss_0583_guard_migration_red.py|Keeps the fixed SHA-256 of the old execution module and requests an old-generation read for that path only. Keeps the fixed comparisons of other adjacent files and Context|15 passed, 1 helper not implemented, 1 failure because the shared Context is still the current candidate|
|test_liss_0588_closed_consumers_red.py|Matches the actual single binding, tuple binding and Dirac by identity of the loaded implementation file and AST arguments. Rejects replacing an omission with an unrelated call. Keeps the operation result and scalar checks|5 passed|
|Original R1 acceptance tests|Keeps the previously accepted SHA and behaviour of the 23 cases|23 passed|

54 cases in total, 43 passed, 11 failed, no collection errors or skips. Ran the 4 files with python3.12 -m pytest -q --tb=short, then reran 0583 and 0588 individually on the final diff. Matched results by the same IDs. Of the 11 failures, 10 are the unimplemented helper and 1 is the difference in the fixed Context comparison. The rejection by the abnormal controls itself is unverified. Test review checks the helper entry points, diagnostic shapes, origin of copies and retained old checks. Rerunning all-blocking belongs to Green verification.

## Target SHA-256

    254fa33aa8c200ce68c482f36f92aa9bbe43210f7cc65c2b95c4f45039a3193d  tests/test_liss_0607_history_boundary_red.py
    aac2ba492e5654cfb91b79ac7e50a9b912833c32c27c53053c6d2d03f3300226  tests/test_liss_0583_guard_migration_red.py
    8349bde95ce8feb7af3bec32c74086a886238dc536ec4b253ca0fc751512c79b  tests/test_liss_0588_closed_consumers_red.py
    3505426a9f3743673dfc48be972a9e7cf2652afc3aee08ace5a3b5396112ab3a  tests/test_liss_0607_local_iteration_red.py
