# ADR 0020: Bounded AI approvals for refactor-only work

## Status

Accepted by the Adjudicator on 2026-12-11 for the template policy change.

## Context

Repeated human approval at every phase creates avoidable delay for structural
refactors whose purpose is to move existing code behind clearer responsibility
boundaries while preserving behavior. The existing collaboration model assigns
all phase transitions to the human and therefore does not allow an agent to
finish such work autonomously. At the same time, broad self-approval could hide
behavior changes, test weakening, unsafe deletion, or architecture decisions.

## Decision

Adopt `docs/collaboration/refactor-autonomy-policy.md` as the canonical,
strictly scoped exception to human phase approvals. A human grant names the
Issue, bounded file/module scope, responsibility goal, exclusions, verification
and expiry. Within that grant, the AI reviews and records the existing Phase 0,
1, 2, 3 and final-verification gates. It does not skip or combine them.

The lane is limited to behavior-preserving source-structure refactors. Any
behavior/API change, assertion weakening, deletion/retirement decision, new
architecture or technology decision, unverifiable consumer boundary, failed
required review, or scope expansion stops the lane and returns the decision to
the human Adjudicator.

Use approximately 300 physical source lines per file as a review goal, with
reasoned responsibility-based exceptions. The 300-line runtime threshold is a
review trigger, not an automatic split rule. Split below 300 when distinct
responsibilities can be separated to reduce cognitive load without needless
indirection. Keep current local Issue granularity and correction units.

## Consequences

### Amendment under review — internal decomposition discretion (2026-12-13)

Within an active grant's approved Issue and path/inventory boundary, AI may
refine internal responsibility ownership, combine or split modules, and move
private interfaces without separate human architecture approval, provided
behavior, public contracts, and dependency direction remain unchanged. Phase 0
specifications define responsibility outcomes and compatibility invariants;
they need not freeze every internal owner mapping. Structural oracle changes
must go through a reviewed AI-delegated Phase 0/1 correction that preserves
behavioral, compatibility, and consumer coverage. An exact path allowlist
remains binding; adding a path requires a human-approved scope amendment.

This clarifies the existing task-local delegation; it does not delegate new
system architecture, public contract, or technology choices. The exact
contract diff requires Adjudicator review before delivery.

Positive:

- A single bounded human grant can carry a refactor through its recorded phase
gates without repeated approval messages.
- The existing Issue, phase, review, verification, and delivery boundaries stay
  auditable.
- Behavior changes and unverified deletions cannot be smuggled into the lane.

Negative:

- Agents must distinguish structural movement from behavior changes and stop
  conservatively when evidence is incomplete.
- AI phase decisions still require review artifacts and deterministic
  verification; this does not eliminate the cost of careful refactoring.
- A human grant is still required per task and cannot be reused for future
  Issues.

## References

- `docs/collaboration/refactor-autonomy-policy.md`
- `docs/collaboration/ai-human-scheme.md`
- `docs/collaboration/source-code-quality.md`
- `docs/at-tdd/process.md`
- `docs/issues/LISS-0030-refactor-only-ai-approval-lane.md`
