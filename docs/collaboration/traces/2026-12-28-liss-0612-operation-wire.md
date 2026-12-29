# AI Work Trace: LISS-0612 operations take over their wire

- Date: 2026-12-28. Phase: Phase 3. Issue: `docs/issues/LISS-0612-operations-copy-coordinates.md`; planning record PR-0612-1.
- Agent: Claude Code (Claude Sonnet 5.6), Python 3.12. Token use: N/A (not read).
- Included: evaluator call and apply binders, linear-use probes, examples. Omitted: backend and QPU code.
- Approvals: plan and Phase 1; Phase 2 and 3; removal of `phase` and `project` with their tests.
- Attempts: the first implementation failed 8 existing tests (a bare statement call, and two operations whose source is read again). The second followed the narrowed scope.
- Verification: results on the final commit are reported with completion, so this file does not change the tested SHA.
- Next safe action: Adjudicator decides on push and PR for LISS-0611 and LISS-0612.
- Completion: approved 2026-12-29.
