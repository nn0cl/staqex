# AI Work Trace: LISS-0629, statements in `main` are never skipped

## Request

- Date: 2027-01-01
- User request: design the fix, Phase 1 Red ("承認して Red へ"), Phase 2
  ("実装に進む"), Phase 3 ("Phase 3 へ進む")
- Current phase: done (merged in PR #656)
- Canonical issue or work plan:
  [LISS-0629](../../issues/LISS-0629-pipe-in-main-drops-statements.md)
- AI planning record: AIP-LISS-0629-001 (in the issue)

## Context Ledger

- Included: the issue, the specification, the plan dispatch and deferral rule,
  existing plan and eligibility tests, probe programs
- Omitted: QASM emission (LISS-0628), errors of unneeded bindings
- Assumptions: option B with the evolution `Measure` requirement
- Open decisions: errors of bindings that nothing needs

## Routing

- Model/assistant/tool: Claude Code; a separate-context subagent checked the
  found defect and the design under the newly-found-problem rule
- Reason: Feature Path; review isolation otherwise `same_context`
- Privacy constraints: repository content only

## AI Execution Records

### Attempt 1

- Agent: Claude Code
- Environment: local repository, Python 3.12.6
- Model as displayed: Sonnet 5.6
- Reasoning setting as displayed: N/A
- Estimated token range: N/A (no per-task measure exposed)
- Estimated token midpoint: N/A
- Actual tokens: N/A
- Token metric: N/A
- Token source: N/A

## Process lessons applied

- `changing-an-operation-needs-every-lowering-path`: every plan family and
  several statement kinds probed at design.
- `approval-and-record-before-observation`: every new test run, reasons stated
  in the issue.
- `record-planning-size-before-design`: size M with a planning record.

## Verification

- The new test file only: 14 failed, 1 passed, on 3c55c2d5 production code.
- The full suite was not run for Phase 1. Later runs are in the issue.
