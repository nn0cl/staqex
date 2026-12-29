# AI work trace: handling of newly found problems

- Date: 2026-12-30
- Request (Adjudicator): when a new problem appears, do not solve it on the
  spot; report it as an issue, record it, and have a separate context fact-check
  it and consider the fix.
- Path: Architecture Path, process only. No code or test changes.

## Changed contract files

- `docs/collaboration/local-issue-planning.md` (canonical rule)
- `AGENTS.md`, `CLAUDE.md`, `.github/copilot-instructions.md`,
  `.grok/rules/03-collaboration-and-completion.md`,
  `.cursor/rules/03-collaboration-and-completion.mdc` (short mirror)

## Why

A defect found at review during LISS-0614 was fixed in the same session on the
finder's own diagnosis, with no independent check of the report or the fix.

## Expected behavior change

The finding agent reports and records, a separate context verifies and proposes,
and the human decides. The former exception that allowed a small in-scope bug
to be fixed without a separate plan is removed.

## Judgment calls for review

- "Newly found" excludes making the current step's approved tests and checks
  pass, and mistakes in what the step is writing that need no new test,
  specification, or scope.
- This rule requests a separate context even where `runtime-routing.toml` says
  `same_context` for review. That file is unchanged.
