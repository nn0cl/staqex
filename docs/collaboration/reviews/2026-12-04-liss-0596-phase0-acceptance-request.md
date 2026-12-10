# LISS-0596 Phase 0 acceptance request

## Review Target

- Artifact: [LISS-0596 specification](../../specs/typechecker-parser-residual-body-split.md),
  [Issue](../../issues/LISS-0596-typechecker-parser-residual-body-split.md),
  and [parent plan](../../work-plans/WP-0176-responsibility-split-batch-program.md)
- Current phase: Phase 0 accepted 2026-12-04; Phase 1 Red approval pending
- Requested approval: accept the combined TypeChecker/Parser residual-body and inherited-guard scope as one bounded work unit
- Approval type: phase — Phase 0 acceptance
- Approved scope: Phase 0 inventory and design for moving residual TypeChecker and Parser implementation bodies into their existing responsibility packages, with exact compatibility projection updates for inherited LISS-0590–0593 consumers. Preserve public API identity, single state owners, observed private hooks, diagnostics, parsing/checking order, and all accepted behavior.
- Implementation allowed: no
- Post-review required: yes; Phase 1 Red execution requires separate approval, followed by Red review/acceptance and separate Phase 2 implementation approval
- Execution batch ID: proposed `WP-0176-LISS-0596-core-facades`; no batch branch created

## What Changed

- Reconciled the earlier 8,000-line owner count with AST body inventory: 86
  TypeChecker methods / 3,433 private method-span lines and 125 Parser methods /
  2,932 private method-span lines. The accepted operator successors are already
  outside those facade method bodies.
- Confirmed both internal packages exist (452 and 301 physical lines), while
  many family entrypoints still forward to full `_legacy_*` bodies in the
  facades.
- Identified direct production consumers: TypeChecker through `pipeline_legacy`
  and `hir_legacy`; Parser through `access`, `modules`, and `pipeline_legacy`.
- Added inherited source-guard composition to the proposed unit: LISS-0590,
  LISS-0591, LISS-0592 and LISS-0593 guard support, predecessor evidence,
  copied-root tests and dependent consumers. Their fixtures and assertions are
  not approved for alteration or regeneration.
- Defined the proposed family destination map and a closed Phase 1 path set:
  one Red test module, one support helper, a dedicated LISS-0596 fixture root,
  the Active-Red manifest, and 15 exact existing guard carriers.
- Recorded WP-0175 callback defects as explicit out-of-scope items.
- The user prefers GPT-6 Luna; proposal is medium reasoning by default, with a
  bounded escalation only when deterministic evidence exposes an unresolved
  boundary. No runtime-routing configuration change is proposed.

## Why It Matters

The family directories alone do not prove that the source is split: many
currently contain forwarding wrappers while the large implementations remain
inside the facades. A single accepted Issue/spec can cover the related TypeChecker,
Parser and guard work without creating one LISS per file. Keeping the source
owners and guard outcomes separately traceable preserves reviewability while
reducing repeated approvals for tiny sub-tasks.

## Evidence and limits

- Starting checkout: `c85526420b341e5aca04984c095118e3677d8774`.
- Cached `origin/main`: `ffe71025`; TypeChecker/Parser facades and internal
  packages have identical bytes on both refs. Full checkout differs by one
  source commit, so execution must refresh its base and hashes after delivery.
- Current facade lines: TypeChecker 4,416; Parser 3,584. Source hashes are
  recorded in the specification.
- Static source search found the direct imports and guard consumers listed in
  the specification. Static search does not prove all reflection/dynamic plugin
  access; Phase 1 must exercise actual entrypoints and state this limitation.
- `git diff --check` passed for the authored diff. No tests were run. No source,
  test, guard, manifest, or fixture was edited.

## Adjudicator Checklist

- [ ] The phase is correct: Phase 0 acceptance only.
- [ ] The included context is sufficient: owner counts, residual family
  boundaries, consumers, and inherited guard chain are in the linked spec.
- [ ] The omitted context is acceptable: unrelated runtime/QASM/legacy owners
  are deferred; full implementation is not part of this approval.
- [ ] Assumptions are visible: cached-main/source delivery gap and static-search
  limits are stated.
- [ ] Open decisions are either answered or intentionally deferred: exact
  the path allowlist is specified; source/guard hashes must be recaptured on
  the refreshed execution base before Red authoring.
- [ ] Deterministic verification is adequate for this design step.
- [ ] Approval type and scope are explicit.
- [ ] Implementation permission is explicitly denied.
- [ ] Post-review gate and proposed execution batch are recorded.

## Decision

- [x] Approved — Phase 0 acceptance; no Phase 1 test editing permission.
- [ ] Approved with comments
- [ ] Rejected
- [ ] Needs ADR

Decision record: Adjudicator replied `続けて` on 2026-12-04. Per the unique
preceding request, this is recorded as Phase 0 acceptance only. Phase 1 Red
execution remains a separate gate.
