# AI Work Trace — Refactor Boundary Delegation Clarification

## Request and scope

- Date: 2026-12-13.
- Request: clarify that internal responsibility, file/module ownership, and
  private-interface changes within an approved behavior-preserving refactor do
  not each require a separate human architecture approval.
- Target: qpex's local collaboration contract, not the source
  `llm-project-template` repository.
- Operating path: Architecture Path / process-contract clarification.
- Approved by the Adjudicator: change the qpex-local rules after distinguishing
  delegated internal decomposition from system architecture and scope changes.
- Included: local refactor autonomy policy, ADR 0020 amendment, effective
  contract summaries, LISS-0596 Issue/spec application note, and this trace.
- Excluded: source template repository, product code, push/PR/merge, new
  technology, external behavior/public API changes, dependency-direction
  changes, and paths outside approved inventory.

## Decision being recorded

Within the active grant's approved Issue and file/path inventory, AI may refine
internal responsibility boundaries, combine or split modules, revise private
owner mappings, and move private interfaces. These are delegated design choices
when behavior, public contracts, and dependency direction remain unchanged.
Phase 0/1 structural-oracle corrections may be AI-reviewed when they preserve
behavioral, compatibility, and consumer coverage. Exact path allowlists remain
hard scope limits; new paths and external/system boundary changes return to the
Adjudicator.

## Applicable process lessons

- **Effective contract mirrors:** applied by updating root `AGENTS.md`,
  `CLAUDE.md`, Copilot, Grok and Cursor surfaces alongside canonical policy.
- **Status and phase authority must agree:** applied by removing the mistaken
  human Phase 1 acceptance request from the LISS-0596 execution result path;
  decisions within the grant are recorded as AI-delegated.
- **No silent scope expansion:** applied by preserving the exact path
  inventory as a human-approved boundary.

## Routing and context

- Model/assistant/tool: Codex host plus deterministic repository checks.
- Context included: qpex-local refactor policy, ADR 0020, approval mirrors,
  LISS-0596 task grant and the reviewed inherited-consumer Phase 1 evidence.
- Context omitted: application implementation details beyond the approved
  path-boundary need.
- External `llm-project-template` repository: left clean and unchanged after
  returning to its original branch and deleting the unused branch created
  before the user's scope correction.

## Verification

- Pending: mirror consistency, document lifecycle, Active-Red lifecycle,
  invisible-Unicode check, and the repository's required documentation/process
  checks.
- No product test suite is required for this documentation-only change.
- No commit, push, PR, or merge has been performed.

## Next action

Complete same-context review of the exact qpex contract diff, run the required
checks, then present the concrete contract change for Adjudicator review before
any delivery.
