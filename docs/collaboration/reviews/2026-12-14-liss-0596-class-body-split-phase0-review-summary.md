# Review Summary — LISS-0596 class-body split Phase 0

## Decision

Phase 0 design is accepted by the AI under the human-approved design scope.
The design identifies method-family mixins and coordinator decomposition for
the Parser and TypeChecker facades. It does not authorize the proposed new
production paths: the refactor policy requires a human scope amendment before
the exact new path inventory becomes writable. The separate request is linked
below. No Phase 1, implementation, commit, or delivery authority is inferred.

## Review packet

- Scope: design the next behavior-preserving LISS-0596 responsibility batch.
- Canonical documents: LISS-0596 Issue and spec, WP-0176, refactor-autonomy
  policy, source-code-quality, verification policy, runtime routing, process
  lessons and current Active-Red register.
- Changed records: Phase 0 design; Issue, spec, WP-0176, representative trace
  and LISS-0596 Active-Red phase metadata. No source, tests, fixtures or guards.
- Findings and dispositions:
  - Parser has 112 forwarding methods and a 246-line `parse`; TypeChecker has
    83 forwarding methods and a 582-line `check_unit`. Recorded separate
    family and unit-coordinator owner candidates.
  - The first StateBind owner candidate would have exceeded the structure
    target. Replaced it with operator, typed, and state-binding responsibility
    candidates; exact line dispositions remain to be measured in Phase 1.
  - Mixins change `__mro__` and move methods out of the facade class dictionary.
    The design makes this explicit and requires consumer/contract probes. If an
    existing compatibility contract depends on the old reflective shape, stop
    and design a preserving alternative before Phase 1 acceptance.
  - Existing method-global monkeypatch seams, descriptor hooks, aliases, state
    ownership, diagnostic order and error timing are named as acceptance
    requirements. Static search cannot rule out reflective consumers; this
    remains a Phase 1 inventory limitation to report.
  - The 16 proposed production paths are not yet approved for edits. A bounded
    human scope amendment is required under the exact-path rule.
- Verification: spec verification 161/161; document lifecycle passed (one
  register); Active-Red lifecycle passed (one entry); `git diff --check` passed.
  No application tests were run in design.
- Tested state: dirty worktree at HEAD
  `7a8a38c5802e7356f85119e3eca194802e3bfef0`; Darwin 27.2.0 arm64, CPython
  3.12.6, pytest 9.0.3. This is documentation/design evidence only, not
  application behavior verification.
- All-blocking: not run; not applicable to Phase 0 design.
- Effective review: `same_context`, weaker than separate-context. Reviewer
  role re-read the design, issue/spec/WP state, Active-Red entry, runtime
  routing and process lessons. No separate model/reviewer is configured.
- Implementation bodies behind facades are counted in the design. Current
  facade sizes remain Parser 1,012 and TypeChecker 1,135 lines; no size
  reduction has occurred in this phase.
- Next approval: human scope amendment for the exact 16 production paths in
  [`class-body path-scope request`](2026-12-14-liss-0596-class-body-path-scope-request.md).
  After that request is accepted, Phase 1 Red remains a separate AI-delegated
  decision; implementation remains prohibited until Red review/acceptance.

## Evidence

- [Phase 0 design](2026-12-14-liss-0596-class-body-split-phase0-design.md)
- [LISS-0596 spec](../../specs/typechecker-parser-residual-body-split.md)
- [WP-0176](../../work-plans/WP-0176-responsibility-split-batch-program.md)
- [Representative trace](../traces/2026-12-04-wp-0176-batch-model-proposal.md)
