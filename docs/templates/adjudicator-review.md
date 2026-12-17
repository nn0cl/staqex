# Adjudicator Review Template

Use this when asking the human Adjudicator to approve a phase transition, ADR, test
set, or architecture decision.

## Review Target

- Artifact:
- Current phase:
- Requested approval:
- Approval type: scope | architecture | technology-selection | phase | implementation | bounded-batch
- Approved scope:
- Implementation allowed: yes | no
- Post-review required: yes | no
- Execution batch ID (if applicable):
- Refactor autonomy grant (if applicable): issue, allowed paths, expiry, phase-decision delegation

## What Changed

-

## Why It Matters

-

## Adjudicator Checklist

- [ ] The phase is correct.
- [ ] The included context is sufficient.
- [ ] The omitted context is acceptable.
- [ ] Assumptions are visible.
- [ ] Open decisions are either answered or intentionally deferred.
- [ ] Deterministic verification is adequate for this step.
- [ ] The approval type and scope are explicit.
- [ ] Implementation permission is explicit and is not inferred from scope approval.
- [ ] Any post-review requirement and execution batch are recorded.

## Decision

- [ ] Approved
- [ ] Approved with comments
- [ ] Rejected
- [ ] Needs ADR
