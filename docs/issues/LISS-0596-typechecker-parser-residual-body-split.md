# LISS-0596: TypeChecker / Parser 残存本体の責務分割

## Metadata

- Local issue ID: LISS-0596
- Status: Phase 1 Red constructor-port correction accepted 2026-12-10; Phase 2 implementation approval pending
- Phase: Phase 2 Green approval pending
- Type/priority: behavior-preserving responsibility split / P1
- Initial/current planning size: XL / XL
- Parent: [WP-0176](../work-plans/WP-0176-responsibility-split-batch-program.md)
- Specification: [TypeChecker / Parser residual body split](../specs/typechecker-parser-residual-body-split.md)
- Owner: Codex host / Adjudicator
- Branch: `codex/liss-0596-residual-bodies` from merged main `d79fd9cf7eaaf705c5d97d76c2ec1a34657d10d4`
- Depends on: WP-0175 accepted inventory; LISS-0546/0547/0590/0591 delivered contracts; merged main base `d79fd9cf7eaaf705c5d97d76c2ec1a34657d10d4`
- Blocks: none yet

## Summary

Complete the responsibility movement already represented by `typechecking/`
and `parsing/`, where many modules currently delegate to full `_legacy_*`
bodies that remain in `typecheck.py` and `parser.py`. Include the exact
compatibility projections needed by inherited LISS-0590–0593 guards in the
same work unit. Preserve public facades, private hooks that have observed
consumers, state ownership, diagnostics, ordering and behavior.

This uses one Issue/spec for both source owners and their dependent guard
composition. The proposed aggregate is 8,000 facade lines and 6,365 AST spans
of residual private method definitions; the latter already excludes the
accepted operator algorithm. It does not imply an 8,000-line diff or a physical
line-reduction target.

## Scope and decisions

- Scope/design authorization: user approved a consolidated parent plan and
  requested a lightweight model recommendation on 2026-12-04.
- Phase 0 acceptance: received 2026-12-04. The reply `続けて` followed the
  unique Phase 0 acceptance request; only the Phase 0 scope is accepted.
- Implementation allowed: no; the constructor-port contract and Phase 1 correction are accepted, but separate Phase 2 implementation approval remains pending.
- Phase 1 Red execution: approved 2026-12-04 for the amended 16-carrier path set.
- Phase 1 Red accepted 2026-12-04 for test SHA `aa7991fe66257b3f42ad9bc6608ef550b57c44a6922fea80bfaf5bc774bf83ff`.
- Relative-import Phase 0 amendment accepted 2026-12-04. Its Phase 1 Red
  artifact (test SHA
  `132fe28a6bd6cddf0a89aedeacb002311cb20b540108b5780d69e10b5efd72a1`, support
  SHA `90d2fc120e0f936490f0032813214b4d10fde2ecb30d5950e5cecf7c1c7d988a`, and
  baseline SHA
  `b9c2851fe4e20a00493775e940940fabefc855823fd2d19962a6555008f5dcad`) was
  accepted 2026-12-04 and later superseded by the hash-oracle correction
  accepted 2026-12-07.
- Phase 2 implementation was approved 2026-12-04, then paused before source
  edits after the relative-import AST conflict, then reapproved after corrected
  Phase 1 acceptance. Its first implementation attempt exposed that the 195
  baseline method AST hashes do not match the immutable source snapshots. The
  production attempt was reverted. The bounded Phase 1 hash-oracle correction
  was approved, executed, reviewed, and accepted on 2026-12-07. Its corrected
  hashes match all 195 immutable-source method ASTs; production remains unchanged.
- Proposed model: GPT-6 Luna at medium reasoning; raise to high only on a
  specific unresolved boundary. GPT-6.2 Sol/Astra remain conditional
  escalation proposals; routing file is not changed.

## Initial observations

- `typecheck.py`: 4,416 lines, 86 direct `TypeChecker` methods. Existing
  `typechecking` package has 452 lines; the accepted operator body occupies
  `operators.py`, while several other family entrypoints still delegate back
  to the facade's `_legacy_*` bodies.
- `parser.py`: 3,584 lines, 125 direct `Parser` methods. Existing `parsing`
  package has 301 lines; the accepted operator-primary body is in
  `operators.py`, while several other family modules still delegate to
  `_legacy_*` bodies in the facade.
- Production consumers: `pipeline_legacy.py` and `hir_legacy.py` use
  TypeChecker; `access.py`, `modules.py`, and `pipeline_legacy.py` use Parser.
- Four historical guard support modules (`liss_0590` through `liss_0593`)
  compose predecessor source evidence; their dependent copy/ownership tests
  must be included in the closed Phase 1 inventory.
- The amended Phase 1 existing-carrier union is 16 files: 12 paths present in
  predecessor `carriers` maps, the 3 exact later follow-on inventory files,
  and the LISS-0591 closed inventory consumer. Existing LISS-0590–0593 fixture evidence remains
  immutable.
- Proposed Phase 2 source paths are limited to the two facades, existing
  family packages, and two named TypeChecker modules (`calls.py`,
  `statements.py`); any expansion requires a scope amendment.
- The known TypeChecker and Parser missing-callback bugs owned by WP-0175 are
  explicitly excluded from this structural work.

## AI planning record — AIP-0596-001

- Status: proposed; created 2026-12-04.
- Planning size: XL; cross-module body ownership, 4 historical guard layers,
  direct/private consumers and complete blocking verification.
- Model route: GPT-6 Luna medium by user preference; deterministic tools for
  line counts, AST ownership, imports, guard shape and tests; same-context
  review per current `runtime-routing.toml`.
- Displayed authoring model/effort: not exposed reliably in repository evidence.
- Token estimate/metric: N/A; no calibrated estimator or stable attributed
  usage available.
- Confidence: high for current line/method counts and discovered static
  references; medium for batch cohesion until dynamic/copy consumers complete
  the accepted inventory.
- Revises/superseded by: none.

## Phase gates and current next action

1. Complete and accept the cited Phase 0 specification and exact combined
   boundary.
2. Obtain separate Phase 1 Red execution approval for the accepted named test
   and guard cohort.
3. Review and accept Red before separate Phase 2 implementation approval.
4. Complete Phase 3 refactor/review and final verification through their own
   gates.

The Adjudicator accepted the bounded [Phase 0 post-split source-shape
amendment](../collaboration/reviews/2026-12-07-liss-0596-phase0-post-split-shape-amendment.md)
on 2026-12-09 and approved the Phase 1 correction execution. The reviewed
correction was accepted on 2026-12-10; see its
[review and verification record](../collaboration/reviews/2026-12-09-liss-0596-c05-post-split-phase1-request.md).
The Parser constructor-port boundary was accepted in [ADR 0229](../architecture/adr/0229-parser-nested-constructor-port.md)
on 2026-12-10. It names `register_parser_constructor` and
`create_nested_parser`, with the facade as the only class owner and exact AST
preservation for the two nested-Parser methods. The Phase 1 Red correction was
accepted and committed on 2026-12-10. Current next action: obtain separate
Phase 2 implementation approval in
[the renewed Phase 2 packet](../collaboration/reviews/2026-12-04-liss-0596-phase2-renewal-request.md).
The constructor-port Phase 1 Red correction was accepted on 2026-12-10 and
committed as `88909b2907ba6d4fe9eba3ea44ca88cb26069595`. Accepted artifact
SHA-256 values: test `029a0abad58e781262057578d8af15f4956308e7a76ea6ed99cb2a993b3f6037`,
support `4839466b06b38371f97ec36e62315794c5b03cef2da806154f8a0fbad97e49cb`.
Focused verification has the declared C03/C05 Red cases only; 457 inherited
consumer tests, 3,628 root blocking tests and all 161 spec checks pass. These
runs used HEAD `88909b2907ba6d4fe9eba3ea44ca88cb26069595` with the accepted
evidence fixtures untracked, so they are not clean-tree commit-SHA evidence.
Lifecycle passed. Staging the pinned `source-parser.txt` exposed three
trailing-whitespace lines under generic `git diff --check`; the fixture's
accepted source SHA requires those bytes to remain exact, so they were
retained.
current next action is the separate Phase 2 implementation approval request
in [the renewed Phase 2 packet](../collaboration/reviews/2026-12-04-liss-0596-phase2-renewal-request.md).
No product implementation is authorized before that approval.
