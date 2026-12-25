# LISS-0607 Additional Correction Phase 1 Execution Record (4 test files)

2026-12-24. Phase 1 execution based on the [J01–J08 supplementary specification](2026-12-24-liss-0607-history-four-test-phase0.md). Codex (GPT-6 Luna, GPT-6.2 Sol) started the work and, after it stopped on a usage limit, Claude Sonnet 5.6 took over. Review mode is same_context. Status is **accepted** (below).

## Subject and fixed values

Branch `codex/wp-0177-experiment-releases`, HEAD `f10f9dfd719b39cb3eca34fbb1e4c80f413ff488`, uncommitted candidate. macOS arm64, Python 3.12.6.

```text
9d7605dc822524f7a32f7135ca1433d39d3999fe3af12a755bf7de1f165fbdbe  tests/test_liss_0607_history_boundary_red.py
a6e6ae5c193a1dae77335be9ff120be8862d062390a2696aced1d868625380d2  tests/test_liss_0593_guard_composition_red.py
c24cee9b8e03421458400c1534b406f63cddddc9ee9c61386c1d5a1f76b5cf70  tests/test_liss_0606_legacy_retirement.py
e0d9bf76f96431c622f8e9a82f3c42f79f56145e3620f36d081a17f444cb9a5e  tests/test_liss_0606_history.py
```

## Result

Ran the 4 files above and `tests/test_liss_0607_local_iteration_red.py` together: 581 passed, 0 failed, 0 errors (1 hour 22 minutes). Because the implementation already exists, no Red remains at this point.

## Corrections after the handover

|Subject|Where it stopped|Correction|
|---|---|---|
|0593 G01, R6-A06|The pre-handover correction left the fixed prefix match inconsistent|Updated to an exact match including the added lines under review. Fixed SHA and negative cases are kept|
|0593 G03 (2 cases)|The staged copy lacked the R1 history helper and its dependency file|Placed the 2 files in the G03 copy only. Failed before the correction too|
|0606 R6-I07|Compared with the old version without undoing the 0591 R1 delta|Undo the fixed delta, then compare. Failed before the correction too|
|0606 C01|The additional 0593 delta was not registered|Appended the same delta to `R1_READER_EDITS`|
|0606 protected parent|The old copy preparation rejected 3 paths changed in R1|In a working tree with R1, use published bytes as the old copy's input. A copy without R1 takes the original route|

## Point needing an acceptance decision

J07 verifies the test delta between current and published versions "by each set and bytes". Because `tests/test_liss_0606_history.py` cannot pin its own SHA, only set membership is checked for this file, and its bytes are pinned by the SHA in this record. Whether to accept this treatment as within J07 is a human decision.

## Not done / remaining checks

- No dedicated negative test for `released_rehearsal_inputs` was added.
- Fixed values of 3 helpers (0593, 0596, 0605) were taken from the current candidate bytes. The delta needs to be checked in review.
- All-blocking (CI-equivalent checks, `pytest tests/`, `spec_verification`, distribution verification) has not been run.

## Acceptance and approval of all-blocking verification

2026-12-24. The human approved the additional correction Phase 1 with "accept and go to full verification" (「受け入れて全検証へ」), including J07's self-reference treatment (bytes of `tests/test_liss_0606_history.py` are pinned by the SHA in this record). Next is all-blocking verification of the frozen candidate. Commit and delivery are outside the approval.
