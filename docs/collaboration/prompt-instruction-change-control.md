# Prompt and Instruction Change Control

Agent behavior depends on prompt and instruction files, not only on
application code. A silent change to these files can silently change how
every AI agent behaves on this repository.

This document defines which files are the agent operating contract, and the
review and traceability rules that apply when they change.

## Agent Operating Contract Files

These files are the agent operating contract:

- `AGENTS.md`
- `CLAUDE.md`
- `.github/copilot-instructions.md`
- `.grok/rules/*.md`
- `.cursor/rules/*.mdc`
- `.agents/skills/*/SKILL.md`
- `.claude/skills/*/SKILL.md` (byte-identical copy of `.agents/skills/`)
- `docs/at-tdd/process.md`
- `docs/collaboration/*.md` (except files under `docs/collaboration/traces/`)
- `docs/architecture/adr/*.md` (accepted decision records)
- `docs/templates/*.md`
- `docs/templates/runtime-routing.toml` (routing defaults and structure budgets)

Files under `docs/collaboration/traces/` are records produced by following the
contract, not part of the contract itself.

New files that define agent behavior, phase rules, or cross-cutting
collaboration rules should be added to this list when they are created.

## Review Rule

A pull request that changes an agent operating contract file requires:

- explicit Adjudicator review of the change, not only automated CI.
- a stated reason for the change in the PR description.
- confirmation that `AGENTS.md`, `CLAUDE.md`,
  `.github/copilot-instructions.md`, `.grok/rules/*.md`,
  `.cursor/rules/*.mdc`, and `.agents/skills/*/SKILL.md` still agree with
  each other in effective content
  after the change, when the change touches shared phase, dependency, or
  read-order rules. Agreement means equivalent effective content, not a
  literal text match. `CLAUDE.md` is a full effective-content mirror and does
  not import `@AGENTS.md`. Cursor's effective content is the union of
  `.cursor/rules/*.mdc` (Cursor complements only) and Cursor's native root
  `AGENTS.md` auto-apply (no `@AGENTS.md` inside `.mdc`).
  `.github/copilot-instructions.md` and `.grok/rules/*.md` remain
  independently phrased full mirrors. `.claude/skills/` is the exception to
  "not a literal match": it must equal `.agents/skills/` byte for byte, and
  CI checks this.

Do not merge an agent operating contract change based only on an AI agent's
self-review.

## Traceability Rule

A pull request that changes an agent operating contract file must include an
AI work trace under `docs/collaboration/traces/` explaining:

- which contract file or files changed.
- why the change was needed.
- what agent behavior is expected to change as a result.

Follow `.agents/skills/ai-work-trace/SKILL.md`. This trace is required even for small
wording changes to a contract file; the "tiny documentation-only change"
exception in `docs/collaboration/ai-work-trace-log.md` does not apply to
files in this list.

## Enforcement

CI checks that a pull request touching an agent operating contract file also
adds a trace file under `docs/collaboration/traces/`. CI also rejects any
difference between `.claude/skills/` and `.agents/skills/`, and any invisible
Unicode character (format characters such as zero-width, bidirectional
controls and tag characters, plus variation selectors and Hangul fillers) in
Git-tracked text files (`scripts/check-invisible-unicode.py`). Such
characters can hide instructions from human review while agents still read
them.

Code review should reject:

- agent operating contract changes without a stated reason.
- agent operating contract changes without an accompanying trace.
- agent operating contract changes that leave `AGENTS.md`, `CLAUDE.md`,
  `.github/copilot-instructions.md`, `.grok/rules/*.md`,
  `.cursor/rules/*.mdc`, and `.agents/skills/*/SKILL.md` inconsistent with
  each other in effective content.
- agent operating contract changes merged without Adjudicator review.
