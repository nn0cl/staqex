# LISS-0607 Phase 0 Supplementary Design for Consistency with History Checks

2026-12-23. Supplementary design on the Feature Path. Inherits the [R1 acceptance specification](../../specs/staqex-r1-reproducible-local-iteration.md) and the [implementation record](2026-12-23-liss-0607-phase2-history-boundary.md). The baseline is the published v0.2.0, f10f9dfd719b39cb3eca34fbb1e4c80f413ff488. The feature candidate is uncommitted.

## Impact confirmed by measurement

macOS arm64, Python 3.12.6. Collected all 4,115 cases and matched 44 JUnit groups. 3,818 passed, 155 failed, 142 setup errors. No gaps or duplicates. All 23 R1 acceptance cases passed. The first stop reasons are below; one early stop spreads to several cases.

|Stop reason|Count|Cause|
|---|---:|---|
|Current product list|281|The LISS-0605 comparison rejects the 3 new R1 files as extra paths|
|Shared context|8|Fixed AST and bytes and the 0583 copy detect the change|
|Current test list|6|Rejects the state where a new R1 test was added to the historical list|
|Fixed execution line|1|LISS-0588 C06 judges the line shift at the 2 places actually passed through as a failure|
|C01 child process|1|The child pytest inside the old-name audit failed. Rematch all child IDs and observations after the repair above|

On an isolated copy, restored the shared EvaluatorContext to baseline bytes and added a protocol with the Host input to the execution module only. The 4 literal and typed binding cases passed. 7 of the 8 selected checks around the shared context passed. The remaining 1 rejected the fixed SHA of the execution module. Applying this to the working branch comes after acceptance of the supplementary specification.

## Correction plan

1. **Narrow the execution-side change.** Return the existing shared context to be identical to v0.2.0. Confine the Host input type needed for angle binding to the execution module. The R1 product delta subject to history comparison is the 3 changes to Host, workflow and execution module and the 3 new R1 files.
2. **Handle the projection from current to past in one place.** Before calling the latest history check, confirm the target root. Strictly match the set of R1 delta additions and changes, and verify each current file against the fixed bytes of the accepted candidate. Take past inputs from v0.2.0 Git objects and match them against fixed baseline bytes. Project only the in-memory list used for old comparisons; current startup and distribution get current code. Keep the R8 verdicts on absence of old names and history reads from the fixed B.
3. **Distinguish past, full copy and partial copy.** Confirm a complete baseline or complete R1 state with real evidence. Do not treat a root holding only part of R1 as the baseline. Partial copies follow the caller's explicit list and do not unconditionally refer to the original root. The test inventory explicitly registers only the 1 fixed R1 test and, if new dedicated helpers or negative tests are created, each of their paths.
4. **Identify execution sites by meaning.** Keep the path measured in C06, and match the calls for single binding, tuple binding and Dirac by function, target expression and captured arguments. Strengthen the check with a control removing one of the 2 sites and a control adding an unrelated call. Keep the old measured values and scalar assertions.

## Change candidates and acceptance

|Kind|Candidates|
|---|---|
|Product connection scope|compiler/staqex/runtime/evaluation/context.py and execution.py. Angle, measurement, iteration and storage specifications are unchanged|
|History helpers to reuse|tests/liss_0605_history.py, tests/liss_0596_guard_support.py, tests/liss_0593_guard_support.py. If a dedicated fixed-projection module is created, the single file tests/liss_0607_history.py|
|Callers with direct comparison|Limited to the relevant comparisons in tests/test_liss_0583_guard_migration_red.py and tests/test_liss_0588_closed_consumers_red.py. Check whether 0584, 0585 and 0606 pass unchanged; if not, present individual grounds|
|Negative cases for the correction|One dedicated test as a candidate. Detects extra, missing or changed R1 additions, modification of pinned prior code, another root, mistaken execution site and revival of retired names|

Do not replace existing hashes or fixed history references with live files. Confirm existing failure controls reach their intended points. New or changed test conditions, target paths and fixed values are settled before correction starts. After correction, match the original 23 R1 acceptance cases, the previous 297 failures and setup errors, the child IDs and observations of the old-name audit, all-blocking, specification and distribution. Run checks separately on baseline and current, and record the applied history projection. LISS-0515 confirmation of IBM devices and remaining quota is a separate track.

Next are acceptance of the supplementary specification and the decision on the scope of running correction tests for the 2 product files and history checks. Existing tests and the product candidate were not edited in this design work.

## 2026-12-23 Acceptance of the supplementary specification and next execution scope

The human accepted the Phase 0 supplementary specification above. Matched the baseline v0.2.0 commit and the SHA-256 of the R1 acceptance test. The next Phase 1 Red covers the records of the following tests and their results.

|Change candidate|What is judged|
|---|---|
|New tests/test_liss_0607_history_boundary_red.py|Normal controls for complete old layout, current R1 and full copy. Abnormal controls for partial absence, extra path, altered target bytes, wrong root and revival of retired names. Matches history projection and current execution independently.|
|The relevant fixed comparison in tests/test_liss_0583_guard_migration_red.py|Pins the bytes of the baseline execution module and verifies with the new current path separated from reads for old comparison.|
|C06 in tests/test_liss_0588_closed_consumers_red.py|Matches the actual single binding, tuple binding and Dirac calls by meaning and arguments, and detects absence of one side and unrelated calls. Keeps the expected operation results and scalar values.|

The candidate tests pin the immutable baseline and the files that must not change. The settled bytes of current R1 are matched when the Green candidate including the 2 execution-side corrections comes up for review. The original 23 R1 acceptance cases and representative existing checks run as controls; places that do not reach their intended verdict because they await implementation are reported separately. Next is approval to write and run the tests above.
