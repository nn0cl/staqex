# Review Summary — LISS-0596 Parser registration Phase 1 Red

## Review packet

- Scope: same-context review and acceptance of the bounded test/support
  correction that aligns the facade oracle with accepted ADR 0229.
- Canonical documents: accepted Phase 0 amendment, Phase 1 execution record,
  LISS-0596 spec and Issue, WP-0176, refactor-autonomy grant, verification
  policy, same-context review procedure, runtime-routing config, and process
  lessons log.
- Changed paths: exactly `tests/test_liss_0596_residual_body_split_red.py`
  and `tests/liss_0596_guard_support.py`. No fixture, manifest, production
  source, or unrelated test path changed for this correction.
- Findings and dispositions:
  - C05 permits exactly one `_register_parser_constructor(Parser)` expression
    immediately after the Parser class and keeps the exact private import
    alias. Missing, duplicate, wrong-target, wrong-argument, and misplaced
    calls fail; other module statements remain pinned. Applied.
  - Synthetic successor generation includes the exact import and call;
    predecessor projection removes only that call and restores immutable
    predecessor bytes. The real inherited reader controls pass. Applied.
  - The initial focused attempt exposed five defects in the new test helper
    (wrong result unpacking) and two assertion-order mismatches in existing
    import negative tests. The helper and validation order were corrected;
    all affected tests were rerun. Applied.
  - Existing test IDs, accepted behaviors, fixtures, expected Red cases,
    exclusions, and blocking suites were preserved. No assertion was weakened
    or removed. Applied.
- Remaining blockers: none for Phase 1 acceptance. Phase 2 implementation is
  still unauthorized pending a renewed decision tied to these accepted hashes.
- Verification result:
  - C05 facade-projection subset: 38 passed, 54 deselected.
  - Focused LISS-0596: 82 passed, 10 named expected Reds; zero unexpected
    failures. Expected Reds remain C01 Ty/ParseError ownership (2), C03
    method/shared-symbol ownership (2), C05 constructor-port implementation
    (4), C07 exact 17-path inventory (1), and C10 private facade aliases (1).
  - Inherited LISS-0590–0594 suite: 807/807 passed.
  - All-blocking: 3,628/3,628 passed, with only the active LISS-0596 Red module
    excluded and run separately.
  - Spec verification: 161/161 passed.
  - Active-Red lifecycle, document lifecycle, Python 3.12 syntax compilation,
    and `git diff --check` passed.
- Tested branch/HEAD/environment: `codex/liss-0596-residual-bodies`, dirty
  HEAD `91f0f7a1268536095ec6f15130004f36201d7709`; macOS 27.2.1 arm64,
  CPython 3.12.6, pytest 9.0.3. Production tree remains byte-identical to
  accepted base `d79fd9cf7eaaf705c5d97d76c2ec1a34657d10d4`.
- Artifact SHA-256:
  - test: `5fd3a08de29b291a6433ba91ab33fbb4c5837e9f592acd842b39993538368b95`
  - support: `2c0c6e40bc1bbee6524c6944170eec4edaee8e2950aaa8aac21694b74e70e9fe`
- New/resolved failures: the ten expected Reds are unchanged from the accepted
  Phase 1 baseline. Seven failures from the first correction attempt were
  resolved before review. No unassessed blocking suite remains.
- Spec mapping: the amendment is exactly the C05 facade registration shape;
  copied-root construction and predecessor projection preserve C08/C09
  historical reader behavior. C01/C03/C07/C10 and T/P behavioral clauses are
  unchanged.
- Consumer/structure disposition: inherited actual readers passed 807/807;
  this test-only correction does not alter source line counts or the 300-line
  structure dispositions.
- Effective review route: `same_context`, weaker than `separate_context`;
  reviewer role re-read the current files and command results. No review model
  override is configured.
- Process lessons applied: exact facade aliases, copied-root source-generation
  composition, and fail-closed successor validation. The initial review
  findings were local test implementation defects, not a new reusable process
  pattern.
- Next decision: renew AI-delegated Phase 2 implementation approval against
  these exact test/support hashes and the unchanged 17 production paths.

## Decision

- AI-delegated Phase 1 Red correction acceptance: accepted 2026-12-11 under
  the human LISS-0596 refactor-only grant.
- Implementation permission: no. Phase 2 requires a separate renewed
  decision.

## Evidence

- [Phase 0 amendment acceptance](2026-12-11-liss-0596-parser-registration-phase0-amendment-request.md)
- [Phase 1 execution record](2026-12-11-liss-0596-parser-registration-phase1-execution.md)
- [LISS-0596 specification](../../specs/typechecker-parser-residual-body-split.md)
- [WP-0176](../../work-plans/WP-0176-responsibility-split-batch-program.md)
