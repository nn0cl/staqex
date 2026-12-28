# AI Work Trace: design of the meaning of `phase` (LISS-0610)

## Request

- Date: 2026-12-27
- User request: design a correction of the meaning of `phase`.
- Current phase: Architecture Path, design only.
- Canonical issue: [LISS-0610](../../issues/LISS-0610-phase-not-applied-by-gates-and-evolution.md)

## Context Ledger

- Included: LISS-0610; specification §5; ADR 0213 and 0223; `joint.py`, `unitaries.py`, `calls.py`; uses of `phase` in examples, specification suites and tests.
- Omitted: provider adapters, dynamic lane, `capply` family.
- Assumptions: none recorded as decisions.
- Open decisions: ADR 0232 and the specification.

## Routing

- Model/assistant/tool: Claude Code (Claude Sonnet 5.6), review isolation `same_context`.
- Privacy constraints: repository content only.

## Adjudicator Decisions

- 2026-12-27: design a correction of the meaning rather than only reject.
- 2026-12-28: ADR 0232 accepted. The implementation plan in LISS-0610 was then approved, and Red, Green and Refactor were carried out.
- 2026-12-28: completion approved; merge PR #644 once CI passes. No item was recorded as due before the merge.

## Verification

- Prototype in a temporary worktree, removed afterwards; results in ADR 0232.
- Implementation, at `f4cb1052`, Python 3.12.6, macOS arm64: 13 sanity steps and the PR-only trace check passed; specification verification 161 of 161; `pytest tests/` 3,156 passed, none failed.
- Error found and corrected: the first LISS-0610 table and the chat report used a global phase as the failing case.

## Changed Files

- `docs/architecture/adr/0232-phase-is-a-physical-phase.md`, `docs/architecture/README.md`
- `docs/specs/staqex-physical-phase-and-path-phase.md`
- `docs/issues/LISS-0610-phase-not-applied-by-gates-and-evolution.md`
- this trace

## Next Safe Action

- Merge [PR #644](https://github.com/nn0cl/staqex/pull/644) after CI passes, then close LISS-0610 with the completion process review.
