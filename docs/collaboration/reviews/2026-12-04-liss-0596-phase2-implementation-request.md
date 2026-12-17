# LISS-0596 Phase 2 Green implementation request

> Historical decision: the approval recorded below was paused before source
> edits after the relative-import conflict. The corrected Phase 1 Red was
> accepted on 2026-12-04. This earlier approval does not authorize the renewed
> implementation; see the current [Phase 2 renewal request](2026-12-04-liss-0596-phase2-renewal-request.md).

## Review Target

- Artifact: [accepted specification](../../specs/typechecker-parser-residual-body-split.md), [LISS-0596 issue](../../issues/LISS-0596-typechecker-parser-residual-body-split.md), and [accepted Phase 1 Red review](2026-12-04-liss-0596-phase1-red-review.md)
- Current phase: Phase 1 Red accepted 2026-12-04; Phase 2 implementation approval pending
- Requested approval: begin the minimum production implementation that satisfies the accepted body-ownership tests
- Approval type: implementation
- Approved scope: the exact Phase 2 production path set in the accepted specification; preserve accepted public/private contracts and all accepted Red tests byte-for-byte
- Implementation allowed: yes, only if this request is accepted; restricted to the named production paths below
- Post-review required: yes; Phase 2 Green review/acceptance, Phase 3 Refactor/review, final verification, and delivery are separate gates
- Execution batch ID: `WP-0176-LISS-0596-core-facades`

## Exact Production Path Set

- Facades: `compiler/staqex/typecheck.py`, `compiler/staqex/parser.py`.
- TypeChecker package: `compiler/staqex/typechecking/__init__.py`, `context.py`, `declarations.py`, `dimensions.py`, `evolution.py`, `inference.py`, `operator_context.py`, `operators.py`, and new `calls.py`, `statements.py`.
- Parser package: `compiler/staqex/parsing/__init__.py`, `context.py`, `cursor.py`, `expressions.py`, `operator_context.py`, `operators.py`, `recovery.py`, `scientific.py`, `statements.py`, `top_level.py`.
- No test changes are authorized by this request. No other production path is included.

## Accepted Evidence and Constraints

- Phase 1 Red test SHA-256: `aa7991fe66257b3f42ad9bc6608ef550b57c44a6922fea80bfaf5bc774bf83ff`.
- Phase 1 support SHA-256: `fe1dc42261feb928b19937ef369ab646b700ecd93e794d659bd9bf4ea33d017e`.
- Execution base: `d79fd9cf7eaaf705c5d97d76c2ec1a34657d10d4`.
- The ownership inventory requires each listed method body to appear exactly once as a module-level owner in its named successor and not remain duplicated in the facade. Facade wrappers may preserve API and state ownership.
- Keep public class/symbol identities, one mutable state owner per facade, diagnostics, ordering, private hooks and actual consumer behavior. Do not repair WP-0175 callback defects or add speculative abstractions.
- A method that cannot be moved within the accepted ownership map without behavior change is a scope ambiguity; stop and request a decision rather than changing its test or silently broadening the path set.

## Verification After Implementation

Run focused LISS-0596 acceptance tests, actual production consumer smoke, adjacent LISS-0590–0594 regression cohorts, Active-Red lifecycle, spec verification, and the CI root suite. Report focused and all-blocking results separately. Any new or changed blocking suite requires an explicit reason. Dirty-tree verification is provisional; after any authorized commit, rerun all blocking suites on that exact SHA.

## Decision

- [x] Approved — Phase 2 implementation, 2026-12-04
- [ ] Approved with comments
- [ ] Rejected
- [ ] Needs revision
