# LISS-0607 R1 Sweep and iteration of local quantum experiments

- Status: done (2026-12-26). R1 was merged into main with [PR #635](https://github.com/nn0cl/staqex/pull/635) (merge commit `531319fe`) after its three CI checks passed. The human approved the R1 acceptance specification on 2026-12-23, and on 2026-12-26 accepted the source-distribution reproduction for acceptance criterion 6 and retained `execution.py` without a split.
- Priority P0, initial and current size L. Implementation is Feature Path. The implementation branch was `codex/wp-0177-experiment-releases` (merged).
- Parent is [WP-0177](../work-plans/WP-0177-experiment-releases.md). Inherits the reviewed Host iteration contract of [LISS-0035](LISS-0035-hybrid-scientific-workflow.md). The LISS-0521 lifecycle is a related contract. R3 VQE depends on the measurement, iteration and reproduction records of this issue.
- The acceptance subject is the [R1 acceptance specification](../specs/staqex-r1-reproducible-local-iteration.md). Writing and running Phase 1 Red was approved on 2026-12-23. The result is in the [execution record](../collaboration/reviews/2026-12-23-liss-0607-phase1-red.md).

- The verdict of the [Phase 1 Red test review](../collaboration/reviews/2026-12-23-liss-0607-phase1-review.md) is acceptance withheld. Test correction, rerun and re-review for findings R1–R4 are next.

- 2026-12-23 The human approved correction, rerun and re-review of 1 test file for R1–R4. Completed the [correction and re-review](../collaboration/reviews/2026-12-23-liss-0607-phase1-r1-r4-review.md). The same day the human accepted the corrected Red.

2026-12-23. The human approved Phase 2 implementation and verification. [R1 implementation and history-check boundary](../collaboration/reviews/2026-12-23-liss-0607-phase2-history-boundary.md). Acceptance 23, adjacent 27 and specification 161 passed. Whole Green withheld because history checks are unresolved.

- [Phase 0 supplementary design of the history check](../collaboration/reviews/2026-12-23-liss-0607-history-phase0.md). All 4,115 cases tallied. Confirmed the narrow Host input boundary on an isolated copy.

## Post-Green responsibility-split review

2026-12-23. On the human's instruction, after R1 and the history-check corrections pass all-blocking, the Phase 3 review evaluates whether the scope of this change can be split. Apply the [previous split policy](../specs/top-ten-responsibility-split.md) and the [source quality standard](../collaboration/source-code-quality.md). With about 300 physical lines as a goal, places that become easier to read by separating responsibilities are candidates even at 300 lines or less. Responsibilities that are easier to understand read together stay together; when retained above the goal, record the measured line count and the reason.

- In the [Host local preparation](../../compiler/staqex/host.py), check whether the generic reuse of compiled source and the R1-specific naming of the terminal Z observation can be understood separately. At the [execution entry point](../../compiler/staqex/runtime/evaluation/execution.py), check that the angle-binding responsibility has not spread into existing execution-order control or the shared context.
- Keep the boundaries of [iteration](../../compiler/staqex/local_iteration.py), [shots and observation](../../compiler/staqex/local_iteration_sampling.py) and [storage and recovery](../../compiler/staqex/local_iteration_checkpoint.py), and evaluate whether further splitting reduces the places needed for understanding. Also check the input and output boundary R3 reuses. Keep history projection on the test side.
- With the Green point as the comparison baseline, inventory public and private imports and re-exports of old files and destinations, Host and example entry points, and read targets of history checks and copies. A split proposal shows implementation body line counts, consumers to change and dependency direction. Check observation IDs, the correspondence of random numbers and shots, stop reasons and resume compatibility of existing checkpoints.
- If splitting, compare execution results for the same input and seed, consumer imports and execution, R1 focused and adjacent regression, history checks and all-blocking against the Green point. If additional file moves or compatibility changes exceed the approved work scope, show the scope and impact as a separate decision. [Verification policy](../collaboration/verification-policy.md)

2026-12-23. [History-check correction Phase 1 Red execution record](../collaboration/reviews/2026-12-23-liss-0607-history-phase1-red.md). 43 of 54 passed, 10 early stops from the unimplemented helper, 1 fixed comparison failure of the shared Context.

2026-12-23. Performed the [history-check correction Phase 1 Red test review](../collaboration/reviews/2026-12-23-liss-0607-history-phase1-review.md). Acceptance withheld, awaiting approval of the H1–H4 correction of 2 test files.

2026-12-23. Performed the [history-check correction Red H1–H4 re-review](../collaboration/reviews/2026-12-23-liss-0607-history-phase1-h1-h4-review.md). Of 70 cases, 44 passed and 26 failed. The same day the human accepted the corrected Red.

2026-12-24. The human approved history helper implementation and all-blocking verification. Recorded the [history-check correction Phase 2 implementation, verification results and additional scope](../collaboration/reviews/2026-12-24-liss-0607-history-phase2-blockers.md). SHA-256 of the accepted tests matches. The whole Green verdict is made after the additional test correction.

2026-12-24. The human approved the additional correction scope of 4 test files and the start of the Phase 0 design. Wrote the [J01–J08 supplementary specification](../collaboration/reviews/2026-12-24-liss-0607-history-four-test-phase0.md). Size M, awaiting Phase 0 acceptance.

The human approved [Phase 0 acceptance of J01–J08](../collaboration/reviews/2026-12-24-liss-0607-history-four-test-phase0.md#phase-0-acceptance-and-phase-1-execution-request). Rematched the pre-correction SHA-256 of the 4 subject files. Next is approval to execute the additional correction Phase 1 Red.

2026-12-24. [Additional correction Phase 1 execution record](../collaboration/reviews/2026-12-24-liss-0607-history-four-test-phase1-red.md). 581 cases in 5 files passed. Awaiting acceptance including the treatment of J07 self-reference. All-blocking not run.

2026-12-25. The human approved Phase 3. [Responsibility-split evaluation and all-blocking result](../collaboration/reviews/2026-12-25-liss-0607-phase3-review.md). The split of `execution.py` records the reason for retention and a follow-up.

2026-12-25. Full blocking verification passed on the PR head `1a916397` (`tests/` 4,143/4,143, specification 161/161, the 13 repository-sanity steps); the results are recorded in PR #635. The merge commit has the same tree as that head.

2026-12-26. On the human's instruction, checked reproduction from the source distribution (not an installed package). The repository has no packaging metadata, so `git archive` of main `844fc0df` was unpacked into a new directory and run on local macOS arm64 with Python 3.12, in a new virtual environment with only pip, following the [example README](../../examples/host/local_iteration/README.md).

- Seeds 17, 41 and 103 converged, and each output was byte-identical to a run from the repository working tree.
- For each seed, stopping after 3 trials and resuming from the checkpoint gave output byte-identical to the uninterrupted run.
- Resuming with a different seed was rejected (`checkpoint_mismatch:seed`), as was a truncated checkpoint (`checkpoint_corrupt`).
- cos of the final angle was 0.5556, 0.4714 and 0.5556 for seeds 17, 41 and 103, within 0.12 of the target 0.5.
- In the unpacked tree, `tests/test_liss_0607_local_iteration_red.py` passed 23/23 (system Python 3.12 with pytest, not the clean virtual environment).

Not checked: the archive downloaded from GitHub, another OS, reproduction by a third party, and package installation. An installable package would need its own Issue.

2026-12-26. Human decisions that close this Issue:

- Acceptance criterion 6 is treated as met by the source-distribution reproduction above. The limits of that check remain: one macOS machine, no package installation, no third party.
- `execution.py` (494 lines) is retained without a split and without a follow-up Issue. This settles the follow-up in the [Phase 3 review](../collaboration/reviews/2026-12-25-liss-0607-phase3-review.md).

Closing this Issue is not a release judgement for R1.

2026-12-26. Process review: two deviations found. The human agreed to record them as a [process lesson](../collaboration/process-lessons-log.md).

- The Issue status was not updated in the same unit as the implementation; [PR #635](https://github.com/nn0cl/staqex/pull/635) was merged with a stale status, corrected afterwards in [PR #636](https://github.com/nn0cl/staqex/pull/636).
- The `execution.py` follow-up was due before the R1 merge and was decided only afterwards (2026-12-26).
