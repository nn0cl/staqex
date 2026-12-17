# Review Summary: qpex template regression fixture correction

## Review packet

- Scope: same-context reviewer pass on the approved `scripts/tests/support.py` fixture correction.
- Canonical documents and files re-read: `refactor-autonomy-policy.md`, `verification-policy.md`, `runtime-routing.md` and live TOML, `prompt-instruction-change-control.md`, correction request, `support.py`, both imported test modules, CI workflow and current trace.
- Changed files in the correction: `scripts/tests/support.py` only. The test modules have no diff; all 21 IDs and assertions remain intact.
- Findings and dispositions:
  - qpex-only numbered ADRs polluted the synthetic template snapshot and caused two unrelated updater refusals. Applied the approved filter for numbered ADRs above the shared template range (0020), retaining the test's synthetic 0099 collision control.
  - Recursive copy of `.git/objects` caused the branch-collision case setup error. Replaced only that fixture operation with `git clone --no-hardlinks`; the history-dependent test still passes.
  - No test assertion, test ID, product source, or exclusion was changed. No remaining finding in the approved fixture-correction scope.
- Blockers: Adjudicator acceptance of this review is required before relying on the corrected suite. Full qpex CI, contract review, and external delivery remain pending; this packet does not approve or merge agent-contract changes.
- Deterministic verification: `PYTHONDONTWRITEBYTECODE=1 python3 scripts/run-regression-tests.py` passed 21/21, 0 failures/errors/skips, including `test_number_collision_blocks_auto_merge`, exit 0. `git diff --check`, document lifecycle, invisible-Unicode scan (2,812 text files), `.agents/skills`/`.claude/skills` byte mirror and shell syntax checks passed after the helper change.
- Tested state: branch `codex/refactor-autonomy-template-sync-20261211-86353382`, HEAD `60638266e821afa9968ab273520199b2959ce345`, dirty worktree. The helper was uncommitted; SHA-256 `e1931c0c33caff760cd6ad0ec3b6d1e35270cc7977db541aad4346d4bbde06d5`. Environment macOS 27.2.1 arm64, Python 3.15.2. Regression suite is focused template-tooling evidence, not all-blocking qpex evidence. Baseline comparison unavailable because the initial failures were caused by an invalid qpex-in-template fixture and a Git object-copy setup error; the same template suite passed upstream CI run #103.
- New/resolved failures and unassessed suites: the prior two fixture-contamination failures and one fixture-copy error now pass. Kernel, application, spec-compliance and complete CI suites remain unassessed on this sync branch.
- Spec-to-change mapping: the correction request allows only fixture setup changes; the support helper now omits adopter-only ADR numbers above the shared range and uses Git to reproduce a committed fixture. The explicit 0099 collision test remains active. Application consumer/import compatibility and source structure budgets are not applicable.
- Effective review route: `same_context`, weaker than `separate_context`; implementation route `host`, review model unset. Reviewer role was switched and artifacts/test output reread. Human review for agent-contract changes is still required.
- Process lesson applied: `red-contract-scope` (2026-09-19), as recorded in the process-lessons log: fix demonstrably invalid fixtures while preserving test IDs and controls, then rerun the exact suite.
- Recommendation / next approval: accept this Phase 1 fixture-correction review. Acceptance authorizes continued sync verification only. It does not authorize contract approval, commit, push, PR, or merge.

## Evidence links

- Representative Trace: [qpex template sync trace](../traces/2026-12-11-qpex-refactor-autonomy-template-sync.md).
- Detailed Evidence: [fixture correction request](2026-12-11-qpex-template-regression-fixture-correction-request.md), [verification policy](../verification-policy.md), [CI workflow](../../../.github/workflows/ci.yml).
