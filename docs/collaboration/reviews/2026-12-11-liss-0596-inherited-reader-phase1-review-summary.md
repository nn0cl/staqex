# Review Summary — LISS-0596 inherited-reader Phase 1 Red

## Review packet

- Scope: review and accept the bounded, test-only inherited-reader correction
  under the LISS-0596 refactor-autonomy grant. No product source was changed.
- Canonical documents: accepted
  [Phase 0 design](2026-12-10-liss-0596-inherited-guard-phase0-design.md),
  [Phase 1 request](2026-12-10-liss-0596-inherited-guard-phase1-red-request.md),
  [LISS-0596 spec](../../specs/typechecker-parser-residual-body-split.md),
  [verification policy](../verification-policy.md), and the grant in the
  [LISS-0596 issue](../../issues/LISS-0596-typechecker-parser-residual-body-split.md).
- Changed files: only the request-listed LISS-0590–0593 reader/support
  projections, LISS-0596 tests/support/baseline/predecessor snapshots,
  `active-red-tests.toml`, and this evidence record. Four pre-existing dirty
  carrier files remain protected inputs; `tests/liss_0593_guard_support.py`
  has only the accepted additive projection.
- Findings and dispositions:
  - The first run classified C08 as expected Red, but a deterministic
    post-shape candidate showed both C08 readers already returned exact
    predecessor bytes. Corrected the request and manifest so C08 is a passing
    compatibility-harness requirement; structural Red remains separately
    named.
  - Review found that a broad `AssertionError` fallback could bypass
    LISS-0596 shape validation. Restricted fallback to older partial roots and
    made LISS-0596 successor candidates fail closed. Added actual-reader
    controls for a missing owner module, extra path, changed facade signature,
    and changed owner body. A first classifier also mistook old LISS-0591/0592
    copied roots for LISS-0596 candidates; this caused 13 inherited failures.
    The classifier was narrowed to LISS-0596's new owner-module marker, and
    the complete inherited cohort then passed.
  - Tightened facade projection checks to preserve every moved method's
    arguments, return annotation, type comment, and decorators.
  - No accepted assertion or exclusion was weakened. No implementation or
    production-path scope was added.
- Remaining blockers: none for Phase 1 acceptance. The seven expected Red
  nodes remain implementation gaps. Phase 2 has not started in this review.
- Verification result:
  - Focused:
    `python3.12 -m pytest -q tests/test_liss_0596_residual_body_split_red.py`
    — 73 passed, 7 expected Red failures, 0 unexpected failures.
  - Expected Red nodes: C03
    `test_c03_all_declared_residual_bodies_have_exactly_one_successor_owner`;
    C05 `test_c05_scientific_successor_binds_nested_parser_to_the_context_port`,
    `test_c05_constructor_port_functions_are_available`,
    `test_c05_unregistered_nested_parser_fails_clearly_in_an_isolated_context`,
    `test_c05_constructor_registration_is_idempotent_and_cannot_be_replaced`;
    C07 `test_c07_live_successor_changes_exactly_the_declared_17_production_paths`;
    and C10 `test_c10_public_exports_and_private_facade_aliases_are_exact`.
  - Inherited consumers:
    `python3.12 -m pytest -q tests/test_liss_059[0-4]*.py` — 807 passed.
  - All-blocking:
    `python3.12 -m pytest tests/ -q --ignore=tests/test_liss_0596_residual_body_split_red.py --tb=short`
    — 3,628 passed. The active Red module is excluded and reported separately.
  - Spec: `python3.12 tests/spec_verification/run_all.py` — 161/161.
  - `python3 scripts/check-test-lifecycle.py`,
    `python3 scripts/check-document-lifecycle.py`, and `git diff --check`
    passed.
- Tested SHA/environment: HEAD
  `91f0f7a1268536095ec6f15130004f36201d7709`, dirty worktree with 69
  changed/untracked paths at final verification; macOS 27.2.1 arm64, CPython
  3.12.6, pytest 9.0.3. Verification is provisional until a later exact-SHA
  commit run.
- New/resolved failures: seven intended structural Red nodes; no unexplained
  failures remain. The 13 failures from the intermediate classifier were
  reproduced, traced to legacy-root misclassification, fixed, and followed by
  passing inherited and all-blocking runs.
- Spec-to-change mapping: C07 exact 17-path inventory; C08 exact historical
  reader bytes across synthetic successor and copied roots; C09 fail-closed
  source/owner controls through actual readers; C10 exact public exports and
  three private aliases; C01–C06 remain intact. Predecessor snapshots remain
  byte-exact to accepted base `d79fd9cf7eaaf705c5d97d76c2ec1a34657d10d4`.
- Consumer compatibility and structure disposition: four prior guard-reader
  generations passed 807 tests; no production imports changed. Test support
  remains cohesive with the accepted path boundary; it is not a production
  structure measurement.
- Effective review route: `same_context`, weaker than `separate_context`;
  reviewer role re-read the accepted design, request, changed tests/support,
  manifest and deterministic results from disk. No alternate model is
  configured. The template contract sync still needs its own Adjudicator
  review and CI before delivery; that does not block this LISS phase.
- Process lessons applied: distinguish structural Red from passing
  compatibility controls; construct and validate both source generations;
  preserve immutable snapshots; fail closed on an invalid successor while
  retaining explicitly partial historical roots. New reusable lesson is
  recorded in `process-lessons-log.md`.
- Next approval required: AI-delegated Phase 2 implementation approval under
  the Issue/WP grant, after readiness and exact production paths are rechecked.

## Decision

- AI-delegated Phase 1 Red acceptance: accepted 2026-12-11 under the
  LISS-0596 grant. The recorded Phase 1 path set and expected Red nodes are
  exact. Implementation permission is not implied by this acceptance.

## Evidence links

- Canonical Register: `docs/specs/typechecker-parser-residual-body-split.md`
- Representative Trace:
  `docs/collaboration/traces/2026-12-11-qpex-refactor-autonomy-template-sync.md`
- Detailed Evidence:
  `2026-12-10-liss-0596-inherited-guard-phase0-design.md`,
  `2026-12-10-liss-0596-inherited-guard-phase1-red-request.md`,
  `2026-12-10-liss-0596-phase2-renewal-request.md`
