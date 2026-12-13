# AI-TDD + Human Collaboration Scheme

This document defines how humans and AI agents collaborate in this repository.
It does not define application internals.

## Roles

### Adjudicator

The human architect and final decision maker.

Responsibilities:

- approve or reject phase transitions, except those explicitly delegated
  under an active refactor-only task grant.
- accept or reject ADRs.
- review generated tests before implementation, except when a valid
  refactor-only task grant delegates that phase decision to the AI.
- decide ambiguous architecture or product questions.
- confirm when AI may use broader context, external providers, or stronger
  models.

### Agent

An AI coding or design assistant.

Responsibilities:

- start from design intake.
- expose assumptions and ambiguity boundaries.
- execute only the requested phase.
- keep payloads minimal.
- produce reviewable artifacts.
- stop when a Adjudicator decision is required.

### Refactor-only delegated approval

For a behavior-preserving source-structure refactor, a human may grant one
bounded task-local authorization under
`docs/collaboration/refactor-autonomy-policy.md`. The AI then reviews and
records each existing phase decision through final verification. This is a
strict exception to human phase-transition approvals, limited to that task and
not reusable outside the grant. The initial scope grant, scope amendments,
new architecture/technology choices, and all stop conditions remain human
decisions. Push, PR, merge, and code-retirement authority are never implied.

Within the approved path/inventory boundary, the AI may refine internal
responsibility ownership, split or combine modules, and move private
interfaces without separate human approval when behavior, public contracts,
and dependency direction remain unchanged. Such internal decomposition is not
by itself a new architecture decision. New system/subsystem boundaries,
dependency directions, public contracts, and paths outside an exact allowlist
remain human decision points. Structural test changes follow the reviewed
AI-delegated Phase 0/1 correction process and must preserve behavioral and
consumer coverage.

### Deterministic Tool

Non-AI tool such as formatter, linter, dependency checker, test runner,
container orchestration validator, migration checker, or import-boundary
checker.

Responsibilities:

- verify facts that should not depend on model judgment.
- provide repeatable signals for CI and review.

## Collaboration Loop

```text
User request
  -> Phase 0 Design Intake
  -> Adjudicator approval (or recorded AI approval under a valid refactor grant)
  -> Phase 1 Red
  -> Adjudicator/AI reviews tests under the applicable approval route
  -> Phase 2 Green
  -> deterministic verification
  -> Phase 3 Refactor
  -> reviewer empathy summary
  -> Adjudicator/AI final review under the applicable approval route
```

The loop can stop at any point when the Adjudicator asks for clarification, changes
scope, rejects an assumption, or requests a new ADR. A task with an explicit
refactor-only grant follows the same loop, with AI-recorded phase approvals
only inside the named scope.

## Approval Model

Approval is typed and scoped. The following are distinct decisions:

- `Scope approval`: investigate or design the named scope.
- `Architecture approval`: accept a boundary or architecture decision.
- `Technology selection approval`: accept a provider, framework, language,
  datastore, or other technology choice.
- `Phase approval`: execute the named AT-TDD or process phase.
- `Implementation approval`: write implementation when reviewed acceptance
  artifacts and the applicable phase are ready.

An approved scope does not imply the other approvals, except for the named
phase and implementation decisions delegated by an active refactor-only task
grant. A proposed ADR is not accepted and does not authorize implementation. The delegated lane
cannot accept new architecture or technology choices.

For low-risk work, an Adjudicator may approve a bounded execution batch. The
record must name its Issue IDs, scope, allowed paths and phases, expiry,
invalidating architecture triggers, and post-review requirement. A batch does
not waive Issue, branch, phase, ADR, or human-review rules. The agent may mark
work as awaiting post-review; only the Adjudicator may mark it post-reviewed.
The batch branch uses `batch/<batch-id>` and records the approval commit; CI
checks changes from that commit against the declared allowed paths. CI verifies
record consistency but is not human approval.

## Required Artifacts

Every task should leave enough evidence for another human or agent to continue.

Required for design-only work:

- design note.
- local issue or work plan reference when planning feature work.
- included and omitted context.
- open decisions.
- proposed next phase.

Required for Phase 1:

- failing tests only.
- explanation of expected Red state.
- mocked ports or interfaces for external dependencies.

Required for Phase 2:

- minimal implementation.
- verification output summary.
- unchanged reviewed tests.

Required for Phase 3:

- refactor summary.
- verification output summary.
- reviewer empathy summary, using the review isolation in
  `docs/collaboration/runtime-routing.md` when an agent review packet is
  required.
- meta-level process lessons when the review should change later work
  (`docs/collaboration/process-lessons.md`).

## Decision Gates

Agents must stop for Adjudicator decision when, except for phase decisions
explicitly delegated by the refactor-only policy:

- phase is not explicitly selected.
- issue dependencies are unclear or unresolved.
- requirements imply a new architecture decision.
- a payload would need unrelated large context.
- a task requires secrets, full source documents, or full private data
  exports.
- an external provider, SDK, model, DB product, or schema convention must be
  chosen.
- a change would alter accepted tests.
- deterministic verification contradicts AI assumptions.

The refactor-only exception never delegates decisions about behavior,
public contracts, test weakening, legacy retirement, architecture, technology,
unverified consumers, or scope changes.

## Context Ledger

Each substantial task should maintain a short context ledger in the design note
or final answer:

- `Included`: files, specs, ADRs, and snippets used.
- `Omitted`: relevant-looking context intentionally excluded.
- `Assumptions`: assumptions made for this phase.
- `Open decisions`: questions for Adjudicator or future ADR.
- `Verification`: deterministic checks run or not run.
- `Issue links`: local issue IDs, GitHub issue links, and work plan links.

## Handoff Rule

When stopping before completion, the agent must state:

- current phase.
- completed artifacts.
- next safe action.
- blockers.
- files changed.
- verification status.

This keeps work resumable by another agent without rereading the entire
repository.

## Quality Bar

Acceptable AI work is:

- phase-correct.
- reviewable in small pieces.
- readable with low human cognitive load.
- traceable to specs, ADRs, or Adjudicator instructions.
- verified by deterministic tools when possible.
- honest about ambiguity and unverified claims.

Unacceptable AI work is:

- implementation before design intake.
- implementation before reviewed tests when Phase 1 is required.
- broad context dumping.
- hidden assumptions.
- modifying tests to make implementation pass.
- turning AI prose into accepted design without Adjudicator or ADR review.
- generating dense or multi-responsibility source code that is difficult for a
  human to review.
