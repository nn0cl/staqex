# LISS-0607 Phase 1 Red R1–R4 Corrections and Re-review

2026-12-23. Feature Path. The human approved correcting one test file, rerunning and re-reviewing for the [four review findings](2026-12-23-liss-0607-phase1-review.md). The effective route is the same context, which is less independent than a separate context. Uncommitted candidate on baseline f10f9dfd. Product implementation needs a separate approval.

|Finding|Correction and reconfirmation|
|---|---|
|R1 Feedback and stopping|From observations 0 and 1 at the same initial angle, check next points in opposite directions. On the final iteration, and with a budget one shot short of the next trial, check shot records and next-point notifications.|
|R2 Observation and execution matching|Added a control accepting forward and reversed observation order on the same route. For missing, duplicate, contradictory, execution ID mismatch, failed and non-terminal cases, check the diagnostic and observation and execution IDs, and that no next point is reached.|
|R3 Resume and reproducibility|Interrupt right after measurement of the 4th trial and before it is committed. Compare with a continuous run to detect resubmission of the 3 completed points, differing seeds for logical shots, and double counting in history or budget. Corruption and mismatched seed, source, plan or observation ID are rejected before submission.|
|R4 Measurement traceability|Compare real-Host shot records by trial ID and shot number. Do not fix the number of shots per job. The comparison function was checked independently: it accepts reordering within one job and rejects missing, duplicate, value and angle differences.|

## Rerun and judgement

Compared the [acceptance specification](../../specs/staqex-r1-reproducible-local-iteration.md), the [corrected tests](../../../tests/test_liss_0607_local_iteration_red.py), the [first execution record](2026-12-23-liss-0607-phase1-red.md), the current Host and the iteration contract. Ran the same five files as before with Python 3.12.6 and JUnit. 43 collected, 22 passed (20 existing, 2 real-Host controls), 21 failed, no collection errors or skips. 2 fail as before on typed binding with the real Host. 19 stop because the new iteration entry point is not implemented and do not reach the behaviour under test. Reordering and negative-case results are not counted as successes. Compilation of the changed source and the shot comparison control passed separately. All-blocking and execution from a distribution come after Green.

Recommend accepting the corrections for the four findings. The shot observation, next-point observation, pre-commit interruption hooks and diagnostic shapes used by the tests are verification boundaries chosen in this correction. Green must also confirm that shot observations are emitted from a position that passed through real Host measurement. Next is human acceptance of the corrected Red. Implementation approval after that is separate.
    3505426a9f3743673dfc48be972a9e7cf2652afc3aee08ace5a3b5396112ab3a  tests/test_liss_0607_local_iteration_red.py

## Human acceptance

2026-12-23. The human approved the review of the R1–R4 corrected tests. Confirmed the SHA-256 above matches the test file. The 43-case execution record carries over (22 passed, 2 Red on typed binding, 19 stopped early on the missing iteration entry point). Phase 2 implementation is approved separately.
