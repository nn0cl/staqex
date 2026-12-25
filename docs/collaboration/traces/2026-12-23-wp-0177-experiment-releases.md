# WP-0177 Release-Order Design Record

2026-12-23. The human requested a plan to release early, at experimental quality, the IBM free tier, practical iteration, VQE completion and 8 feature groups. [WP-0177](../../work-plans/WP-0177-experiment-releases.md) AIP-WP-0177-001. Architecture Path, planning only. Baseline main f10f9dfd. Codex host, review setting same_context. Model settings and actual token counts not measured.

Cross-checked WP-0025, real-device WP-0119, 0131 and 0132, Host workflow, observation and measurement plans, A03 and A05. Reused existing boundaries, completed iteration first, ran real-device preparation in parallel, and made a VQE-only release possible. From past lessons, distinguished actual calls from reach points of negative cases, mock checks from production evidence, and partial from whole completion. Accounts, credentials, real devices, dependency additions and product or test changes are out of scope. Next is confirming the scope of the R1 experiment and the IBM supplementary investigation. Plan consistency is verified by relative links, document lifecycle and diff.

2026-12-23 [Handoff to Sol](../handoffs/2026-12-23-wp-0177-sol.md). The human's request is preparation to start. Matched the existing IBM selection approval against the review record and fixed the stale approval-pending wording in WP-0132. Added selection of observed values and binding at the iteration limit as design confirmation items. Starting Phase 0, implementation and real-device use are not approved.

2026-12-23 Sol. The human approved the plan and the start of R1 and R2 design. Statically matched the canonical Host entry point, mock observation supply and the same-named lifecycle type. Applied the coverage-authority-boundary lesson to iteration by real samples and negative cases that reach the intended point. Opened R1 as [LISS-0607](../../issues/LISS-0607-r1-reproducible-local-iteration.md). Checked the official material for the R2 [IBM supplement proposal](../../specs/staqex-ibm-open-plan-pilot.md) the same day. Stated scientific conditions, the dependency on R3 and unconfirmed real-device items. Next is Phase 0 acceptance of R1 and R2. No product code or test edits.

Matched existing contracts and candidate specifications in the same context. R1 makes observation mix-up and drift of executed bindings independent conditions, and verifies separately the origin of measured values and the causality of feedback. R2 separates evidence for SDK, usage and real-device results, and leaves the unconfirmed Open Plan items. R3 inherits the measurement and resume contracts and judges energy error and reference curve independently. The 4 test files of existing iteration, local observation, workflow syntax and QPU observation results passed 20 cases. Relative links, document lifecycle and git diff --check passed. Trial counts and thresholds are unmeasured acceptance proposals.

2026-12-23. The human accepted Phase 0 of the LISS-0607 R1 acceptance specification and the LISS-0515 IBM R2 supplementary specification. Synced the status fields of the specifications, Issues and WPs. No change to acceptance conditions, devices or pinned SDK values. Phase 1 execution and real-device submission are approved individually.

2026-12-23 Sol. The human approved writing and running the LISS-0607 Red and the parallel R2 confirmation. Updated the [R1 execution record](../reviews/2026-12-23-liss-0607-phase1-red.md) and the [R2 additional confirmation](../../specs/staqex-ibm-open-plan-pilot.md). 22 controls passed, 2 binding failures on the real Host, 13 entry point not implemented. Following the lesson, distinguished mock results from the real Host. Next is Red test review and read evidence from the IBM account side.

2026-12-23 Sol. With human approval, performed the [LISS-0607 Phase 1 test review](../reviews/2026-12-23-liss-0607-phase1-review.md). The 37-case result and subject SHA matched the previous run. Matched the reach conditions of the real route and negative cases, and withheld acceptance until the 4 findings are corrected.

2026-12-23 Sol. With human approval, performed the [LISS-0607 R1–R4 correction and re-review](../reviews/2026-12-23-liss-0607-phase1-r1-r4-review.md). Of 43 related cases, 22 passed, 2 Red on typed binding, 19 stopped early on the unimplemented iteration entry point. Made explicit the positive observation control, identity of the unconfirmed trial on resume, and logical-shot matching of measurements. Awaiting acceptance of the corrected Red.

2026-12-23. The human accepted the [R1–R4 corrected tests of LISS-0607 Phase 1 Red](../reviews/2026-12-23-liss-0607-phase1-r1-r4-review.md). Confirmed the SHA-256 match of the subject tests. Next is Phase 2 implementation approval.

2026-12-23. The human approved LISS-0607 Phase 2 implementation and verification. Recorded the [implementation and history-check boundary](../reviews/2026-12-23-liss-0607-phase2-history-boundary.md). R1 itself passed acceptance 23, adjacent 27 and specification 161. History checks that succeed on the baseline fail on the candidate. The human instructed tagging and releasing the refactor-complete version, and f10f9dfd was released as v0.2.0. The R1 candidate is on the working branch.

2026-12-23 Sol. Continuing the work, wrote the [supplementary design of the LISS-0607 history check](../reviews/2026-12-23-liss-0607-history-phase0.md). Recorded the conclusion of JUnit for 4,115 cases and the isolated experiments. History comparison keeps detecting wrong roots, unapproved additions and changes. Awaiting acceptance.

2026-12-23. The human accepted the [LISS-0607 history-check Phase 0 supplementary specification](../reviews/2026-12-23-liss-0607-history-phase0.md). Appended to the same record a corrected Red test proposal narrowed to 1 new and 2 existing files. Next is approval to execute Phase 1 Red.

2026-12-23. On the human's instruction, recorded the previous responsibility-split policy and regression checks in the [post-Green review of LISS-0607](../../issues/LISS-0607-r1-reproducible-local-iteration.md#post-green-responsibility-split-review). The candidates are the Host and R1-specific observation mapping and the angle binding at the execution entry point; whether to split is judged after confirming measurements at Green and the impact on consumers.

2026-12-23. On the human's instruction, stated in the [proposed addition to the Staqex project rules](../project-conventions.md#responsibility-boundaries-in-feature-work) the placement of responsibilities during implementation and their re-evaluation in the existing Phase 3. Applies the existing 300 physical-line goal, inventory of direct and indirect consumers and comparison with the Green baseline. Adds no new phase, approval gate or delegation scope. The upstream template is not changed. The project rule delta is subject to human review under [contract change control](../prompt-instruction-change-control.md).

2026-12-23. On an instruction to continue, ran the [LISS-0607 history-check correction Phase 1 Red](../reviews/2026-12-23-liss-0607-history-phase1-red.md) with the 3 planned tests. Confirmed preparation of old evidence and negative cases, matching of execution file and expression, and SHA match of the original acceptance tests. Awaiting test review.

2026-12-23. With human approval, performed the [LISS-0607 history-correction Red review](../reviews/2026-12-23-liss-0607-history-phase1-review.md). Reconfirmed the 54-case result and test SHAs. Presented corrections that check copy root, single-file read, test list and actual call sites with independent controls.

2026-12-23. Completed the human-approved [correction and re-review of 2 tests for H1–H4](../reviews/2026-12-23-liss-0607-history-phase1-h1-h4-review.md). Recorded independent expected values from fixed Git, positive and negative controls for real reads and identification of execution sites. Awaiting acceptance.

2026-12-23. The human accepted the [LISS-0607 history-check correction H1–H4 Red](../reviews/2026-12-23-liss-0607-history-phase1-h1-h4-review.md). Confirmed SHA-256 match of the 4 tests. Awaiting approval of correction Phase 2 implementation and verification.

2026-12-24. The human approved history-check correction Phase 2 implementation and all-blocking verification. Connected the history helper implementation and matched the SHA-256 of the 4 accepted tests. Next is the [scope decision on the additional correction of 4 files](../reviews/2026-12-24-liss-0607-history-phase2-blockers.md). Whole Green and Phase 3 are withheld.

2026-12-24. The human approved the additional correction scope of 4 test files and the start of the Phase 0 design. Recorded the published and current lists and fixed values in the [J01–J08 supplementary specification](../reviews/2026-12-24-liss-0607-history-four-test-phase0.md). Size M. Awaiting Phase 0 acceptance. Contents of existing tests and the product candidate are kept.

The human approved [Phase 0 acceptance of J01–J08](../reviews/2026-12-24-liss-0607-history-four-test-phase0.md#phase-0-acceptance-and-phase-1-execution-request). Confirmed SHA-256 match of the 4 subject tests. Awaiting approval to execute Phase 1 Red.

2026-12-24. The human approved executing the J01–J08 additional correction Phase 1 Red and this model assignment. Delegated the 4 approved test files to GPT-6 Luna (low) without conversation history. Hand over to GPT-6.2 Sol (low) only where C01 and the protected parent need judgement. No change to the model settings file.

2026-12-24. Codex's Phase 1 execution stopped on a usage limit and Claude Sonnet 5.6 took over. Wrote the [execution record](../reviews/2026-12-24-liss-0607-history-four-test-phase1-red.md).

2026-12-24. The human accepted the additional correction Phase 1 and approved all-blocking verification.

## 2026-12-24 All-blocking verification

13 steps and specification 161/161 pass. pytest 4,141 pass / 2 fail (pass on the baseline). The cause is a helper missing from the copied tree. Record: `docs/collaboration/reviews/2026-12-24-liss-0607-full-blocking-verification.md`. Fix not done (awaiting approval).

## 2026-12-24 Re-verification

Moved the helper copy into `g_stage` and followed the pinned values. All-blocking pass (pytest 4,143/4,143, specification 161/161, 13 steps exit 0). Provisional uncommitted result.

## 2026-12-25 Phase 3

Separated the Z observation naming into sampling. Example output and resume result match the pre-change ones; all-blocking pass (4,143/4,143, specification 161/161). same_context reviewed. Commit and CI not done.
