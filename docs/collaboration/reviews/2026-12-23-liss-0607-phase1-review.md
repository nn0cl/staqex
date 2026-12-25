# LISS-0607 Phase 1 Red Test Review

2026-12-23. Verdict: corrections required, acceptance withheld. Feature Path. The human approved performing the review. The effective route is same_context, which is less independent than a separate context. No large_change override is set.

Compared the six items of the [R1 acceptance specification](../../specs/staqex-r1-reproducible-local-iteration.md), the [tests](../../../tests/test_liss_0607_local_iteration_red.py), the [execution record](2026-12-23-liss-0607-phase1-red.md), the [Host entry point](../../../compiler/staqex/host.py) and the [existing iteration](../../../compiler/staqex/workflow.py).

## Findings before acceptance

|Finding|Observed gap|Correction approach|
|---|---|---|
|R1 Feedback and stopping (conditions 2 and 4)|The normal path checks that angles follow measured values, but there is no control that changes only the result from the same starting state. The limit check looks only at the return value and misses useless updates or hidden extra submissions|Replace the accepted observation and confirm the next point moves in both directions. Observe comparison, update and actual submissions; confirm no next point is computed on the last iteration and no new trial starts when the budget is one shot short|
|R2 Observation and execution matching (condition 4)|Negative cases match on a broad error message and there is no control passing valid input through the same route. Execution ID mismatch and reordering of multiple observations are untested|Make the normal and reordered cases succeed on the same route, and match missing, duplicate, inconsistent, execution ID mismatch and non-terminal cases by individual diagnostic and target ID. Confirm the injection point was actually reached|
|R3 Resume and reproducibility (conditions 3 and 5)|Only interruption after 3 completed points is covered. Resume checks only the call count, so running the same number of wrong shots goes undetected. Corruption and seed mismatch alone do not catch other condition changes|Interrupt while the next point is unconfirmed. Compare the angle and seed records per trial ID and shot number before and after resume, and detect resubmission and double counting of completed points. Also control for mismatched or corrupted source, plan and observation ID|
|R4 Measurement traceability and implementation constraints (conditions 1 and 3)|The normal test fixes one job per shot and unique job IDs. The current submit_source recompiles on every call, so up to 159,744 shots require as many compilations. The specification requires measured shots but does not fix the number of issued jobs. The logs also cannot match the submitted angle or seed of each shot|Trace measured value, binding, seed and trial ID on the real Host. Make the check able to match origin for both single and batched execution, while keeping the typed same-source execution Red and the literal success control|

Reproduction from a distribution (condition 6) stays as the existing release criterion. It targets the installed entry point and bundled experiment; this Red result does not decide release readiness. Corrections are confined to the one existing Red test file; if pinning an SDK or data type absent from the specification becomes necessary, return to review.

## Rerun

Uncommitted candidate on baseline f10f9dfd. SHA-256 82928bca6d4219f36a73cf5ff8631a06d4d71370413d556c10ec3f457183b758 matches the execution record. Ran the same five files with Python 3.12.6 and confirmed 37 cases in JUnit. 20 existing passed, 2 new passed, the same 2 failed on typed parameter execution, the same 13 stopped on the missing entry point. No collection errors or skips. All-blocking is outside this review. No test or product files changed.

Next is the human approval for correcting, rerunning and re-reviewing the tests for R1–R4. It is independent of the approval for R2 IBM support.
