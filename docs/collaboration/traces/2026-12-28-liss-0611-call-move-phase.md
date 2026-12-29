# AI Work Trace: LISS-0611 call move and phase

## Request

- Date: 2026-12-28
- User request: investigate and, after approvals, fix a silent wrong result across `fn` calls.
- Current phase: Phase 3, awaiting completion approval.
- Canonical issue: `docs/issues/LISS-0611-call-frame-loses-phase.md`
- AI planning record: PR-0611-1

## Context Ledger

- Included: evaluator call, frame, liveness and Joint code; linear analysis; ADR 0168 and 0228; the LISS-0610 branch diff.
- Omitted: parser and backend code unrelated to calls; external services.
- Assumptions: a State-returning call consumes its State arguments (ADR 0168).
- Open decisions: a separate Issue for operation-level copies.

## Routing

- Model/assistant/tool: Claude Sonnet 5.6 in Claude Code; Python 3.12 tests.
- Reason: single agent, same-context review (`runtime-routing.toml`).
- Privacy constraints: repository content only.

## AI Execution Records

### Attempt 1

- Agent: Claude Code
- Environment: desktop app, git worktree, macOS
- Model as displayed: Claude Sonnet 5.6
- Reasoning setting as displayed: N/A
- Estimated token range / midpoint / actual: N/A (no comparable baseline; usage not read)
- Scope: Issue, spec, tests, implementation, review.
- Result: implemented; see Verification.

## Adjudicator Decisions

- Plan and Phase 1 approved with the recommended options (trace-out in scope; moved read is a runtime error).
- Phase 2 and 3 approved on the same scope.

## Verification

- The first full run had 8 failures in structural tests (binding line pin, fake contexts without the new attribute, a required import name); fixed in the implementation, no test edited.
- Final-commit results are reported with the completion request, not here, so that this record does not change the tested SHA.

## Changed Files

- See the commits on `claude/liss-0611-call-frame-phase-loss`.

## Next Safe Action

- Adjudicator completion approval; then push and PR.
- Completion: approved 2026-12-29.
