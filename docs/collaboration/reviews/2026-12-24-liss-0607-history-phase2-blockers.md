# LISS-0607 History-Check Correction Phase 2 Progress and Remaining Conditions

2026-12-24. The human approved implementation of the [history correction Phase 2](2026-12-23-liss-0607-history-phase0.md) and all-blocking verification. Baseline v0.2.0 / f10f9dfd, macOS arm64, Python 3.12.6. Subject is the uncommitted candidate. SHA-256 of the [4 accepted tests](2026-12-23-liss-0607-history-phase1-h1-h4-review.md) is preserved.

## Implementation and responsibilities

The shared EvaluatorContext is returned to the same bytes as the baseline, and angle binding uses an input protocol inside the execution module. The signature of the existing execution entry point is kept. Iteration, measurement and storage responsibilities stay in the earlier R1 modules. History matching is handled on the test side.

The [new helper](../../../tests/liss_0607_history.py) verifies current R1 additions and changes against fixed bytes and supplies published Git objects to old comparisons only. Copies are verified against both the explicit source and the fixed content. The existing single read for partial copies is limited to a known partial layout where the inspected file matches approved current bytes and the R1 layout of the execution source is also verified. Product startup and distribution use current files. The new helper is 163 physical lines.

Connected to 4 existing history helpers. The LISS-0591 list entry point was not in the candidate list of the supplementary specification, but accepted H3 designates that real entry point, so a projection of the 3 explicit R1 added paths was connected before the existing whole comparison. Fixed hashes and old history reads are kept.

## Changes blocking whole Green

|Subject|Reproduced failure|Proposed change scope|
|---|---|---|
|tests/test_liss_0607_history_boundary_red.py|H3's `actual = valid` makes the positive control and negative case the same set, so 3 negative cases stop at the positive control. Changing it to `actual = set(valid)` on an isolated copy made all 5 list cases succeed.|Only the 1 target line. Keep the existing normal and abnormal verdicts as they are.|
|tests/test_liss_0593_guard_composition_red.py|G05 compares the changed live file directly with the old R8 SHA and rejects it.|Verify the current candidate and the fixed R8 comparison in stages. Match the R1 delta first, then compare the old SHA, without overwriting fixed values. Also reconfirm that the staged copy holds all dependency files of the history layer.|
|tests/test_liss_0606_legacy_retirement.py|The R3 old list rejects the 3 R1 added paths. C01 stops on the fixed digest of the old read module.|Strictly match the 3 current additions and the old list together. Re-inventory the current audit targets and verify the new path while pinning old-generation reads, child IDs and observation targets.|
|tests/test_liss_0606_history.py|The copy of the protected parent rejects, at preparation, 3 paths outside the allowed set: the 0583 and 0588 tests and the 0605 helper changed in R1.|Distinguish the existing R5/R7 parents from R1 and enumerate the additional inputs and fixed content. Keep the original deletion rehearsal, rejection when an old name is restored, fixed B and inherited child IDs.|

The scope for changing accepted test bodies is re-presented as the 4 files above. If new problems are found after the LISS-0593 and LISS-0606 copies reach other fixed conditions, the result and required scope will be recorded. No exclusion of existing tests, no building expected values from current files, and no short-circuiting of the old-name audit.

## Verification evidence

The previous whole run collected JUnit for 4,140 cases: 4,017 passed, 51 failed, 72 setup errors. The helper implementation was updated during the run, so it is treated as diagnostic material only. It is not used as all-blocking pass evidence for the current candidate. Sanity 14/14 on the previous isolated candidate, specification 161/161 on the current candidate, document and test lifecycle checks passed. Git diff check passed.

In representative checks of the current candidate, the LISS-0593 pure dependency closure check passed. G05, LISS-0606 R3 and C01 reproduce. The LISS-0606 protected-parent preparation also reproduces in 1 representative case. Accepted tests and existing protection tests are unchanged on the working branch. Local evidence is at the location referenced by /tmp/liss0607-continue-dir.

In focused checks of the current candidate, 84 of 87 passed, including the 23 R1 feature acceptance cases and regression checks of 0583, 0588 and the old execution interface. All 3 failures are due to the shared set in H3. The list check corrected by only 1 line on an isolated copy passed 5/5. A separate run of inherited checks passed 10/10, including LISS-0591 B06, LISS-0593 F10 and the 8 copy layouts of B03/B07.

## Decision request and resume conditions

- Currently Phase 2 of the history-check correction on the Feature Path. The approved scope is connecting history helpers, limited product code corrections and all-blocking verification including existing checks.
- The decision requested now is the additional correction scope covering the 4 test files in the table above and the start of a Phase 0 supplementary design. Editing test bodies and product implementation are not included in this decision. Acceptance of the specification and approval to run tests are recorded separately.
- The working branch is `codex/wp-0177-experiment-releases`. Product candidates are `host.py`, `workflow.py`, `runtime/evaluation/execution.py` and the 3 new iteration, measurement and storage modules. History helpers and root connections are `tests/liss_0607_history.py`, `tests/liss_0605_history.py`, `tests/liss_0596_guard_support.py`, `tests/liss_0593_guard_support.py`, `tests/liss_0591_guard_support.py`. The implementation is not committed.
- Review mode is `same_context`, implementation mode is `host`. No large-change override or model is configured. This diagnosis is not used as a substitute for Phase 3 review.
