# LISS-0607 Phase 2 Implementation Result and History-Check Boundary

Feature Path Phase 2. The human approved [R1 implementation and verification](../../specs/staqex-r1-reproducible-local-iteration.md). Baseline f10f9dfd; the candidate is uncommitted. macOS arm64, Python 3.12.6. SHA-256 of the accepted [Red tests](../../../tests/test_liss_0607_local_iteration_red.py): `3505426a9f3743673dfc48be972a9e7cf2652afc3aee08ace5a3b5396112ab3a`.

## Implementation

- Typed angles are passed through the canonical compile and evaluate path of the [Host](../../../compiler/staqex/host.py). Compile once, and run each shot with an independent Evaluator and a deterministically derived seed. For R1's single Z observation, the unnamed terminal computational-basis measurement is bound to the observation ID. There is no fallback to the first of multiple results.
- [Iteration](../../../compiler/staqex/local_iteration.py) decides the next angle from finite-shot results and distinguishes convergence, inconclusive, limits and interruption. Execution and observation ID checks, sample aggregation and checkpoint storage are in separate modules. Checkpoints match inputs and plan and record committed trials atomically. One checkpoint is used by a single writer.
- The entry point is exposed from the existing workflow module. The [example](../../../examples/host/local_iteration/README.md) includes reproduction steps and a command that saves raw measured values. On a copy in a separate directory, equivalent to source distribution, confirmed 12,288 shots at interruption, 36,864 after resume, final angle 0.9817477042468103 rad and convergence. Verification with an installed official distribution remains for release.
- Each of the 3 new modules is at most 300 lines. The existing Host and execution-order control received only connections along their existing responsibilities. Whether to split the 2 files now over 400 lines further is handled separately.

## Verification and judgement

Candidate: acceptance 23/23, adjacent 27/27, specification 161/161. The 2 typed-execution Reds and 19 early stops of Phase 1 are resolved in the R1 tests. Collected all 4,115 cases and started a whole-suite check without excluding history tests. The CI-sanity equivalent including distribution passed 14/14 on the isolated snapshot 66ccae2767e040a902b29a6a7adb483a3c2cb0c2. Three representative failures all pass on an isolated copy of the baseline commit and fail on the candidate.

1. The LISS-0605 all-production-paths check judges the 3 new R1 files as extra paths. This spreads to its callers in LISS-0591, 0592, 0593, 0596, 0604, 0606 and others.
2. The LISS-0591 family test set rejects the 1 new Red test. A design is needed that separates the test path set required for old comparisons from the current repository set.
3. The fixed context comparisons of LISS-0583, 0584 and 0585 and the fixed caller line numbers of LISS-0588 also fail. The calls were confirmed by measurement; line numbers moved from 313 and 342 to 337 and 366. 5 additional representative checks on the baseline passed.
4. Fixed bytes and copy comparisons run before the new-path check. The 4 changes to Host, workflow, Evaluator execution order and context also need to be matched against the correct generation. Additional findings that are confirmed only after clearing the early stops are tallied separately.

All-blocking Green is therefore withheld. Changes to existing history comparisons and accepted R1 tests are not included in this implementation scope.

## Scope if a supplementary design for history checks starts

Inventory together the helpers that own past comparisons and the consumers of copies, test lists and fixed line references. Candidates are tests/liss_0605_history.py, tests/liss_0596_guard_support.py, tests/liss_0591_guard_support.py and the per-generation consumers shown necessary by measurement. The number of changed files is presented after the inventory.

- After verifying the current 4 R1 changes and 3 additions against fixed before and after evidence, restore the 4 to baseline f10f9dfd and drop the 3 additions from the old-generation projection, for old comparisons only. Current startup and copies keep the R1 features.
- Treat the 1 new test as an explicit per-generation path. Do not use broad path exclusions, comparisons that take the live file as the expected value, or overwriting of history hashes.
- Check current, past and copied roots individually instead of judging them by identical path names.
- Keep detecting unapproved additions, partial absence of R1 files, modification of existing files and revival of the retired 8. Confirm each reaches its intended diagnostic once earlier errors are removed.
- The next approval is the impact investigation of history checks and the Phase 0 supplementary design. The scope for correcting accepted tests and helpers is presented there.

At tally time, JUnit was final for 3,672 of 4,115 cases: 3,472 passed, 91 failed, 109 setup errors. The remainder is not tallied. The CI pass verdict for the candidate is withheld. Local evidence /private/tmp/liss0607-green.W5cWW99G.
